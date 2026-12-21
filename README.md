# USD Funding Map

An independent Streamlit research application by Engin Yılmaz, migrated from the original [VeriDelisi dashboard](https://veridelisi.streamlit.app/USD_Funding_Map).

## Deploy on Streamlit Community Cloud

- Repository: `veridelisi/usd-funding-map`
- Branch: `main`
- Main file path: `app.py`
- Add the same FRED API key from the original VeriDelisi app to Streamlit Community Cloud Secrets as `API_KEY` or `FRED_API_KEY`. The FDIC and Fed Table 4.30 data do not require a key.

Use Python 3.12 if prompted. Locally:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Architecture

- `app.py` — thin launcher, navigation, and shared header.
- `sections/` — 20 independent views. The initial map has no relationship arrows. Only the selected view is imported and rendered.
- `components/` — reusable SVG map, institutional metadata and presentation. Route and map generation use in-process LRU caching.
- `services/` — public data connections and calculations. Reserve distribution is fetched only on demand, with cached source requests. The original FRED series registry and functions remain available for future data panels.
- `tests/` — offline tests.

## Interpretation and data

The schematic illustrates selected institutional relationships, not transaction values. Cash flows, securities transfers, and exchange directions are identified in the descriptions. Reserve distribution uses the latest published FDIC and Federal Reserve Table 4.30 observations; dates may differ. Insured bank reserves use FDIC CHFRB where available and CHBALI as a fallback, which may include balances other than Federal Reserve balances. The combined figure excludes credit unions and is not the complete Fed reserve aggregate. TGA (WDTGAL) and other deposits (WLODL) use the latest common Wednesday observation from the Federal Reserve H.4.1 release via FRED's official JSON observations API and are reported separately in billions of USD.

The public FDIC and Fed Table 4.30 endpoints require no username. The H.4.1 section uses the original VeriDelisi FRED API secret. Never commit credentials; put the key in Streamlit Community Cloud Secrets, or a local untracked `.streamlit/secrets.toml` for development.

## Tests

```bash
python -m unittest discover -s tests -v
```

Source: `veridelisi/fedbalancesheet-reserves` (original `usd-funding-map/` and shared reserve module), Apache 2.0. The original deployed app is not modified.
