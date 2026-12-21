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

    def test_registry_is_lazy(self):
        self.assertNotIn("services.reserve_data", sys.modules)

    def test_section_imports(self):
        for path in SECTIONS.values():
            with self.subTest(path=path):
                self.assertTrue(callable(importlib.import_module(path).render))


if __name__ == "__main__":
    unittest.main()
