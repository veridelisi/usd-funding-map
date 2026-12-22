"""Latest OFR repo indicators, matching the VeriDelisi Repo2 dashboard."""
from datetime import date, timedelta
from math import isfinite

BASE = "https://data.financialresearch.gov/v1"
SERIES = {
    "Tri-party": "REPO-TRI_TV_TOT-P",
    "DVP": "REPO-DVP_OV_TOT-P",
    "GCF": "REPO-GCF_TV_TOT-P",
}


def parse_repo_snapshot(raw):
    """Return each latest valid observation in USD trillions and its date."""
    result = {}
    for label, mnemonic in SERIES.items():
        ts = raw[mnemonic]["timeseries"]
        rows = ts["aggregation"] if "aggregation" in ts else next(iter(ts.values()))
        valid = []
        for day, value in rows:
            try:
                d, v = date.fromisoformat(day), float(value)
            except (TypeError, ValueError):
                continue
            if isfinite(v) and v >= 0:
                valid.append((d, v))
        if not valid:
            raise ValueError(f"No valid OFR observation for {label}")
        d, v = max(valid, key=lambda item: item[0])
        result[label] = {"date": d.isoformat(), "trillion": v / 1e12}
    return result


def fetch_repo_snapshot():
    """Fetch just the last month of all three public OFR series in one call."""
    import requests

    end = date.today()
    params = {
        "mnemonics": ",".join(SERIES.values()),
        "start_date": (end - timedelta(days=30)).isoformat(),
        "end_date": end.isoformat(),
    }
    response = requests.get(f"{BASE}/series/multifull", params=params, timeout=15)
    response.raise_for_status()
    return parse_repo_snapshot(response.json())
