"""Apply native transitions and export slides with desktop PowerPoint."""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory


def render(pptx, out, fades=(1,), animate=None):
    from win32com.client.gencache import EnsureDispatch

    source, out = Path(pptx).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    app = EnsureDispatch("PowerPoint.Application")
    with TemporaryDirectory(dir=source.parent) as tmp:
        work = Path(tmp) / source.name
        shutil.copyfile(source, work)
        pres = app.Presentations.Open(str(work), WithWindow=False)
        try:
            if set(fades) - set(range(1, pres.Slides.Count + 1)):
                raise ValueError("fade slide outside deck")
            for i, slide in enumerate(pres.Slides, 1):
                if animate and slide.TimeLine.MainSequence.Count:
                    raise ValueError("existing effects: rebuild with build.py before motion.py")
                transition = slide.SlideShowTransition
                transition.EntryEffect = 1793 if i in fades else 3954
                transition.AdvanceOnTime = False
                transition.AdvanceOnClick = True
            if animate:
                animate(pres)
            pres.Save()
            for i, slide in enumerate(pres.Slides, 1):
                slide.Export(str(Path(tmp) / f"s{i}.png"), "PNG", 1920, 1080)
        finally:
            pres.Saved = True
            pres.Close()
        work.replace(source)
        for image in Path(tmp).glob("s*.png"):
            shutil.copyfile(image, out / image.name)
    print("renders in", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--fades", default="1")
    parser.add_argument("--out", type=Path)
    opts = parser.parse_args()
    render(opts.deck, opts.out or opts.deck.parent / "renders",
           {int(i) for i in opts.fades.split(",") if i})
