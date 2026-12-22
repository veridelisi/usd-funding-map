"""Daily repo transaction volumes, matching OFR Market Digest chart 26."""
from datetime import date, timedelta
from math import isfinite

BASE = "https://data.financialresearch.gov/v1"
SERIES = {
    "Tri-party": "REPO-TRIV1_TV_TOT-P",
    "DVP": "REPO-DVP_TV_TOT-P",
    "GCF": "REPO-GCF_TV_TOT-P",
}


def parse_repo_snapshot(raw):
    """Use the latest common observation date; volumes in USD trillions."""
    observations = {}
    for label, mnemonic in SERIES.items():
        ts = raw[mnemonic]["timeseries"]
        rows = ts["aggregation"] if "aggregation" in ts else next(iter(ts.values()))
        valid = {}
        for day, value in rows:
            try:
                d, v = date.fromisoformat(day), float(value)
            except (TypeError, ValueError):
                continue
            if isfinite(v) and v >= 0:
                valid[d] = v
        if not valid:
            raise ValueError(f"No valid OFR observation for {label}")
        observations[label] = valid
    common = set.intersection(*(set(series) for series in observations.values()))
    if not common:
        raise ValueError("No common date for OFR repo transaction volumes")
    latest = max(common)
    return {
        label: {"date": latest.isoformat(), "trillion": values[latest] / 1e12}
        for label, values in observations.items()
    }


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
