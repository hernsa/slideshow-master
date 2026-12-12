"""Apply native transitions and export slides with desktop PowerPoint."""
import argparse
import shutil
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory


def render(pptx, out, fades=(1,), animate=None, morphs=()):
    from win32com.client.gencache import EnsureDispatch
    import pythoncom
    import win32com.client

    source, out = Path(pptx).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    original_hash = hashlib.sha256(source.read_bytes()).digest()
    owned = False
    try:
        app = win32com.client.GetActiveObject("PowerPoint.Application")
    except pythoncom.com_error:
        app = EnsureDispatch("PowerPoint.Application")
        owned = True
    try:
        _render_with_app(app, source, out, original_hash, fades, animate, morphs)
    finally:
        if owned and app.Presentations.Count == 0:
            app.Quit()


def _render_with_app(app, source, out, original_hash, fades, animate, morphs):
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
        backups = Path(tmp) / "backups"
        backups.mkdir()
        old = list(out.glob("s[0-9]*.png"))
        for path in old:
            shutil.copyfile(path, backups / path.name)
        shutil.copyfile(source, backups / source.name)
        try:
            for image in images:
                shutil.copyfile(image, out / image.name)
            for path in old:
                if path.name not in {p.name for p in images}:
                    path.unlink()
            work.replace(source)
        except BaseException:
            for path in out.glob("s[0-9]*.png"):
                if path.name not in {p.name for p in old}:
                    path.unlink()
            for path in old:
                shutil.copyfile(backups / path.name, path)
            shutil.copyfile(backups / source.name, source)
            raise
    print("renders in", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--fades", default="1")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--morphs", default="")
    opts = parser.parse_args()
    render(opts.deck, opts.out or opts.deck.parent / "renders",
           {int(i) for i in opts.fades.split(",") if i},
           morphs={int(i) for i in opts.morphs.split(",") if i})
