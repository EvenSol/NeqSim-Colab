"""Regression tests for catalog-only and full front-page builds."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from front_page import build


class FrontPageBuildTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.notebooks = root / "notebooks"
        self.figures = root / "figures"
        self.notebooks.mkdir()
        self.figures.mkdir()
        self.card = self.figures / "card_basics.png"
        self.thumb = self.figures / "thumb_featured.png"
        self.card.write_bytes(b"existing card")
        self.thumb.write_bytes(b"existing thumbnail")
        self.start = self.notebooks / build.START
        self.part = root / "part1.json"
        self.catalog = self.notebooks / "catalog" / "part1_getting_started.ipynb"
        self.enterContext(patch.multiple(
            build,
            NB=self.notebooks,
            FIG=self.figures,
            CARDS=[("basics", "Getting started", [1], "#2563eb")],
            BEST=[("featured", "featured.ipynb", 0, "Featured", "Beginner")],
            __file__=str(root / "build.py"),
        ))
        self.enterContext(patch.object(build, "notebook_link", side_effect=build.colab))

    def write_part(self, title):
        self.part.write_text(json.dumps({"sections": [
            {"title": "Examples", "intro": "", "items": [
                ["Beginner", "featured.ipynb", title, "A catalog entry"],
            ]},
        ]}), encoding="utf-8")

    def test_pages_only_refreshes_catalog_without_touching_pngs(self):
        self.write_part("Old example")
        build.main(["--pages-only"])
        start = json.loads(self.start.read_text(encoding="utf-8"))
        example = next(cell for cell in start["cells"] if cell["id"] == "example")
        example["execution_count"] = 4
        example["outputs"] = [{"output_type": "stream", "name": "stdout", "text": ["saved\n"]}]
        self.start.write_text(json.dumps(start), encoding="utf-8")
        self.write_part("New example")
        images_before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in (self.card, self.thumb)]

        with patch.object(build, "draw_card") as draw, patch.object(build, "thumbnail") as thumbnail:
            build.main(["--pages-only"])
            draw.assert_not_called()
            thumbnail.assert_not_called()

        self.assertIn("New example", self.catalog.read_text(encoding="utf-8"))
        self.assertNotIn("Old example", self.catalog.read_text(encoding="utf-8"))
        self.assertEqual(images_before, [(p.read_bytes(), p.stat().st_mtime_ns) for p in (self.card, self.thumb)])
        cells = json.loads(self.start.read_text(encoding="utf-8"))["cells"]
        self.assertEqual(example, next(cell for cell in cells if cell["id"] == "example"))

    def test_missing_png_fails_before_writing_pages(self):
        self.write_part("Example")
        self.thumb.unlink()
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as failure:
            build.main(["--pages-only"])
        self.assertEqual(2, failure.exception.code)
        self.assertIn("thumb_featured.png", stderr.getvalue())
        self.assertIn("Run without --pages-only", stderr.getvalue())
        self.assertFalse(self.start.exists())
        self.assertFalse(self.catalog.exists())

    def test_default_still_renders_images_and_writes_pages(self):
        self.write_part("Example")
        with patch.object(build, "draw_card") as draw, patch.object(build, "thumbnail") as thumbnail:
            build.main([])
            draw.assert_called_once_with("basics", "Getting started", "Part 1", "#2563eb")
            thumbnail.assert_called_once_with("featured", "featured.ipynb", 0)
        self.assertTrue(self.start.is_file())
        self.assertTrue(self.catalog.is_file())


if __name__ == "__main__":
    unittest.main()
