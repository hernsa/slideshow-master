"""Check native slide content, then optionally the saved PowerPoint timeline."""
import argparse
import hashlib
import re
from collections import Counter
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn


def shapes(items):
    for shape in items:
        yield shape
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from shapes(shape.shapes)


def check_motion(root, cinematic, shared):
    transitions = list(root.iter(qn("p:transition")))
    if not transitions or not any(len(t) for t in transitions):
        yield "missing transition"
    for t in transitions:
        if t.get("advTm") is not None or t.get("advClick", "1") in ("0", "false", "off"):
            yield "manual advance required"
    if any(node.tag.endswith("}morph") for t in transitions for node in t):
        if not shared:
            yield "Morph needs a shared named object"
    effects = []
    for node in root.iter(qn("p:cTn")):
        kind = node.get("nodeType")
        if kind in ("clickEffect", "interactiveSeq"):
            yield "click-trigger animation consumes Next"
        if kind in ("clickEffect", "afterEffect", "withEffect") or node.get("presetClass"):
            effects.append(node)
    if any(c.get("evt") in ("onClick", "onDblClick") for c in root.iter(qn("p:cond"))):
        yield "click-trigger condition"
    ids = {node.get("id") for node in root.iter(qn("p:cNvPr"))}
    for target in root.iter(qn("p:spTgt")):
        if target.get("spid") not in ids:
            yield "animation target does not exist"
    for node in root.iter(qn("p:cTn")):
        value = node.get("dur")
        if value and value.isdigit() and int(value) > 10000:
            yield "animation duration exceeds 10 seconds"
    for node in root.iter(qn("p:cond")):
        value = node.get("delay")
        if value and value.isdigit() and int(value) > 10000:
            yield "animation delay exceeds 10 seconds"
    if len(effects) > 3:
        yield f"animation budget exceeded ({len(effects)}/3)"
    allowed = {"10", "22", "26"} if cinematic else {"10"}
    for effect in effects:
        cls = effect.get("presetClass")
        if cls == "path" and cinematic:
            continue
        if cls != "entr" or effect.get("presetID") not in allowed:
            yield f"unexpected {cls} preset {effect.get('presetID')} (check --cinematic)"
    if not cinematic and any(True for _ in root.iter(qn("p:animMotion"))):
        yield "motion path requires --cinematic"
    print(f"effects={len(effects)}", end=" ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--content-only", action="store_true")
    parser.add_argument("--cinematic", type=int)
    parser.add_argument("--min-rasters", type=int, default=0)
    parser.add_argument("--allow-text-only", action="store_true", help="legacy; now default")
    args = parser.parse_args()
    deck = Presentation(args.deck)
    errors, previous, photos = [], set(), set()
    if not deck.slides or abs(deck.slide_width / deck.slide_height - 16 / 9) > .001:
        errors.append("expected nonempty 16:9 deck")
    if args.cinematic is not None and not 1 <= args.cinematic <= len(deck.slides):
        parser.error("--cinematic requires one existing slide number")
    if args.min_rasters < 0:
        parser.error("negative image count")
    for i, slide in enumerate(deck.slides, 1):
        issues = []
        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        if not notes or not notes.text.strip():
            issues.append("missing speaker notes")
        names = Counter()
        for shape in shapes(slide.shapes):
            if shape.name:
                names[shape.name] += 1
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                photos.add(hashlib.sha256(shape.image.blob).digest())
            if shape.has_text_frame and shape.text.strip():
                if re.search(r"\b(?:TODO|TBD|lorem ipsum|click to add)\b", shape.text, re.I):
                    issues.append(f"placeholder in {shape.name}")
                if shape._element.getparent().tag == qn("p:spTree") and not shape.name.startswith("park-"):
                    if (shape.left < -9144 or shape.top < -9144 or
                            shape.left + shape.width > deck.slide_width + 9144 or
                            shape.top + shape.height > deck.slide_height + 9144):
                        issues.append(f"text outside canvas: {shape.name}")
        anchors = {n for n in names if n.startswith("!!")}
        issues.extend(f"duplicate Morph name: {n}" for n in names if n.startswith("!!") and names[n] > 1)
        print(f"slide {i}:", end=" ")
        if not args.content_only:
            issues.extend(check_motion(slide._element, i == args.cinematic, i > 1 and anchors & previous))
        previous = anchors
        print("; ".join(issues) or "OK")
        errors.extend(issues)
    if len(photos) < args.min_rasters:
        errors.append(f"need {args.min_rasters} unique images, found {len(photos)}")
    if errors:
        print("FAIL: " + "; ".join(errors))
        raise SystemExit(1)
    print(f"OK: {len(deck.slides)} slides, {len(photos)} unique images")


if __name__ == "__main__":
    main()
