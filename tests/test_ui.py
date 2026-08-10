# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.sf_ui import SFElementNode, Text, Button, Column, SFDiff, TerminalRenderer, WebRenderer

class TestSFUI(unittest.TestCase):
    def test_element_creation_and_styling(self):
        t = Text("Halo SpeedFly").bold().muted()
        self.assertEqual(t.element_type, "Text")
        self.assertEqual(t.props["content"], "Halo SpeedFly")
        self.assertEqual(t.styles["font-weight"], "bold")
        self.assertEqual(t.styles["color"], "#94a3b8")

    def test_diff_algorithm(self):
        t1 = Text("Lama")
        t2 = Text("Baru")
        patches = SFDiff.diff(t1, t2)
        self.assertEqual(len(patches), 1)
        self.assertIn("UPDATE_PROPS", patches[0])

    def test_web_rendering(self):
        col = Column([Text("Judul").bold(), Button("Klik")])
        html = WebRenderer.render_to_html(col, title="Test App")
        self.assertIn("<title>Test App — SpeedFly UI</title>", html)
        self.assertIn("sf-container", html)
        self.assertIn("sf-button", html)

if __name__ == '__main__':
    unittest.main()
