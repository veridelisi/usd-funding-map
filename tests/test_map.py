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
        treasury_payment_routes = (
            "900,980 900,955 950,955 950,190 930,190",
            "950,340 515,340 515,220",
        )
        for route in treasury_payment_routes:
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
