import importlib
import sys
import unittest
import xml.etree.ElementTree as ET

from sections.registry import SECTIONS
from components.transactions import TRANSACTIONS, NODES
from components.market_map import draw_map, repo_display_nodes


class MapTests(unittest.TestCase):
    def test_registry_matches_transactions(self):
        self.assertEqual(list(SECTIONS), ["All relationships", *TRANSACTIONS])
        for _, pairs, _ in TRANSACTIONS.values():
            for a, b in pairs:
                self.assertIn(a, NODES)
                self.assertIn(b, NODES)

    def test_sections_render_valid_svg(self):
        for section in SECTIONS:
            with self.subTest(section=section):
                svg = ET.fromstring(draw_map(section))
                self.assertTrue(svg.tag.endswith("svg"))
                self.assertEqual(svg.attrib["viewBox"], "0 0 1280 1140")

    def test_market_header_spans_both_sectors(self):
        ns = {"svg": "http://www.w3.org/2000/svg"}
        for section in [None, *SECTIONS]:
            with self.subTest(section=section):
                svg = ET.fromstring(draw_map(section))
                headings = {node.text: node for node in svg.findall(".//svg:text", ns)}
                self.assertEqual(headings["FEDERAL RESERVE"].get("x"), "170.0")
                self.assertEqual(headings["U.S. DOLLAR FUNDING MARKET"].get("x"), "805.0")
                self.assertEqual(headings["Onshore entities"].get("x"), "655.0")
                self.assertEqual(headings["Offshore entities"].get("x"), "1120.0")
                bars = [r for r in svg.findall(".//svg:rect", ns)
                        if r.get("fill") == "#344b52" and r.get("y") == "15"]
                self.assertEqual([(r.get("x"), r.get("width")) for r in bars],
                                 [("10", "320"), ("350", "910")])

    def test_repo_investor_order_and_layout(self):
        nodes = repo_display_nodes()
        ordered = ["hedge", "govmmf", "primemmf", "ptf", "otherinv", "pension"]
        self.assertEqual(sorted(ordered, key=lambda k: (nodes[k][1], nodes[k][0])), ordered)
        investors = [n for n in nodes.values() if n[5] == "Investors"]
        self.assertEqual(len(investors), 11)
        for x, y, w, h, _, _ in investors:
            self.assertTrue(390 <= x and x + w <= 910 and 350 <= y and y + h <= 880)
        for i, a in enumerate(investors):
            for b in investors[i+1:]:
                self.assertTrue(a[0]+a[2]<=b[0] or b[0]+b[2]<=a[0]
                                or a[1]+a[3]<=b[1] or b[1]+b[3]<=a[1])
        self.assertNotIn("ptf", NODES)
        self.assertNotIn("pension", NODES)
        self.assertIn("Principal trading", draw_map("Repo Market"))
        self.assertIn("Pension funds", draw_map("Repo Market"))

    def test_initial_map_has_no_connections(self):
        svg = ET.fromstring(draw_map(None))
        ns = {"svg": "http://www.w3.org/2000/svg"}
        self.assertEqual(svg.findall(".//svg:polyline", ns), [])
        self.assertTrue(svg.findall(".//svg:text", ns))
        selected = ET.fromstring(draw_map("Fed Funds Market"))
        self.assertTrue(selected.findall(".//svg:polyline", ns))

    def test_reserve_map_shows_treasury_tga_context(self):
        svg = ET.fromstring(draw_map("Reserve balances"))
        ns = {"svg": "http://www.w3.org/2000/svg"}
        arrows = svg.findall(".//svg:polyline", ns)
        treasury_to_tga = [arrow for arrow in arrows if arrow.get("points") == "850,980 850,905 335,905 335,820 315,820"]
        self.assertEqual(len(treasury_to_tga), 1)
        self.assertEqual(treasury_to_tga[0].get("marker-end"), "url(#context)")
        self.assertEqual(treasury_to_tga[0].get("stroke"), "#87918d")
        funding_routes = (
            "555,970 555,960 375,960 375,248 640,248 640,230",
            "900,980 900,955 950,955 950,248 670,248 670,230",
        )
        self.assertEqual(len([a for a in arrows if a.get("stroke-dasharray") == "6 5"]), 2)
        group_box = [r for r in svg.findall(".//svg:rect", ns)
                     if (r.get("x"), r.get("y"), r.get("width"), r.get("height")) == ("370", "150", "570", "80")]
        self.assertEqual(len(group_box), 1)
        reserve_arrows = [a for a in arrows if a.get("stroke") == "#b54c50" and not a.get("stroke-dasharray")]
        self.assertEqual(len(reserve_arrows), 1)
        self.assertEqual(reserve_arrows[0].get("points"), "370,190 315,190")
        self.assertEqual(reserve_arrows[0].get("marker-end"), "url(#a0)")
        other_deposit_routes = [a for a in arrows if a.get("stroke") == "#87918d"]
        self.assertEqual(len(other_deposit_routes), 2)
        self.assertTrue(any(a.get("points") == "362,1010 350,1010 350,985 315,985" for a in other_deposit_routes))
        for route in funding_routes:
            payment = [arrow for arrow in arrows if arrow.get("points") == route]
            self.assertEqual(len(payment), 1)
            self.assertEqual(payment[0].get("stroke"), "#b54c50")
            self.assertEqual(payment[0].get("stroke-dasharray"), "6 5")
            self.assertEqual(payment[0].get("marker-end"), "url(#a0)")
        # Neither the Treasury nor TGA label should be in a muted SVG group.
        for group in svg.findall(".//svg:g", ns):
            self.assertNotIn(" ".join(group.itertext()), ("U.S. Treasury", "Treasury General Account"))
        overview = ET.fromstring(draw_map("All relationships"))
        self.assertFalse(any(arrow.get("points") == treasury_to_tga[0].get("points")
                             for arrow in overview.findall(".//svg:polyline", ns)))

    def test_registry_is_lazy(self):
        self.assertNotIn("services.reserve_data", sys.modules)

    def test_section_imports(self):
        for path in SECTIONS.values():
            with self.subTest(path=path):
                self.assertTrue(callable(importlib.import_module(path).render))


if __name__ == "__main__":
    unittest.main()
