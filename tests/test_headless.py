"""Imports and legacy drawing paths without a Tk display or canvasvg."""

import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import MagicMock, patch

from foldingcurves.squaregrid import FoldingSequence, draw_squaregrid_word


class Headless(unittest.TestCase):
    def test_import_and_compute_without_gui_dependencies(self):
        # New interpreter: forbid importing either optional dependency at all.
        code = """
import importlib.abc
import sys
class BlockGUI(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, *args):
        if fullname.split('.')[0] in ('turtle', 'tkinter', 'canvasvg'):
            raise AssertionError('GUI dependency imported: ' + fullname)
sys.meta_path.insert(0, BlockGUI())
from foldingcurves.squaregrid import FoldingSequence, end_squaregrid_word
from foldingcurves.reproduce import reproduce
f = FoldingSequence('+')
assert f.boundary_morphism('R') == 'Rr'
assert end_squaregrid_word(f.folding_morphism('A')) == (1,-1)
assert reproduce('I')['path_counts']['B'] == 57853
"""
        env = dict(os.environ)
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)
        subprocess.run([sys.executable, "-c", code], env=env, check=True)

    @unittest.skipUnless(os.environ.get("FOLDINGCURVES_GUI_SMOKE") == "1",
                         "opt-in real display / canvasvg smoke test")
    def test_real_svg_export(self):
        import turtle
        with tempfile.TemporaryDirectory() as directory:
            filename = str(Path(directory) / "dragon.svg")
            try:
                FoldingSequence("+").turtledraw_foldingcurve(
                    2, filename=filename, draw_boundary=True)
                root = ET.parse(filename).getroot()
                self.assertTrue(root.tag.endswith("svg"))
                self.assertGreater(len(root), 0)
            finally:
                turtle.bye()

    def test_drawing_delegates_to_turtle_and_exports_svg(self):
        # Exercise the same public drawing methods with a stand-in backend.
        # This checks the call flow and lazy initialization, not visual output.
        turtle = MagicMock()
        screen = turtle.Screen.return_value
        canvasvg = MagicMock()
        def save_stub(filename, canvas):
            Path(filename).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        canvasvg.saveall.side_effect = save_stub
        with patch.dict(sys.modules, {"turtle": turtle, "canvasvg": canvasvg}):
            with tempfile.TemporaryDirectory() as directory:
                filename = str(Path(directory)/"dragon.svg")
                FoldingSequence("+").turtledraw_foldingcurve(
                    2, filename=filename, draw_boundary=True, rounded_corners=0)
                self.assertTrue(Path(filename).read_text().startswith("<svg"))
                self.assertTrue(screen._root.withdraw.called)
                self.assertTrue(turtle.forward.called)
                self.assertTrue(turtle.right.called)
                self.assertTrue(turtle.left.called)
                canvasvg.saveall.assert_called_once_with(
                    filename, screen.getcanvas.return_value)
                screen.update.assert_called_once()
                screen.clear.assert_called_once()
                draw_squaregrid_word("A+A", 1, rounded_corners=0.2)
                turtle.circle.assert_called()
                # The earlier typo remains a compatible alias.
                from foldingcurves.squaregrid import draw_sqauregrid_word
                self.assertIs(draw_squaregrid_word, draw_sqauregrid_word)


if __name__ == "__main__":
    unittest.main()
