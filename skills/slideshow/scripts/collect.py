"""Collect a reviewed JSON shortlist into a project's local image library."""
import argparse
import json
import re
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageOps

LIMIT = 32 * 1024 * 1024


def read_source(folder, src):
    if src.startswith("https://"):
        request = Request(src, headers={"User-Agent": "SlideshowMaster/2.0 (https://github.com/hernsa/slideshow-master)"})
        stream = urlopen(request, timeout=30)
    else:
        stream = (folder / src).open("rb")
    with stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError(f"Source over 32 MiB: {src}")
    return data


def prepare(stage, key, data):
    with Image.open(BytesIO(data)) as source:
        suffix = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(source.format)
        if not suffix or source.width * source.height > 60_000_000:
            raise ValueError(f"{key}: use JPEG, PNG or WebP up to 60 megapixels")
        (stage / "originals" / (key + suffix)).write_bytes(data)
        alpha = "A" in source.getbands() or "transparency" in source.info
        image = ImageOps.exif_transpose(source).convert("RGBA" if alpha else "RGB")
    image.thumbnail((1920, 1920), Image.Resampling.LANCZOS)
    path = stage / (key + (".png" if alpha else ".jpg"))
    budget = (200 if "bg" in key else 400) * 1024
    for quality in (92, 85, 78, 75, 75, 75, 75, 75):
        image.save(path, quality=quality, optimize=True)
        if path.stat().st_size <= budget:
            return path.name, image
        if alpha or quality <= 78:
            image.thumbnail((max(1, int(image.width * .82)), max(1, int(image.height * .82))),
                            Image.Resampling.LANCZOS)
    raise ValueError(f"{key}: crop the original before collecting")


def collect(manifest):
    root = manifest.parent
    items = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(items, dict) or not 1 <= len(items) <= 60:
        raise ValueError("Expected 1–60 named sources")
    assets = root / "assets"
    credits = assets / "CREDITS.md"
    sheet = root / f"{manifest.stem}-contact.jpg"
    if sheet.exists():
        raise FileExistsError(sheet)
    board = Image.new("RGB", (960, 230 * ((len(items) + 2) // 3)), "#efede8")
    draw = ImageDraw.Draw(board)
    lines = []
    with TemporaryDirectory(dir=root) as temp:
        stage = Path(temp)
        (stage / "originals").mkdir()
        for i, (key, entry) in enumerate(items.items()):
            if not re.fullmatch("[a-z][a-z0-9_-]{0,39}", key):
                raise ValueError(f"Bad asset key: {key}")
            if any(assets.glob(key + ".*")) or any((assets / "originals").glob(key + ".*")):
                raise FileExistsError(key)
            src, credit, role = (entry[k].strip() for k in ("src", "credit", "role"))
            if not all((src, credit, role)):
                raise ValueError(f"{key}: source, credit and role required")
            name, im = prepare(stage, key, read_source(root, src))
            lines.append(f"- `{name}` — {role} · {credit} · {src}\n")
            x, y = i % 3 * 320, i // 3 * 230
            draw.text((x + 12, y + 200), f"{key}   {im.width}x{im.height}", fill="black")
            im.thumbnail((300, 180))
            board.paste(im, (x + (320 - im.width) // 2, y + (196 - im.height) // 2),
                        im if im.mode == "RGBA" else None)
        staged_credits = stage / "CREDITS.md"
        prior = credits.read_bytes() if credits.exists() else None
        staged_credits.write_text((prior.decode("utf-8") if prior else "") + "\n" + "".join(lines), encoding="utf-8")
        staged_sheet = Path(temp) / "contact.jpg"
        board.save(staged_sheet, quality=90)
        (assets / "originals").mkdir(parents=True, exist_ok=True)
        published = []
        try:
            for file in list((stage / "originals").iterdir()) + list(stage.glob("*.jpg")) + list(stage.glob("*.png")):
                if file == staged_sheet: continue
                destination = assets / file.relative_to(stage)
                file.rename(destination)
                published.append(destination)
            staged_credits.replace(credits)
            staged_sheet.replace(sheet)
        except BaseException:
            for file in published:
                file.unlink(missing_ok=True)
            if prior is None: credits.unlink(missing_ok=True)
            else: credits.write_bytes(prior)
            raise
    print("Inspect", sheet)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    collect(parser.parse_args().manifest)
