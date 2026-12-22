"""SVG relationship map and cached orthogonal routing."""
from html import escape
from components.transactions import NODES, TRANSACTIONS

from functools import lru_cache
from heapq import heappush, heappop

# Node boxes are obstacles for the general-purpose orthogonal router.
def ports(key):
    x,y,w,h,_,_ = NODES[key]
    return [((x-20,y+h//2),(x,y+h//2)),
            ((x+w+20,y+h//2),(x+w,y+h//2)),
            ((x+w//2,y-20),(x+w//2,y)),
            ((x+w//2,y+h+20),(x+w//2,y+h))]

def blocked(x,y):
    if not (10 <= x <= 1260 and 100 <= y <= 1100):
        return True
    return any(nx-10 <= x <= nx+w+10 and ny-10 <= y <= ny+h+10
               for nx,ny,w,h,_,_ in NODES.values())

@lru_cache(maxsize=256)
def route_between(source, target):
    goals = {outer: inner for outer,inner in ports(target) if not blocked(*outer)}
    if not goals:
        return ()
    heap, best, parent = [], {}, {}
    def heuristic(x,y):
        return min(abs(x-gx)+abs(y-gy) for gx,gy in goals)
    for outer,inner in ports(source):
        if blocked(*outer):
            continue
        state = (*outer,0)
        best[state], parent[state] = 0, inner
        heappush(heap,(heuristic(*outer),0,state))
    while heap:
        _,cost,state = heappop(heap)
        if cost != best[state]:
            continue
        x,y,d = state
        if (x,y) in goals:
            path = [goals[(x,y)]]
            while len(state) == 3:
                path.append(state[:2])
                state = parent[state]
            path.append(state)
            path.reverse()
            simple = []
            for point in path:
                while len(simple) >= 2 and (
                    simple[-2][0] == simple[-1][0] == point[0] or
                    simple[-2][1] == simple[-1][1] == point[1]):
                    simple.pop()
                simple.append(point)
            return tuple(simple)
        for dx,dy,nd in ((10,0,1),(-10,0,1),(0,10,2),(0,-10,2)):
            xx,yy = x+dx,y+dy
            if blocked(xx,yy):
                continue
            nc = cost+10+(20 if d and d != nd else 0)
            nxt = (xx,yy,nd)
            if nc < best.get(nxt,float("inf")):
                best[nxt], parent[nxt] = nc,state
                heappush(heap,(nc+heuristic(xx,yy),nc,nxt))
    return ()

def text_lines(title, limit):
    lines, line = [], ""
    for word in title.split():
        if line and len(line)+len(word)+1 > limit:
            lines.append(line)
            line = word
        else:
            line = (line+" "+word).strip()
    return lines+[line] if line else lines

def label(x,y,lines,size=16,weight=500,color="#344b52"):
    return "".join(f'<text x="{x}" y="{y+(i-(len(lines)-1)/2)*19}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(t)}</text>'
                   for i,t in enumerate(lines))

def box(x,y,w,h,fill="#f3f5f4",stroke="#c9d1ce"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'

# The selected repo view follows the grouped channels in the reference.
# Arrows follow cash at the opening of the transaction.
REPO_ROUTES = [
    ([(170,570),(175,570),(175,135),(340,135),(340,280),(540,280)], False),
    ([(580,190),(610,190),(610,250)], True),
    ([(690,190),(670,190),(670,250)], True),
    ([(650,350),(650,330)], False),
    ([(375,970),(375,330)], False),
    ([(1013,190),(950,190)], False),
]

# Repo-specific ordering is based on OFR Brief 26-03, Figure 1 (H2 2025).
# Gross outstanding = lending + borrowing; the report combines both MMF types.
# Keep other views' node positions untouched because they have custom routes.
def repo_display_nodes():
    nodes = dict(NODES)
    placements = {
        "hedge": (550, 390, 200, "Hedge funds"),
        "govmmf": (420, 480, 200, "Government money market funds"),
        "primemmf": (670, 480, 200, "Prime money market funds"),
        "ptf": (420, 560, 200, "Principal trading firms"),
        "otherinv": (670, 560, 200, "Asset managers / other funds"),
        "pension": (420, 640, 200, "Pension funds"),
        "lender": (670, 640, 200, "Securities lenders"),
        "corp": (420, 720, 200, "Corporates"),
        "usofficial": (670, 720, 200, "FCBs, SWFs, supras"),
        "retail": (420, 800, 200, "Retail investors"),
        "dfmu": (670, 800, 200, "Financial market utilities"),
    }
    for key, (x, y, w, title) in placements.items():
        nodes[key] = (x, y, w, 60, title, "Investors")
    return nodes


@lru_cache(maxsize=24)
def draw_map(selected):
    display_nodes = repo_display_nodes() if selected == "Repo Market" else NODES
    if selected is None:
        active = {}
        active_nodes = set(NODES)
    else:
        active = TRANSACTIONS if selected == "All relationships" else {selected: TRANSACTIONS[selected]}
        active_nodes = {n for _,pairs,_ in active.values() for pair in pairs for n in pair}
    if selected == "Repo Market":
        active_nodes.update(key for key, (*_, group) in display_nodes.items()
                            if group in ("Intermediaries", "Investors", "Government"))
    if selected == "Fed Funds Market":
        active_nodes.update(("fhlb","gse","usbank","usbranch"))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1140" viewBox="0 0 1280 1140" style="font-family:Arial,sans-serif">',
           '<rect width="1280" height="1140" fill="#fff"/>','<defs>']
    for i,(name,(color,_,_)) in enumerate(active.items()):
        svg.append(f'<marker id="a{i}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M0 0 L8 4 L0 8 Z" fill="{color}"/></marker>')
    svg.append('<filter id="muted" x="-15%" y="-35%" width="130%" height="170%"><feGaussianBlur stdDeviation="1.6"/></filter>')
    svg.append('<marker id="indirect" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4 L0 8 Z" fill="#438675"/></marker>')
    svg.append('<marker id="context" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4 L0 8 Z" fill="#87918d"/></marker></defs>')
    # One dollar-funding market contains both its onshore and offshore sectors.
    for x,w,sub in [(10,320,"Balance sheet"),
                    (350,610,"Onshore entities"),
                    (980,280,"Offshore entities")]:
        svg.append(box(x,15,w,1110))
        svg.append(label(x+w/2,88,[sub],14,600))
    for x,w,title in [(10,320,"FEDERAL RESERVE"),
                      (350,910,"U.S. DOLLAR FUNDING MARKET")]:
        svg.append(box(x,15,w,48,"#344b52","#344b52"))
        svg.append(label(x+w/2,46,[title],18,700,"#ffffff"))
    svg.append(box(25,105,145,1000,"#fff"))
    svg.append(box(175,105,150,1000,"#fff"))
    svg.append(label(97,126,["Assets"],16,700))
    svg.append(label(250,126,["Liabilities"],16,700))
    for y,h,title in [(100,230,"Banks and Dealers"),(350,530,"Onshore Investors"),(920,185,"U.S. Government Entities")]:
        svg.append(box(350 if y != 350 else 390,y,610 if y != 350 else 520,h,"#f7f8f7","#687e78"))
        svg.append(label(655 if y != 350 else 650,y+25,[title],17,700))
    # Group FHLBs and other GSEs separately from the Treasury.
    svg.append('<rect x="362" y="970" width="386" height="80" fill="none" stroke="#687e78" stroke-width="1.5" stroke-dasharray="5 4"/>')
    if selected == "Reserve balances":
        # Banks and foreign-bank branches hold reserves; dealers remain outside this subgroup.
        svg.append('<rect x="370" y="150" width="570" height="80" fill="none" stroke="#687e78" stroke-width="1.5" stroke-dasharray="5 4"/>')
    for i,(name,(color,pairs,_)) in enumerate(active.items()):
        if name == "Reserve balances":
            active_nodes.update(("fhlb","gse","other_dep"))
            routes = []
            reserve_routes = []
            if selected == "Reserve balances":
                active_nodes.update(("treasury", "tga"))
                reserve_routes.extend([
                    # One reserve-holding arrow originates at the shared bank boundary.
                    ([(370,190),(315,190)], "direct"),
                    # One contextual arrow from the shared FHLB/GSE group.
                    ([(362,1010),(350,1010),(350,985),(315,985)], "context"),
                    ([(850,980),(850,905),(335,905),(335,820),(315,820)], "context"),
                    # Both funding/payment arrows meet the center of the shared bank boundary.
                    ([(555,970),(555,960),(375,960),(375,248),(640,248),(640,230)], "indirect"),
                    ([(900,980),(900,955),(950,955),(950,248),(670,248),(670,230)], "indirect"),
                ])
            else:
                # Keep the original routes in the all-relationships overview.
                reserve_routes.extend([
                    ([(380,190),(365,190),(365,170),(335,170),(335,165),(315,165)], "direct"),
                    ([(810,160),(810,140),(345,140),(345,200),(315,200)], "direct"),
                    ([(384,980),(375,980),(375,235),(480,235),(480,220)], "indirect"),
                    ([(375,235),(810,235),(810,220)], "indirect"),
                    ([(370,1010),(350,1010),(350,985),(315,985)], "context"),
                    ([(650,1040),(650,1070),(340,1070),(340,1000),(315,1000)], "context"),
                ])
            for route, kind in reserve_routes:
                points = " ".join(f"{x},{y}" for x,y in route)
                stroke = "#87918d" if kind == "context" else color
                marker = "context" if kind == "context" else f"a{i}"
                dash = ' stroke-dasharray="6 5"' if kind == "indirect" else ""
                svg.append(f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="2.5" stroke-linejoin="round"{dash} marker-end="url(#{marker})"/>')
        elif name == "Fed Repo":
            # Domestic standing repo channels end at Banks and Dealers.
            routes = [
                ([(170,570),(175,570),(175,135),(340,135),(340,280),(350,280)], False),
            ]
        elif name == "Fed Reverse Repo":
            # Reference groups show eligible counterparties. Cash moves to the Fed.
            svg.append('<rect x="412" y="470" width="466" height="80" fill="none" stroke="#687e78" stroke-width="1.5" stroke-dasharray="5 4"/>')
            routes = [
                ([(365,330),(365,490),(315,490)], False),
                ([(412,510),(315,510)], False),
                ([(375,970),(375,550),(335,550),(335,525),(315,525)], False),
                ([(420,690),(340,690),(340,660),(315,660)], False),
            ]
        elif name == "Repo Market":
            routes = REPO_ROUTES
        else:
            routes = [(route_between(a,b), name in ("Foreign exchange swaps","Central bank dollar swaps")) for a,b in pairs]
        for route,both in routes:
            if len(route) < 2:
                continue
            points = " ".join(f"{x},{y}" for x,y in route)
            start = f' marker-start="url(#a{i})"' if both else ""
            opacity = ".45" if selected == "All relationships" else "1"
            svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" opacity="{opacity}" marker-end="url(#a{i})"{start}/>')
    for key,(x,y,w,h,title,group) in display_nodes.items():
        lit = key in active_nodes
        muted = selected in ("Fed Funds Market", "Repo Market", "Reserve balances", "Fed Reverse Repo", "Fed Repo") and not lit
        if muted:
            svg.append('<g opacity="0.30" filter="url(#muted)">')
        ink = "#243c37" if lit else "#52645e"
        fill = "#fff" if lit else "#f9faf9"
        stroke = "#607e77" if lit else "#a7b5af"
        cx,cy = x+w/2,y+h/2
        if group.startswith("Fed"):
            if group == "Fed liabilities":
                svg.append(box(x+5,y-5,w-10,h+10,fill,stroke))
        elif group in ("Intermediaries","Government","Offshore intermediary"):
            pts = [(x+14,y),(x+w-14,y),(x+w,y+h/2),(x+w-14,y+h),(x+14,y+h),(x,y+h/2)]
            svg.append(f'<polygon points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="{fill}" stroke="{stroke}"/>')
        else:
            svg.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w/2}" ry="{h/2}" fill="{fill}" stroke="{stroke}"/>')
        limit = 17 if group.startswith("Fed") else max(17,int(w/9))
        svg.append(label(cx,cy+5,text_lines(title,limit),15,600,ink))
        if muted:
            svg.append("</g>")
    svg.append('</svg>')
    return "".join(svg)
