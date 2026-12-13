"""Apply native transitions and export slides with desktop PowerPoint."""
import argparse
import shutil
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory


def render(pptx, out, fades=(1,), animate=None, morphs=(), timeout=180):
    import inspect
    import json
    import subprocess
    import sys
    import psutil
    from publication import recover, atomic_json

    if timeout <= 0:
        raise ValueError("timeout must be positive")
    source, out = Path(pptx).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    # Windows byte locking is released by the OS even when the parent crashes.
    import msvcrt
    lock = source.with_name(source.name + ".render.lock").open("a+b")
    try:
        lock.seek(0)
        if not lock.read(1):
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError("Another render owns this deck") from exc
        lease = source.with_name(source.name + ".worker.json")
        if lease.exists():
            old = json.loads(lease.read_text(encoding="utf-8"))
            try:
                if psutil.Process(old["pid"]).create_time() == old["created"]:
                    raise RuntimeError("A previous PowerPoint worker is still running")
            except psutil.NoSuchProcess:
                pass
        recover(source, out)
        with TemporaryDirectory(dir=source.parent) as temp:
            folder = Path(temp)
            callback = None
            if animate:
                callback = {"file": inspect.getsourcefile(animate), "name": animate.__name__}
                if not callback["file"] or "<" in callback["name"]:
                    raise ValueError("Animation callback must be a named module-level function")
            job = folder / "job.json"
            job.write_text(json.dumps({"source": str(source), "out": str(out),
                "fades": list(fades), "morphs": list(morphs), "callback": callback, "timeout": timeout}), encoding="utf-8")
            log = folder / "worker.log"
            with log.open("w", encoding="utf-8") as stream:
                child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker", str(job)],
                    stdout=stream, stderr=subprocess.STDOUT)
                process = psutil.Process(child.pid)
                atomic_json(lease, {"pid": child.pid, "created": process.create_time()})
                wait_worker(child, timeout, folder / "owner.json", source, out)
            if child.returncode:
                terminate_owned(folder / "owner.json")
                recover(source, out)
                raise RuntimeError("PowerPoint worker failed:\n" + log.read_text(encoding="utf-8", errors="replace")[-4000:])
    finally:
        lock.close()


def wait_worker(child, timeout, owner, source, out):
    from publication import recover
    try:
        child.wait(timeout=timeout)
    except BaseException:
        child.kill()
        child.wait(timeout=10)
        terminate_owned(owner)
        recover(source, out)
        raise


def terminate_owned(record):
    import json
    import psutil
    if not record.exists():
        return
    owner = json.loads(record.read_text(encoding="utf-8"))
    try:
        process = psutil.Process(owner["pid"])
        if process.create_time() == owner["created"] and process.name().lower() == "powerpnt.exe":
            process.kill()
            process.wait(timeout=10)
    except psutil.NoSuchProcess:
        pass


def worker(job):
    import json
    import runpy
    import sys
    import psutil
    import win32com.client
    from publication import atomic_json

    options = json.loads(job.read_text(encoding="utf-8"))
    import threading
    import os
    def expire():
        try:
            terminate_owned(job.parent / "owner.json")
        finally:
            os._exit(75)
    watchdog = threading.Timer(options["timeout"] + 5, expire)
    watchdog.daemon = True
    watchdog.start()
    callback = options["callback"]
    animate = None
    if callback:
        sys.path.insert(0, str(Path(callback["file"]).parent))
        animate = runpy.run_path(callback["file"], run_name="render_callback")[callback["name"]]
    before = {p.pid for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower() == "powerpnt.exe"}
    app = win32com.client.DispatchEx("PowerPoint.Application")
    created = [p for p in psutil.process_iter(["name"]) if p.pid not in before and (p.info["name"] or "").lower() == "powerpnt.exe"]
    if len(created) != 1:
        raise RuntimeError("Cannot identify a dedicated PowerPoint process; refusing to automate it")
    process = created[0]
    atomic_json(job.parent / "owner.json", {"pid": process.pid, "created": process.create_time()})
    try:
        source, out = Path(options["source"]), Path(options["out"])
        _render_with_app(app, source, out, hashlib.sha256(source.read_bytes()).digest(),
                         options["fades"], animate, options["morphs"], playback=True)
    finally:
        # COM Quit itself can block. This instance belongs solely to the worker.
        terminate_owned(job.parent / "owner.json")
        watchdog.cancel()


def _render_with_app(app, source, out, original_hash, fades, animate, morphs, playback=False):
    with TemporaryDirectory(dir=source.parent) as tmp:
        work = Path(tmp) / source.name
        shutil.copyfile(source, work)
        pres = app.Presentations.Open(str(work), WithWindow=False)
        try:
            if set(fades) - set(range(1, pres.Slides.Count + 1)):
                raise ValueError("fade slide outside deck")
            if set(morphs) - set(range(2, pres.Slides.Count + 1)):
                raise ValueError("Morph slide must have a preceding slide")
            for i in morphs:
                before = {s.Name for s in pres.Slides(i - 1).Shapes if s.Name.startswith("!!")}
                after = {s.Name for s in pres.Slides(i).Shapes if s.Name.startswith("!!")}
                if not before & after:
                    raise ValueError("Morph requires shared !! object names")
            for i, slide in enumerate(pres.Slides, 1):
                if animate and slide.TimeLine.MainSequence.Count:
                    raise ValueError("existing effects: rebuild with build.py before motion.py")
                transition = slide.SlideShowTransition
                transition.EntryEffect = 3954 if i in morphs else 1793
                transition.AdvanceOnTime = False
                transition.AdvanceOnClick = True
            if animate:
                animate(pres)
            count = pres.Slides.Count
            pres.Save()
            for i, slide in enumerate(pres.Slides, 1):
                slide.Export(str(Path(tmp) / f"s{i}.png"), "PNG", 1920, 1080)
        finally:
            pres.Saved = True
            pres.Close()
        if playback:
            from playback import verify_playback
            show = app.Presentations.Open(str(work), WithWindow=True)
            try:
                verify_playback(show, Path(tmp) / "playback.json")
            finally:
                for opened in list(app.Presentations):
                    if Path(opened.FullName).resolve() == work.resolve():
                        opened.Saved = True
                        opened.Close()
        if hashlib.sha256(source.read_bytes()).digest() != original_hash:
            raise RuntimeError("Source changed while rendering; refusing to overwrite edits")
        images = sorted(Path(tmp).glob("s*.png"))
        from PIL import Image
        if len(images) != count:
            raise RuntimeError("Incomplete render")
        for image in images:
            with Image.open(image) as raster:
                raster.load()
                if raster.size != (1920, 1080):
                    raise ValueError("Unexpected preview dimensions")
        from publication import publish
        publish(source, out, work, images, Path(tmp) / "playback.json" if playback else None)
    print("renders in", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, nargs="?")
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--timeout", type=float, default=180)
    parser.add_argument("--fades", default="1")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--morphs", default="")
    opts = parser.parse_args()
    if opts.worker:
        worker(opts.worker)
        raise SystemExit(0)
    if not opts.deck:
        parser.error("deck is required")
    render(opts.deck, opts.out or opts.deck.parent / "renders",
           {int(i) for i in opts.fades.split(",") if i},
           morphs={int(i) for i in opts.morphs.split(",") if i}, timeout=opts.timeout)
