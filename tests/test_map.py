import importlib
import sys
import unittest
import xml.etree.ElementTree as ET

from sections.registry import SECTIONS
from components.transactions import TRANSACTIONS, NODES
from components.market_map import draw_map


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
            "555,970 555,960 375,960 375,255 480,255 480,230",
            "900,980 900,955 950,955 950,255 870,255 870,230",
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
