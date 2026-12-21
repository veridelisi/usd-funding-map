"""Repo Market section."""
from components.market_section import render_market

EXPLANATION = """
### What is the repo market?

A repurchase agreement exchanges securities for cash with an agreement to reverse the exchange at a specified price and date. The cash borrower provides securities as collateral. Transactions may be overnight or term.

### Who is connected?

- **Dealers and banks** borrow and lend cash against securities. Dealers also finance inventories and intermediate between cash investors and leveraged clients.
- **Money market funds, securities lenders and other investors** can provide cash against collateral. Participation varies by market segment and mandate.
- **Hedge funds** can borrow against securities to finance positions. **Foreign official institutions** can also participate in selected channels.
- **The Federal Reserve** can provide cash through repo operations to eligible counterparties. Standing repo and reverse repo facilities have separate eligibility rules and are shown in their own map views.

### How to read the arrows

Arrows illustrate selected funding relationships. Cash and collateral move in opposite directions at inception and reverse at maturity. Access and clearing arrangements differ across bilateral and tri-party markets.

### Further reading

**New York Fed · Liberty Street Economics**

- [The Role of Repos in Monetary Policy Implementation](https://libertystreeteconomics.newyorkfed.org/2026/09/the-role-of-repos-in-monetary-policy-implementation/) — September 30, 2026
- [Follow the Cash! Microstructure of Repo Markets](https://libertystreeteconomics.newyorkfed.org/2026/09/follow-the-cash-microstructure-of-repo-markets/) — September 29, 2026
- [Who’s Borrowing and Lending in Repo Markets?](https://libertystreeteconomics.newyorkfed.org/2026/09/whos-borrowing-and-lending-in-repo-markets/) — September 28, 2026

Gara Afonso, Jun-Davinci Choi, Gonzalo Cisternas and Will Riordan.

**Office of Financial Research (OFR)**

- [Who Participates in Repo?](https://www.financialresearch.gov/briefs/files/OFRBrief-26-03-who-participates-in-repo.pdf)
- [U.S. Repo Markets Data Release](https://www.financialresearch.gov/short-term-funding-monitor/datasets/repo/)
- [Non-centrally Cleared Bilateral Repo Data](https://www.financialresearch.gov/data/collections/non-centrally-cleared-bilateral-repo-data/)

**Federal Reserve Bank of New York**

- [Repo and Reverse Repo Agreements](https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/repo-reverse-repo-agreements)
- [Reference Rates: SOFR, BGCR and TGCR](https://www.newyorkfed.org/markets/reference-rates)


"""

def render():
    render_market("Repo Market", EXPLANATION)
