"""Data and calculations for USD Funding Map."""
from dataclasses import dataclass
from io import StringIO
from zoneinfo import ZoneInfo
from datetime import datetime
import os

import pandas as pd
import requests


@dataclass(frozen=True)
class SeriesConfig:
    label: str
    fred: str
    unit: str
    divisor: float
    clock: str
    lag: int
    group: str
    description: str


REGISTRY = {
    "reserves": SeriesConfig("Bank reserves", "WRBWFRBL", "$bn", 1000, "weekly", 1, "Banks",
                            "Reserve balances at Federal Reserve Banks, Wednesday level."),
    "tga": SeriesConfig("Treasury General Account", "WDTGAL", "$bn", 1000, "weekly", 1, "U.S. Treasury",
                       "Treasury's deposit account at the Fed, Wednesday level."),
    "other_deposits": SeriesConfig("Other deposits", "WLODL", "$bn", 1000, "weekly", 1, "Other deposits",
                                  "Other deposits at Federal Reserve Banks, Wednesday level."),
    "foreign": SeriesConfig("Foreign reverse repo", "WLRRAFOIAL", "$bn", 1000, "weekly", 1, "Foreign official",
                            "Reverse repos with foreign official and international accounts, Wednesday level."),
    "onrrp": SeriesConfig("ON RRP", "RRPONTSYD", "$bn", 1, "daily", 0, "Money markets",
                          "Overnight reverse repo operations, daily amount accepted."),
    "sofr": SeriesConfig("SOFR", "SOFR", "%", 1, "daily", 1, "Secured",
                         "Secured overnight financing rate."),
    "effr": SeriesConfig("EFFR", "EFFR", "%", 1, "daily", 1, "Unsecured",
                         "Effective federal funds rate."),
    "iorb": SeriesConfig("IORB", "IORB", "%", 1, "daily", 0, "Policy rate",
                         "Interest on reserve balances. Available since July 2021."),
}

EPISODES = {
    "Latest": None,
    "Repo stress · Sep 2019": "2019-09-20",
    "Covid shock · Mar 2020": "2020-03-27",
    "RRP peak era · Dec 2022": "2022-12-30",
}


def market_today():
    return datetime.now(ZoneInfo("America/New_York")).date()


def fetch_series(cfg):
    response = requests.get(
        "https://fred.stlouisfed.org/graph/fredgraph.csv",
        params={"id": cfg.fred}, timeout=30,
    )
    response.raise_for_status()
    return parse_series(response.text, cfg)


def parse_series(csv_text, cfg):
    frame = pd.read_csv(StringIO(csv_text), na_values=".")
    if cfg.fred not in frame.columns:
        raise ValueError(f"Unexpected FRED response for {cfg.fred}")
    dates = pd.to_datetime(frame.iloc[:, 0], errors="coerce")
    values = pd.to_numeric(frame[cfg.fred], errors="coerce") / cfg.divisor
    result = pd.Series(values.to_numpy(), index=pd.DatetimeIndex(dates), name=cfg.fred)
    result = result[~result.index.isna()].dropna().sort_index()
    result = result[~result.index.duplicated(keep="last")]
    if result.empty:
        raise ValueError(f"No observations for {cfg.fred}")
    return result


def available_series(series, cfg, asof):
    cutoff = pd.Timestamp(asof) - pd.Timedelta(days=cfg.lag)
    return series.loc[series.index <= cutoff]


def snapshot(series, cfg, asof):
    known = available_series(series, cfg, asof)
    if known.empty:
        return None
    changes = known.diff().dropna()
    # Exclude the latest change from its own reference distribution.
    history = changes.iloc[:-1].tail(104 if cfg.clock == "weekly" else 252)
    z = None
    if len(changes) and len(history) > 20 and history.std() > 0:
        z = (changes.iloc[-1] - history.mean()) / history.std()
    return {
        "value": float(known.iloc[-1]),
        "change": float(changes.iloc[-1]) if len(changes) else None,
        "z": float(z) if z is not None else None,
        "obs": known.index[-1],
        "age": (pd.Timestamp(asof) - known.index[-1]).days,
        "hist": known,
    }


def spread_series(snaps, left, right):
    if not snaps.get(left) or not snaps.get(right):
        return pd.Series(dtype=float)
    # Match observation dates; do not forward-fill a missing rate.
    aligned = pd.concat([snaps[left]["hist"], snaps[right]["hist"]], axis=1, join="inner").dropna()
    return (aligned.iloc[:, 0] - aligned.iloc[:, 1]) * 100


class FredDataError(RuntimeError):
    """Safe-to-display FRED error; never includes an API key or request URL."""


def get_fred_api_key():
    """Read the same secret names as the original VeriDelisi app."""
    import streamlit as st

    keys = ("API_KEY", "FRED_API_KEY")
    try:
        for key in keys:
            value = st.secrets.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        for section in st.secrets.values():
            if hasattr(section, "get"):
                for key in keys:
                    value = section.get(key) or section.get(key.lower())
                    if isinstance(value, str) and value.strip():
                        return value.strip()
    except Exception:
        # Streamlit raises if no secrets file is configured.
        pass
    for key in keys:
        value = os.getenv(key)
        if value and value.strip():
            return value.strip()
    return None


def fetch_recent_fred_series(cfg, api_key):
    """Fetch recent observations via the official FRED JSON API."""
    if not api_key:
        raise FredDataError("FRED API key is not configured. Add API_KEY or FRED_API_KEY to Streamlit Secrets.")

    try:
        response = requests.get(
            "https://api.stlouisfed.org/fred/series/observations",
            params={
                "series_id": cfg.fred, "api_key": api_key, "file_type": "json",
                "sort_order": "desc", "limit": 12,
            },
            timeout=20, allow_redirects=False,
        )
    except requests.RequestException:
        raise FredDataError(f"FRED API connection failed for {cfg.fred}.") from None

    if response.status_code != 200:
        hint = " Check the API key in Streamlit Secrets." if response.status_code in (400, 401, 403) else ""
        raise FredDataError(f"FRED API returned HTTP {response.status_code} for {cfg.fred}.{hint}")

    try:
        frame = pd.DataFrame(response.json()["observations"])
        dates = pd.to_datetime(frame["date"], errors="coerce")
        values = pd.to_numeric(frame["value"], errors="coerce") / cfg.divisor
        result = pd.Series(values.to_numpy(), index=pd.DatetimeIndex(dates), name=cfg.fred)
        result = result[~result.index.isna()].dropna().sort_index()
        result = result[~result.index.duplicated(keep="last")]
    except (ValueError, KeyError, TypeError):
        raise FredDataError(f"FRED returned unexpected observation data for {cfg.fred}.") from None

    if result.empty:
        raise FredDataError(f"No published observations for {cfg.fred}.")
    return result


def fetch_latest_h41_deposits(api_key):
    """Latest common published Wednesday values (billions of USD), via FRED API."""
    tga = fetch_recent_fred_series(REGISTRY["tga"], api_key)
    other = fetch_recent_fred_series(REGISTRY["other_deposits"], api_key)
    aligned = pd.concat([tga, other], axis=1, join="inner").dropna().sort_index()
    if aligned.empty:
        raise FredDataError("No common H.4.1 observation date was returned.")
    latest = aligned.iloc[-1]
    return {
        "date": aligned.index[-1].date().isoformat(),
        "tga": float(latest["WDTGAL"]),
        "other_deposits": float(latest["WLODL"]),
    }
