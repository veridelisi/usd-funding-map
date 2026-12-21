"""Reserve balances section."""
from components.market_section import render_market

EXPLANATION = """
### What are reserve balances?

Reserve balances are deposits held by eligible depository institutions at Federal Reserve Banks. They appear as liabilities of the Fed and as assets of the institutions holding them. U.S. banks, U.S. branches of foreign banks and credit unions can hold reserves. The map groups these institutions schematically.

### Who is connected?

- **U.S. banks and U.S. branches of foreign banks** hold reserve balances at the Fed. Eligible institutions earn interest on reserve balances (IORB).
- **Federal Home Loan Banks (FHLBs)** can hold deposits at the Fed and provide funding to banks through federal funds lending and collateralized advances. Their own Fed deposits are classified separately from depository institutions’ reserve balances and do not earn IORB.
- **Fannie Mae and Freddie Mac** may hold deposits classified as other deposits at the Fed. They are shown with FHLBs for that accounting connection. Their inclusion does not imply that they are major federal funds lenders.
- **U.S. Treasury** holds its operating cash in the Treasury General Account (TGA), a separate Federal Reserve liability. Treasury spending through bank accounts can transfer balances from the TGA into depository institutions' reserve accounts. All else equal, an increase in the TGA reduces bank reserves, while a decrease increases them. These fiscal payments are not loans from Treasury to banks.
- **The Federal Reserve** records bank reserves, other deposits and the TGA as distinct liabilities.

### How to read the arrows

Solid red links identify banks’ reserve holdings. Dashed red links illustrate possible FHLB funding to banks and Treasury spending through the banking system. When funds move from an FHLB’s own Fed deposit account to a bank’s reserve account, bank reserves can rise as other deposits fall. Transfers between banks redistribute reserves without changing their aggregate level. Gray links show other deposits at the Fed and the Treasury's account, not bank reserve holdings. The diagram is conceptual and does not show actual transactions or amounts.

### Further reading

- [VeriDelisi — Who Holds U.S. Dollar Reserves?](https://veridelisi.substack.com/p/who-holds-us-dollar-reserves)
- [VeriDelisi — Understanding the Fed’s Balance Sheet: A Basic Guide](https://veridelisi.substack.com/p/understanding-the-feds-balance-sheet-assets-fed)
- [VeriDelisi — FHLB: The Secret Star of the U.S. Monetary System?](https://veridelisi.substack.com/p/fhbl-the-secret-star-of-the-us-monetary)
- [VeriDelisi — FDIC Dashboard](https://veridelisi.streamlit.app/~/+/FDIC)

"""

import streamlit as st

@st.cache_data(ttl=3600, show_spinner=False)
def load_h41_deposits():
    from services.funding_data import fetch_latest_h41_deposits, get_fred_api_key

    return fetch_latest_h41_deposits(get_fred_api_key())


def render_h41_deposits():
    from services.funding_data import FredDataError

    st.markdown("**Non-reserve deposits at the Federal Reserve (H.4.1)**")
    try:
        with st.spinner("Loading the latest H.4.1 balances…"):
            data = load_h41_deposits()
    except FredDataError as exc:
        st.warning(str(exc))
        return
    except Exception:
        st.warning("H.4.1 deposit data could not be loaded. Please try again later.")
        return
    cols = st.columns(2)
    cols[0].metric("Treasury General Account (TGA)", f'{data["tga"]:,.0f}B USD')
    cols[1].metric("Other Deposits", f'{data["other_deposits"]:,.0f}B USD')
    st.caption(f'Wednesday level: {data["date"]} · Rounded to the nearest USD billion. Separate Fed liabilities, not included in bank reserves.')
    st.markdown("[Federal Reserve H.4.1](https://www.federalreserve.gov/releases/h41/current/) · "
                "[FRED: WDTGAL](https://fred.stlouisfed.org/series/WDTGAL) · "
                "[FRED: WLODL](https://fred.stlouisfed.org/series/WLODL)")


def render_reserve_data():
    st.markdown("### Latest published reserve data")
    st.caption("Latest published reports. These figures are not intraday.")
    if not st.toggle("Load latest reserve and deposit data", key="reserve_distribution_loaded"):
        st.caption("Load the FDIC and Fed reports on demand.")
        return
    render_h41_deposits()

    st.markdown("**Bank reserve distribution**")
    from services.reserve_data import load_reserve_snapshot

    try:
        with st.spinner("Loading FDIC and Federal Reserve reports…"):
            data = load_reserve_snapshot()
    except Exception:
        st.warning("Reserve data could not be loaded. Please try again later.")
        return
    cols = st.columns(3)
    total = data["total"]
    cols[0].metric("Insured U.S. Banks", f'{data["domestic"]:.2f}T USD')
    cols[1].metric("Foreign Banks (U.S. Branches)", f'{data["foreign"]:.2f}T USD')
    cols[2].metric("Total (two sources)", f'{total:.2f}T USD')
    if total > 0:
        st.caption(f'Shares: {data["domestic"] / total:.1%} insured U.S. banks · '
                   f'{data["foreign"] / total:.1%} foreign branches and agencies.')
    fdic_date = data["fdic_date"]
    fdic_date = f"{fdic_date[:4]}-{fdic_date[4:6]}-{fdic_date[6:8]}"
    st.caption(f'FDIC report: {fdic_date} · Fed Table 4.30: {data["foreign_date"] or "date unavailable"}. '
               'The total combines the latest available reports and excludes credit unions. FDIC uses CHFRB where available, with CHBALI as a fallback; the fallback may include balances other than Fed reserves.')
    st.markdown("[FDIC dashboard](https://veridelisi.streamlit.app/~/+/FDIC) · "
                "[Federal Reserve Table 4.30](https://www.federalreserve.gov/data/assetliab/current.htm)")


def render():
    render_market("Reserve balances", EXPLANATION, render_reserve_data)
