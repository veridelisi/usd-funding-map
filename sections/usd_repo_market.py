"""Repo Market section."""
import streamlit as st
from components.market_section import render_market

EXPLANATION = """
### What is the repo market?

A repurchase agreement exchanges securities for cash with an agreement to reverse the exchange at a specified price and date. The cash borrower provides securities as collateral. Transactions may be overnight or term.

### Who is connected?

- **Dealers and banks** borrow and lend cash against securities. Dealers also finance inventories and intermediate between cash investors and leveraged clients.
- **Money market funds, securities lenders and other investors** can provide cash against collateral. Participation varies by market segment and mandate.
- **Hedge funds** can borrow against securities to finance positions; principal trading firms, asset managers and pension funds also participate. **Foreign official institutions** can participate in selected channels.

The Repo Market view places investor types with separately identifiable OFR gross outstanding figures toward the top: hedge funds, money market funds (combined), principal trading firms, asset managers/other funds, and pension funds. This ordering uses lending plus borrowing in H2 2025, from [OFR Brief 26-03, Figure 1](https://www.financialresearch.gov/briefs/files/OFRBrief-26-03-who-participates-in-repo.pdf#page=2). The data are not a domestic-only breakdown or daily transaction volumes; the remaining investor types are not ranked separately.
- **The Federal Reserve** can provide cash through repo operations to eligible counterparties. Standing repo and reverse repo facilities have separate eligibility rules and are shown in their own map views.

### How to read the arrows

Arrows illustrate selected funding relationships. Cash and collateral move in opposite directions at inception and reverse at maturity. Access and clearing arrangements differ across bilateral and tri-party markets.

### Further reading

**VeriDelisi research dashboards**

- [OFR Repo Dashboard — Tri-party, DVP and GCF](https://veridelisi.streamlit.app/Repo2)
- [NY Fed Primary Dealer Repo and Reverse Repo Dashboard](https://veridelisi.streamlit.app/Repo)

**VeriDelisi research articles**

- [Fed Conducts a Repurchase Agreement (Repo) and Reverse Repo with Primary Dealers](https://veridelisi.substack.com/p/fed-conducts-a-repurchase-agreement)
- [Understanding the Structure of the Repo Market](https://veridelisi.substack.com/p/understanding-the-structure-of-the)
- [Primary Dealers’ Power in Repo Market](https://veridelisi.substack.com/p/primary-dealers-power-in-repo-market)
- [Repo Market Visualized, How Does It Work?](https://veridelisi.substack.com/p/repo-market-visualized-how-does-it)
- [Understanding the Volume of the Repo Market](https://veridelisi.substack.com/p/understanding-the-volume-of-the-repo)

**New York Fed · Liberty Street Economics**

- [The Role of Repos in Monetary Policy Implementation](https://libertystreeteconomics.newyorkfed.org/2026/09/the-role-of-repos-in-monetary-policy-implementation/) — September 30, 2026
- [Follow the Cash! Microstructure of Repo Markets](https://libertystreeteconomics.newyorkfed.org/2026/09/follow-the-cash-microstructure-of-repo-markets/) — September 29, 2026
- [Who’s Borrowing and Lending in Repo Markets?](https://libertystreeteconomics.newyorkfed.org/2026/09/whos-borrowing-and-lending-in-repo-markets/) — September 28, 2026

Gara Afonso, Jun-Davinci Choi, Gonzalo Cisternas and Will Riordan.

**Office of Financial Research (OFR)**

- [Who Participates in Repo?](https://www.financialresearch.gov/briefs/files/OFRBrief-26-03-who-participates-in-repo.pdf)
- [Repo Transaction Volumes by Venue (OFR Market Digest)](https://www.financialresearch.gov/short-term-funding-monitor/market-digests/volume/chart-26/)
- [U.S. Repo Markets Data Release](https://www.financialresearch.gov/short-term-funding-monitor/datasets/repo/)
- [Non-centrally Cleared Bilateral Repo Data](https://www.financialresearch.gov/data/collections/non-centrally-cleared-bilateral-repo-data/)

**Federal Reserve Bank of New York**

- [Repo and Reverse Repo Agreements](https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/repo-reverse-repo-agreements)
- [Reference Rates: SOFR, BGCR and TGCR](https://www.newyorkfed.org/markets/reference-rates)


"""

@st.cache_data(ttl=3600, show_spinner=False)
def load_repo_snapshot():
    from services.repo_data import fetch_repo_snapshot
    return fetch_repo_snapshot()


def render_repo_data():
    st.markdown("### Latest published repo transaction volumes")
    try:
        with st.spinner("Loading the latest OFR repo data…"):
            data = load_repo_snapshot()
    except Exception:
        st.warning("OFR repo data could not be loaded. Please try again later.")
    else:
        with st.container(border=True):
            cols = st.columns(4)
            for col, label in zip(cols, ("Tri-party", "DVP", "GCF")):
                col.metric(label, f'{data[label]["trillion"]:.2f}T USD')
            total = sum(item["trillion"] for item in data.values())
            cols[3].metric("Total daily volume", f"{total:.2f}T USD")
            st.caption(f'Latest common observation date: {data["Tri-party"]["date"]}')
        st.caption("Daily transaction volumes, not outstanding balances. OFR Market Digest chart 26; "
                   "tri-party excludes transactions with the Federal Reserve. Preliminary data. "
                   "The total covers these three venues only and excludes non-centrally cleared bilateral repo.")
    st.markdown("[VeriDelisi OFR Repo Dashboard](https://veridelisi.streamlit.app/Repo2) · "
                "[OFR — Repo Transaction Volumes by Venue](https://www.financialresearch.gov/short-term-funding-monitor/market-digests/volume/chart-26/)")


def render():
    render_market("Repo Market", EXPLANATION, render_repo_data)
