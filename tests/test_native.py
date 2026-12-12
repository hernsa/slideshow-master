import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/slideshow/scripts"


class Native(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, script, *args):
        return subprocess.run([sys.executable, SCRIPTS / script, *args],
                              text=True, capture_output=True)

    def test_photo_example(self):
        photo = self.root / "source.jpg"
        Image.new("RGB", (1200, 800), "green").save(photo)
        project = self.root / "photo example"
        result = self.cli("example.py", project, photo, "--credit", "Test fixture")
        self.assertEqual(result.returncode, 0, result.stderr)
        deck = project / "deck.pptx"
        result = self.cli("verify-pptx.py", deck, "--content-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        slides = Presentation(deck).slides
        self.assertEqual(len(slides), 3)
        for slide in list(slides)[:2]:
            self.assertIn("!!shelf", {s.name for s in slide.shapes})

    def test_preserves_project(self):
        self.assertEqual(self.cli("scaffold.py", self.root).returncode, 0)
        build = self.root / "build.py"
        build.write_text("my work")
        self.cli("scaffold.py", self.root)
        self.assertEqual(build.read_text(), "my work")

    def test_source_collection(self):
        photo = self.root / "original.png"
        Image.new("RGB", (3600, 1800), "blue").save(photo)
        project = self.root / "field study"
        project.mkdir()
        manifest = project / "sources.json"
        manifest.write_text(json.dumps({"river": {
            "src": str(photo), "credit": "Field team, supplied",
            "role": "Water level at the bridge"}}))
        result = self.cli("collect.py", manifest)
        self.assertEqual(result.returncode, 0, result.stderr)
        assets = project / "assets"
        self.assertEqual((assets / "originals/river.png").read_bytes(), photo.read_bytes())
        with Image.open(assets / "river.jpg") as im:
            self.assertEqual(im.size, (1920, 960))
        self.assertIn("Water level", (assets / "CREDITS.md").read_text(encoding="utf-8"))
        self.assertTrue((project / "sources-contact.jpg").is_file())
        self.assertNotEqual(self.cli("collect.py", manifest).returncode, 0)
        (project / "build.py").write_text('def filename(key): return key + ".jpg"')
        result = self.cli("verify-images.py", project)
        self.assertIn("1 image(s) verified", result.stdout)
        (assets / "river.jpg").unlink()
        self.assertNotEqual(self.cli("verify-images.py", project).returncode, 0)

    def test_image_free_build(self):
        (self.root / "build.py").write_text("from pptx import Presentation")
        self.assertEqual(self.cli("verify-images.py", self.root).returncode, 0)

    def verify(self, timing="", advance="", *flags, transition="<p:fade/>"):
        deck = Presentation()
        deck.slide_width = Inches(13.333)
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.notes_slide.notes_text_frame.text = "Discuss the trade-off."
        slide.shapes.add_textbox(0, 0, Inches(5), Inches(1)).text = "Decision"
        slide._element.append(parse_xml(
            f'<p:transition {nsdecls("p")} {advance}>{transition}</p:transition>'))
        if timing:
            slide._element.append(parse_xml(
                f'<p:timing {nsdecls("p")}><p:tnLst>{timing}</p:tnLst></p:timing>'))
        path = self.root / "test.pptx"
        deck.save(path)
        result = self.cli("verify-pptx.py", path, "--allow-text-only", *flags)
        self.assertFalse(result.stderr, result.stderr)
        return result

    def test_manual(self):
        self.assertEqual(self.verify().returncode, 0)
        self.assertIn("advance", self.verify("", 'advClick="0"').stdout)
        self.assertEqual(self.verify(transition='<m:morph xmlns:m="http://schemas.microsoft.com/office/powerpoint/2015/09/main"/>').returncode, 1)

    def test_click(self):
        self.assertIn("click-trigger", self.verify('<p:cTn nodeType="clickEffect"/>').stdout)

    def test_path(self):
        path = '<p:cTn presetClass="path" presetID="1"><p:animMotion/></p:cTn>'
        self.assertIn("cinematic", self.verify(path).stdout)
        self.assertIn("budget", self.verify(path * 4, "", "--cinematic", "1").stdout)
