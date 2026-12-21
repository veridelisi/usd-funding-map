"""Fed Funds Market section."""
from components.market_section import render_market

EXPLANATION = """
### What is the federal funds market?

The federal funds market is an overnight unsecured dollar funding market. Eligible institutions lend balances at the Fed to other eligible institutions. The effective federal funds rate (EFFR) summarizes reported overnight transactions.

### Who is connected?

- **Federal Home Loan Banks (FHLBs)** are major lenders. They can hold deposits at the Fed and do not earn interest on reserve balances (IORB).
- **U.S. branches of foreign banks** are important borrowers. Eligible branches can earn IORB on balances held at the Fed.
- **Domestic banks** also borrow and lend to manage liquidity. The relative roles vary over time.

### How to read the arrows

The arrows follow cash from lenders to borrowing banks. These unsecured loans redistribute balances across accounts. The schematic highlights selected channels and does not show transaction amounts.

### Further reading

**New York Fed · Markets data**

- [Markets Data Dashboard](https://www.newyorkfed.org/markets/data-hub)
- [Effective Federal Funds Rate (EFFR) — rates and volumes](https://www.newyorkfed.org/markets/reference-rates/effr.html)
- [Reference Rates: methodology and publication information](https://www.newyorkfed.org/markets/reference-rates)

**New York Fed · Liberty Street Economics**

- [Who’s Borrowing and Lending in the Fed Funds Market Today?](https://libertystreeteconomics.newyorkfed.org/2023/10/whos-borrowing-and-lending-in-the-fed-funds-market-today/) — October 10, 2023. Gonzalo Cisternas, Brian Gowen, Jason Miu and Joshua Younger.
- [A New Set of Indicators of Reserve Ampleness](https://libertystreeteconomics.newyorkfed.org/2024/08/a-new-set-of-indicators-of-reserve-ampleness/) — August 2024. Discusses domestic borrowing in the fed funds market.
- [Who Is Borrowing and Lending in the Eurodollar and Selected Deposit Markets?](https://libertystreeteconomics.newyorkfed.org/2024/05/who-is-borrowing-and-lending-in-the-eurodollar-and-selected-deposit-markets/) — May 13, 2024. Related markets and the role of FHLBs.

"""

def render():
    render_market("Fed Funds Market", EXPLANATION)
