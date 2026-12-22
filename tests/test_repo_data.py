import unittest
import sys
from unittest.mock import Mock, patch
from services.repo_data import fetch_repo_snapshot, parse_repo_snapshot, SERIES


class RepoDataTests(unittest.TestCase):
    def fixture(self):
        values = (2.53e12, 4e12, 0.29e12)
        return {
            code: {"timeseries": {"aggregation": [
                ["2026-12-18" if label != "Tri-party" else "2026-12-17", value],
                ["2026-12-15", value / 2],
                ["2026-12-21", None],
                ["2026-12-22", "NaN"],
            ]}}
            for (label, code), value in zip(SERIES.items(), values)
        }

    def test_latest_common_date_and_values(self):
        result = parse_repo_snapshot(self.fixture())
        self.assertEqual(result["Tri-party"], {"date": "2026-12-15", "trillion": 1.265})
        self.assertEqual(result["DVP"], {"date": "2026-12-15", "trillion": 2.0})
        self.assertAlmostEqual(sum(v["trillion"] for v in result.values()), 3.41)

    def test_one_api_request_for_all_three_series(self):
        requests = Mock()
        requests.get.return_value.json.return_value = self.fixture()
        with patch.dict(sys.modules, {"requests": requests}):
            result = fetch_repo_snapshot()
        requests.get.assert_called_once()
        url = requests.get.call_args.args[0]
        params = requests.get.call_args.kwargs["params"]
        self.assertEqual(url, "https://data.financialresearch.gov/v1/series/multifull")
        self.assertEqual(params["mnemonics"], ",".join(SERIES.values()))
        self.assertEqual(result["GCF"]["trillion"], 0.145)

    def test_no_common_date(self):
        raw = self.fixture()
        raw[SERIES["GCF"]]["timeseries"]["aggregation"] = [["2026-12-19", 1e12]]
        with self.assertRaises(ValueError):
            parse_repo_snapshot(raw)

    def test_chart_26_mnemonics(self):
        self.assertEqual(set(SERIES.values()), {"REPO-TRIV1_TV_TOT-P", "REPO-DVP_TV_TOT-P", "REPO-GCF_TV_TOT-P"})

    def test_missing_is_not_zero(self):
        raw = self.fixture()
        raw[SERIES["GCF"]]["timeseries"]["aggregation"] = [["2026-12-18", None]]
        with self.assertRaises(ValueError):
            parse_repo_snapshot(raw)
