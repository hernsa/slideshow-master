"""Create a rebuildable visual exercise from a red-and-green produce photo."""
import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps
from scaffold import BUILD_TMPL, MOTION_TMPL, scaffold


PAGES = '''
PAPER, FOREST, TOMATO = "FFF2D6", "103D2C", "E33D24"


def shelf(slide, x, y, w, h):
    pic = rect_pic(slide, "!!shelf", ASSETS / "market.jpg", x, y, w, h)
    no_line(pic)
    set_alt(pic, "A small patch of red peppers breaks up rows of green produce.")


def main():
    s = new_slide()
    solid_bg(s, PAPER)
    shelf(s, 6.48, 0, SW - 6.48, SH)
    body(s, "A FIELD GUIDE TO COLOUR", .58, .52, 5.7, 13, FOREST, name="series")
    title(s, "Find", .52, 1.98, 5.8, 90, FOREST, name="verb")
    title(s, "the red.", .52, 3.25, 5.86, 75, TOMATO, name="target")
    body(s, "Where did your eyes land first?", .58, 6.30, 5.8, 19, FOREST)
    set_notes(s, "Give the room a moment to scan. Ask for a location, not a colour name.")

    s = new_slide()
    solid_bg(s, FOREST)
    shelf(s, 0, 0, SW, 5.62)
    title(s, "The peppers.", .52, 5.94, 6.1, 43, PAPER)
    body(s, "A little red, surrounded by green.", 6.62, 6.21, 6.5, 21, PAPER)
    set_notes(s, "Point to the cluster near the middle. Would it stand out as much in a red crate?")

    s = new_slide()
    solid_bg(s, FOREST)
    title(s, "Change the neighbours.", .55, .48, 12.4, 54, PAPER)
    for i in range(11):
        dot(s, "sample-%d" % i, 1.1 + 1.11*i, 3.73, .91,
            TOMATO if i == 5 else "55895D")
    body(s, "6", 6.20, 4.35, .9, 22, PAPER, align="center")
    body(s, "Keep one red.", .62, 5.59, 6, 29, PAPER, name="rule")
    body(s, "Let the greens do the work.", .62, 6.25, 9, 21, PAPER, name="answer")
    dot(s, "traveller", 13.85, 3.73, .18, PAPER)
    set_notes(s, "This simplified shelf uses colour to direct attention. Also mark the chosen item by position: sixth from the left.")
    _pres().save(OUT)


if __name__ == "__main__":
    main()
'''

TIMELINE = '''
FADE_SLIDES = {1, 3}
CINEMATIC_SLIDES = {3}


def animate(pres):
    first = pres.Slides(1)
    stagger_entrances(first, [(n, first.Shapes(n)) for n in ("series", "verb", "target")])
    # Let the photograph change scale without another entrance on slide 2.
    last = pres.Slides(3)
    add_wipe_entrance(last, last.Shapes("rule"), WIPE_RIGHT, 100)
    add_zoom_entrance(last, last.Shapes("answer"), 220)
    parked_flight(last, "traveller", 13.76, 6.56, duration_ms=550, delay_ms=340)


if __name__ == "__main__":
    render(PPTX, OUT, FADE_SLIDES, animate, morphs={2})
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--credit", required=True)
    args = parser.parse_args()
    root = args.project.resolve()
    if root.exists():
        parser.error("choose a new project directory")
    with Image.open(args.photo) as original:
        photo = ImageOps.exif_transpose(original).convert("RGB")
    photo.thumbnail((1500, 1500))
    scaffold(root, BUILD_TMPL.split("def s1_title():")[0] + PAGES,
             MOTION_TMPL.split("def animate(pres):")[0] + TIMELINE)
    photo.save(root / "assets/market.jpg", quality=78, optimize=True)
    (root / "assets/CREDITS.md").write_text("market.jpg — " + args.credit + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(root / "build.py")], check=True)


if __name__ == "__main__":
    main()
