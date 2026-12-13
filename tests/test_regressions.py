import importlib.util
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from pptx import Presentation

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/slideshow/scripts"
sys.path.insert(0, str(SCRIPTS))


class Regressions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "assets").mkdir()
        (self.root / "build.py").write_text("# unused.jpg\n", encoding="utf-8")

    def images(self):
        return subprocess.run([sys.executable, SCRIPTS / "verify-images.py", self.root],
                              capture_output=True, text=True)

    def test_comments_are_not_assets(self):
        self.assertEqual(self.images().returncode, 0)

    def test_computed_embedded_image_requires_exact_credit(self):
        image = self.root / "assets/cat.jpg"
        Image.new("RGB", (30, 30), "green").save(image)
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.shapes.add_picture(str(image), 0, 0)
        deck.save(self.root / "deck.pptx")
        credit = self.root / "assets/CREDITS.md"
        for value in ("bobcat.jpg — another photo", "cat.jpg — "):
            credit.write_text(value, encoding="utf-8")
            self.assertNotEqual(self.images().returncode, 0)
        credit.write_text("cat.jpg — Original test photograph by the test author", encoding="utf-8")
        self.assertEqual(self.images().returncode, 0)
        image.unlink()
        self.assertNotEqual(self.images().returncode, 0)

    def test_portrait_height_is_checked(self):
        Image.new("RGB", (10, 2500)).save(self.root / "assets/tall.jpg")
        (self.root / "assets/CREDITS.md").write_text("tall.jpg — Test author", encoding="utf-8")
        self.assertIn("dimensions exceed limit", self.images().stdout)

    def test_truncated_jpeg_is_rejected(self):
        image = self.root / "assets/broken.jpg"
        Image.new("RGB", (600, 600), "blue").save(image)
        image.write_bytes(image.read_bytes()[:-50])
        (self.root / "assets/CREDITS.md").write_text("broken.jpg — Test author", encoding="utf-8")
        self.assertNotEqual(self.images().returncode, 0)

    def test_collection_failure_can_be_retried(self):
        import json
        spec = importlib.util.spec_from_file_location("collector", SCRIPTS / "collect.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        source = self.root / "photo.jpg"
        Image.new("RGB", (30, 30)).save(source)
        manifest = self.root / "sources.json"
        manifest.write_text(json.dumps({"photo": {"src": str(source), "credit": "Test author", "role": "Test"}}))
        rename = Path.replace
        def fail_sheet(path, destination):
            if Path(destination).name == "sources-contact.jpg":
                raise PermissionError("synthetic contact sheet failure")
            return rename(path, destination)
        with patch.object(Path, "replace", fail_sheet):
            with self.assertRaises(PermissionError):
                module.collect(manifest)
        self.assertFalse((self.root / "assets/photo.jpg").exists())
        module.collect(manifest)
        self.assertTrue((self.root / "sources-contact.jpg").exists())

    def renderer(self):
        spec = importlib.util.spec_from_file_location("renderer", SCRIPTS / "render.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_render_removes_stale_images_and_rolls_back_failed_publication(self):
        module = self.renderer()
        deck = self.root / "deck.pptx"
        out = self.root / "renders"
        out.mkdir()
        deck.write_bytes(b"old deck")
        for i in (1, 2, 3):
            (out / f"s{i}.png").write_bytes(b"old preview")

        class Slide:
            SlideShowTransition = types.SimpleNamespace()
            def Export(self, name, *_):
                Image.new("RGB", (1920, 1080)).save(name)

        class Slides(list):
            Count = property(len)

        slides = Slides([Slide(), Slide()])
        class Pres:
            Slides = slides
            def Save(self): self.work.write_bytes(b"new deck")
            def Close(self): pass

        def open_deck(work, **_):
            pres = Pres()
            pres.work = Path(work)
            return pres

        app = types.SimpleNamespace(Presentations=types.SimpleNamespace(Open=open_deck))
        fake = types.SimpleNamespace(EnsureDispatch=lambda _: app)
        with patch.object(module.shutil, "copyfile", wraps=module.shutil.copyfile):
            module._render_with_app(app, deck, out, __import__("hashlib").sha256(deck.read_bytes()).digest(), (1,), None, ())
            self.assertFalse((out / "s3.png").exists())
            deck.write_bytes(b"old deck")
            old = {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}
            import publication
            copy = publication.atomic_copy
            failed = False
            def fail_once(src, dest):
                nonlocal failed
                if Path(dest) == out / "s2.png" and not failed:
                    failed = True
                    raise PermissionError("simulated busy preview")
                return copy(src, dest)
            with patch.object(publication, "atomic_copy", fail_once):
                with self.assertRaises(PermissionError):
                    module._render_with_app(app, deck, out, __import__("hashlib").sha256(deck.read_bytes()).digest(), (1,), None, ())
            self.assertEqual(deck.read_bytes(), b"old deck")
            self.assertEqual(old, {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()})

    def test_table_and_chart_defaults(self):
        spec = importlib.util.spec_from_file_location("scaffold", SCRIPTS / "scaffold.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.scaffold(self.root / "project")
        build = self.root / "project/build.py"
        spec = importlib.util.spec_from_file_location("generated", build)
        generated = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(generated)
        slide = generated.new_slide()
        table = generated.table(slide, "table", 1, 1, 5, 2, [["Name", "Value"], ["A", "2"]])
        self.assertEqual(str(table.table.cell(0, 0).text_frame.paragraphs[0].runs[0].font.color.rgb), "000000")
        chart = generated.chart(slide, "chart", 1, 3, 5, 3, ["A", "B"], [("Before", [1, 2]), ("After", [2, 3])])
        self.assertTrue(chart.chart.has_legend)
