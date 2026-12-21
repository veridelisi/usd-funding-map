"""Institutional layout and transaction metadata, migrated from VeriDelisi."""

# Layout follows the institutional groups in the reference map.
NODES = {}
def node(key, x, y, title, group, width):
    NODES[key] = (x, y, width, 60, title, group)

for key,y,title in [
    ("ust_sec",180,"U.S. Treasury securities"),
    ("agency_sec",300,"Agency debt and MBS"),
    ("credit",420,"Primary credit facility"),
    ("repo_assets",540,"Repurchase agreements"),
    ("fx_assets",660,"Central bank dollar swaps"),
    ("foreign_assets",780,"Foreign reserves"),
    ("other_assets",900,"Other assets")]:
    node(key,30,y,title,"Fed assets",140)
for key,y,title in [
    ("reserves",150,"Reserve balances"),
    ("notes",310,"Currency in circulation"),
    ("rrp",470,"Reverse repurchase agreements"),
    ("foreign_repo",630,"Foreign repo pool"),
    ("tga",790,"Treasury General Account"),
    ("other_dep",950,"Other deposits")]:
    node(key,180,y,title,"Fed liabilities",140)

for key,x,y,title,group,w in [
    ("usbank",380,160,"U.S. banks","Intermediaries",200),
    ("usbranch",690,160,"U.S. branches of foreign banks","Intermediaries",240),
    ("dealer",540,250,"Dealers","Intermediaries",200),
    ("retail",560,390,"Retail investors","Investors",180),
    ("govmmf",420,480,"Government money market funds","Investors",200),
    ("primemmf",670,480,"Prime money market funds","Investors",200),
    ("lender",420,570,"Securities lenders","Investors",200),
    ("corp",670,570,"Corporates","Investors",200),
    ("usofficial",420,660,"FCBs, SWFs, supras","Investors",200),
    ("hedge",670,660,"Hedge funds and money managers","Investors",200),
    ("otherinv",420,760,"Other money managers","Investors",200),
    ("dfmu",670,760,"Financial market utilities","Investors",200),
    ("fhlb",370,980,"Federal Home Loan Banks","Government",180),
    ("gse",560,980,"Fannie, Freddie and other GSEs","Government",180),
    ("treasury",760,980,"U.S. Treasury","Government",180),
    ("fcb",1000,140,"Foreign central banks, sovereign wealth funds and supranationals","Offshore",240),
    ("insurer",1000,430,"Foreign insurers and money managers","Offshore",240),
    ("fbank",1000,550,"Foreign banks and branches","Offshore intermediary",240),
    ("fcorp",1000,690,"Foreign corporates","Offshore",240),
    ("offmmf",1000,810,"Offshore money market funds","Offshore",240),
    ("finv",1000,940,"Other offshore investors","Offshore",240),
]:
    node(key,x,y,title,group,w)

# Official institutions share a group in the reference diagram.
NODES["fcb"] = (1000, 130, 240, 220, NODES["fcb"][4], "Offshore")

# Links represent examples of channels, not exhaustive counterparty lists.
# Each pair follows the cash leg unless the description says otherwise.
TRANSACTIONS = {
    "Reserve balances": ("#b54c50", [("usbank","reserves"),("usbranch","reserves")],
        "Solid red arrows show depository institutions' reserve balances at the Fed. Dashed red arrows show possible FHLB funding via fed funds or advances and Treasury payments through banks. Gray arrows show FHLB and Fannie/Freddie deposits classified as other deposits, and the U.S. Treasury's deposit account (TGA)."),
    "Repo Market": ("#294c5b", [
        ("repo_assets","dealer"),("usbank","dealer"),("usbranch","dealer"),
        ("govmmf","dealer"),("primemmf","dealer"),
        ("lender","dealer"),("fhlb","usbank"),("gse","usbank"),("fcb","usbank")],
        "Overnight and term dollar cash lending between market participants against Treasury securities, agency debt, agency MBS and other collateral. Arrows show selected cash channels. Fed repurchase agreements are asset-side lending to eligible counterparties."),
    "Fed Funds Market": ("#36814e", [("fhlb","usbank"),("fhlb","usbranch")],
        "Federal Home Loan Banks and other eligible lenders can lend overnight to banks."),
    "Fed Repo": ("#376da4", [
        ("repo_assets","dealer"),("repo_assets","usbank"),("repo_assets","usbranch")],
        "The Fed lends cash against eligible securities to primary dealers and approved depository institutions. The Banks and Dealers boundary represents these eligible counterparties."), 
    "Fed Reverse Repo": ("#39a9cf", [
        ("usbank","rrp"),("usbranch","rrp"),("dealer","rrp"),
        ("govmmf","rrp"),("primemmf","rrp"),("fhlb","rrp"),("gse","rrp"),
        ("usofficial","foreign_repo")],
        "Eligible banks, primary dealers, money market funds and GSEs can place cash with the Fed through ON RRP. The foreign repo pool is a separate reverse repo service for eligible foreign official and international account holders. Arrows show cash moving to the Fed."),
    "Foreign repo pool": ("#8552a1", [("fcb","foreign_repo")],
        "Eligible foreign official institutions can invest cash through the Fed's foreign repo pool."),
    "Treasury cash account": ("#b57528", [("treasury","tga")],
        "The Treasury holds its operating cash account at the Federal Reserve."),
    "Fed securities purchases": ("#a3458a", [("dealer","ust_sec"),("dealer","agency_sec")],
        "Arrows show securities delivered to the Fed. Payment moves in the opposite direction."),
    "Discount window": ("#376da4", [("credit","usbank"),("credit","usbranch")],
        "The Fed provides collateralized credit to eligible depository institutions."),
    "Central bank dollar swaps": ("#545fa6", [("fx_assets","fcb")],
        "Central bank liquidity swaps exchange currencies with an agreement to reverse the exchange."),
    "Commercial paper": ("#b57528", [("primemmf","corp"),("offmmf","fbank"),("primemmf","fbank")],
        "Investors can fund issuers by purchasing short-term commercial paper."),
    "U.S. dollar deposits": ("#397db0", [("retail","usbank"),("otherinv","usbank"),("fcb","usbank")],
        "Depositors place dollar funds with U.S. banks. The map illustrates selected channels."),
    "Eurodollar deposits": ("#b84d75", [("offmmf","fbank"),("fcorp","fbank"),("finv","fbank")],
        "Dollar deposits at banks outside the United States are often called Eurodollar deposits."),
    "Foreign exchange swaps": ("#545fa6", [("usbank","fbank"),("usbranch","fbank")],
        "An FX swap exchanges currencies and reverses the exchange later. Double arrows indicate an exchange."),
    "Securities lending": ("#46865b", [("dealer","lender"),("hedge","lender")],
        "Arrows show cash collateral paid to securities lenders. Securities move in the opposite direction."),
    "FHLB advances": ("#467d74", [("fhlb","usbank"),("fhlb","usbranch")],
        "Federal Home Loan Banks provide collateralized advances to eligible members."),
    "Treasury securities": ("#8a6940", [("treasury","govmmf"),("treasury","fcb")],
        "Arrows show delivery of Treasury securities. Payment flows in the opposite direction."),
    "Agency MBS": ("#99649b", [("gse","dealer"),("dealer","otherinv")],
        "Arrows show selected deliveries of agency mortgage-backed securities."),
    "Other Fed deposits": ("#b54c50", [("fhlb","other_dep"),("dfmu","other_dep")],
        "Certain institutions, including FHLBs, hold deposits classified among other Fed liabilities."),
}
