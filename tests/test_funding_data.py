import unittest
from unittest.mock import Mock, patch

import pandas as pd

from services.funding_data import REGISTRY, parse_series, snapshot, spread_series, fetch_latest_h41_deposits, FredDataError


class FundingDataTests(unittest.TestCase):
    def test_explicit_units_even_for_small_values(self):
        data = parse_series("observation_date,WLRRAFOIAL\n2026-01-07,50000\n", REGISTRY["foreign"])
        self.assertEqual(data.iloc[0], 50)
        data = parse_series("observation_date,RRPONTSYD\n2026-01-07,500\n", REGISTRY["onrrp"])
        self.assertEqual(data.iloc[0], 500)

    def test_h41_latest_shared_wednesday_and_units(self):
        def response(rows):
            return Mock(status_code=200, **{"json.return_value": {"observations": [
                {"date": date, "value": value} for date, value in rows
            ]}})
        tga = response([("2026-12-23", "900000"), ("2026-12-16", "924399"), ("2026-12-09", "823025")])
        other = response([("2026-12-23", "."), ("2026-12-16", "255390"), ("2026-12-09", "250000")])
        with patch("services.funding_data.requests.get", side_effect=[tga, other]) as fetch:
            result = fetch_latest_h41_deposits("test-key")
        self.assertEqual(result["date"], "2026-12-16")
        self.assertAlmostEqual(result["tga"], 924.399)
        self.assertAlmostEqual(result["other_deposits"], 255.390)
        self.assertEqual([call.kwargs["params"]["series_id"] for call in fetch.call_args_list], ["WDTGAL", "WLODL"])
        self.assertTrue(all(call.args[0] == "https://api.stlouisfed.org/fred/series/observations"
                            for call in fetch.call_args_list))

    def test_h41_missing_or_invalid_key_safe_error(self):
        with patch("services.funding_data.requests.get") as fetch:
            with self.assertRaisesRegex(FredDataError, "API key is not configured"):
                fetch_latest_h41_deposits(None)
            fetch.assert_not_called()
            fetch.return_value = Mock(status_code=400)
            with self.assertRaises(FredDataError) as caught:
                fetch_latest_h41_deposits("test-key")
            self.assertIn("HTTP 400", str(caught.exception))
            self.assertNotIn("test-key", str(caught.exception))

    def test_missing_and_lag(self):
        cfg = REGISTRY["reserves"]
        data = parse_series("DATE,WRBWFRBL\n2026-01-07,2000000\n2026-01-14,.\n2026-01-21,2100000\n", cfg)
        snap = snapshot(data, cfg, "2026-01-21")
        self.assertEqual(snap["value"], 2000)
        self.assertIsNone(snap["change"])
        self.assertEqual(snapshot(data, cfg, "2026-01-22")["change"], 100)
        self.assertIsNone(snapshot(data, cfg, "2020-01-01"))

    def test_spreads_match_observation_dates(self):
        left = pd.Series([4.1, 4.2], index=pd.to_datetime(["2026-01-07", "2026-01-08"]))
        right = pd.Series([4.0], index=pd.to_datetime(["2026-01-07"]))
        spread = spread_series({"a": {"hist": left}, "b": {"hist": right}}, "a", "b")
        self.assertEqual(len(spread), 1)
        self.assertAlmostEqual(spread.iloc[0], 10)
        self.assertTrue(spread_series({}, "a", "b").empty)

    def test_z_excludes_latest_change(self):
        index = pd.date_range("2020-01-01", periods=41)
        series = pd.Series([float(i * i) for i in range(41)], index=index)
        snap = snapshot(series, REGISTRY["onrrp"], index[-1])
        diffs = series.diff().dropna()
        expected = (diffs.iloc[-1] - diffs.iloc[:-1].mean()) / diffs.iloc[:-1].std()
        self.assertAlmostEqual(snap["z"], expected)


if __name__ == "__main__":
    unittest.main()
