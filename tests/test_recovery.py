import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/slideshow/scripts"
sys.path.insert(0, str(SCRIPTS))
import publication
from playback import verify_playback


class Recovery(unittest.TestCase):
    def test_process_crash_recovers_compatibility_and_keeps_complete_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "deck.pptx"
            source.write_bytes(b"original")
            out = root / "renders"
            out.mkdir()
            (out / "s1.png").write_bytes(b"old")
            stage = root / "new.pptx"
            stage.write_bytes(b"new")
            image = root / "s1.png"
            image.write_bytes(b"new image")
            script = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import publication as p
r=Path(sys.argv[2])
original=p.atomic_copy
def crash(src,dest):
    original(src,dest)
    if dest == r/'deck.pptx':
        os._exit(71)
p.atomic_copy=crash
p.publish(r/'deck.pptx',r/'renders',r/'new.pptx',[r/'s1.png'])
"""
            run = subprocess.run([sys.executable, "-c", script, str(SCRIPTS), str(root)])
            self.assertEqual(run.returncode, 71)
            self.assertEqual(source.read_bytes(), b"new")
            publication.recover(source, out)
            self.assertEqual(source.read_bytes(), b"original")
            self.assertEqual((out / "s1.png").read_bytes(), b"old")
            self.assertFalse((out / "current.json").exists())
            publication.publish(source, out, stage, [image])
            current = json.loads((out / "current.json").read_text())
            bundle = out / current["directory"]
            import hashlib
            for name, digest in current["files"].items():
                self.assertEqual(hashlib.sha256((bundle / name).read_bytes()).hexdigest(), digest)
            publication.recover(source, out)
            self.assertEqual(source.read_bytes(), b"new")

    def test_playback_detects_next_consumed_by_animation(self):
        class Slides:
            Count = 2
            def __call__(self, index):
                return types.SimpleNamespace(SlideShowTransition=types.SimpleNamespace(Duration=0),
                    TimeLine=types.SimpleNamespace(MainSequence=[]))
        for stuck in (False, True):
            class View:
                Slide = types.SimpleNamespace(SlideIndex=1)
                exited = False
                def Next(self):
                    if not stuck: self.Slide = types.SimpleNamespace(SlideIndex=2)
                def Exit(self): self.exited = True
            view = View()
            settings = types.SimpleNamespace(Run=lambda: types.SimpleNamespace(View=view))
            pres = types.SimpleNamespace(Slides=Slides(), SlideShowSettings=settings)
            with tempfile.TemporaryDirectory() as temp, patch("playback.time.sleep"):
                report = Path(temp) / "playback.json"
                if stuck:
                    with self.assertRaises(RuntimeError):
                        verify_playback(pres, report, timeout=.001)
                    self.assertFalse(report.exists())
                else:
                    verify_playback(pres, report)
                    self.assertEqual(json.loads(report.read_text())["slides"][0]["next"], 2)
                self.assertTrue(view.exited)

    @unittest.skipUnless(sys.platform == "win32" and os.environ.get("RUN_POWERPOINT_TESTS") == "1",
                         "requires an interactive Windows session with desktop PowerPoint")
    def test_native_playback_and_owned_com_timeout(self):
        import psutil
        from pptx import Presentation
        from pptx.util import Inches
        from render import render
        before = {p.pid for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower() == "powerpnt.exe"}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            deck = Presentation()
            for text in ("Opening", "Decision"):
                slide = deck.slides.add_slide(deck.slide_layouts[6])
                slide.shapes.add_textbox(0, 0, Inches(6), Inches(1)).text = text
            source = root / "deck.pptx"
            deck.save(source)
            render(source, root / "renders", timeout=90)
            current = json.loads((root / "renders/current.json").read_text())
            report = json.loads((root / "renders" / current["directory"] / "playback.json").read_text())
            self.assertEqual([r["slide"] for r in report["slides"]], [1, 2])
            # Force a hung callback after the worker has created its owned COM process.
            callback = root / "hung.py"
            callback.write_text("def animate(pres):\n import time\n time.sleep(90)\n")
            spec = importlib.util.spec_from_file_location("hung_callback", callback)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            with self.assertRaises(subprocess.TimeoutExpired):
                render(source, root / "renders", animate=module.animate, timeout=15)
            self.assertEqual(json.loads((root / "renders/current.json").read_text()), current)
        after = {p.pid for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower() == "powerpnt.exe"}
        self.assertEqual(after - before, set())

    def test_worker_timeout_terminates_hung_child(self):
        spec = importlib.util.spec_from_file_location("timeout_renderer", SCRIPTS / "render.py")
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
            with self.assertRaises(subprocess.TimeoutExpired):
                renderer.wait_worker(child, .1, root / "owner.json", root / "deck.pptx", root / "renders")
            self.assertIsNotNone(child.poll())

    def test_pid_reuse_is_never_killed(self):
        spec = importlib.util.spec_from_file_location("test_renderer", SCRIPTS / "render.py")
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        process = types.SimpleNamespace(create_time=lambda: 2, kill=unittest.mock.Mock())
        with tempfile.TemporaryDirectory() as temp, patch("psutil.Process", return_value=process):
            record = Path(temp) / "owner.json"
            record.write_text(json.dumps({"pid": 123, "created": 1}))
            renderer.terminate_owned(record)
            process.kill.assert_not_called()
