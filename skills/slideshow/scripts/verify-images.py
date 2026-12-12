#!/usr/bin/env python3
"""Verify every raster a PPTX deck build references exists, is credited,
and fits the size budgets.

Usage: python verify-images.py <deck-dir> [--assets-dir assets]
Scans build.py for literal image names and checks the collected library,
checks each file exists, checks assets/CREDITS.md names it, fails on
budget breaches (photos <=400KB, backgrounds <=200KB, width <=1920px).
Exits 0 when all gates pass, 1 with a failure list otherwise.
"""
import hashlib
import tokenize
from io import StringIO
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re
import sys
from pathlib import Path

REF_RE = re.compile(r'ASSETS\s*/\s*["\']([^"\']+)["\']')
LIT_RE = re.compile(r'["\']([A-Za-z0-9_][A-Za-z0-9_\-]*\.(?:jpe?g|png|webp))["\']', re.IGNORECASE)
PHOTO_BUDGET = 400 * 1024
BG_BUDGET = 200 * 1024
MAX_WIDTH = 1920


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: verify-images.py <deck-dir> [--assets-dir assets]")
        return 1
    root = Path(sys.argv[1])
    assets = Path(sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--assets-dir" else "assets")
    if not assets.is_absolute():
        assets = root / assets
    build = root / "build.py"
    if not build.exists():
        print(f"FAIL: no build.py in {root}")
        return 1
    text = build.read_text(encoding="utf-8-sig")
    text = tokenize.untokenize(t for t in tokenize.generate_tokens(StringIO(text).readline) if t.type != tokenize.COMMENT)
    refs = set(REF_RE.findall(text)) | set(LIT_RE.findall(text))
    refs.update(p.name for p in assets.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    failures: list[str] = []
    credits = (assets / "CREDITS.md").read_text(encoding="utf-8", errors="replace") \
        if (assets / "CREDITS.md").exists() else ""
    # A postcard() or similar helper may construct names at runtime. Collect
    # records the derivative extension separately from the original format.
    refs.update(re.findall(r"^- `([a-z][a-z0-9_-]*\.(?:jpg|png))` — ", credits, re.M))
    for original in (assets / "originals").glob("*"):
        if original.is_file() and original.suffix.lower() in {".jpg", ".png", ".webp"}:
            if not any(original.stem + ext in refs for ext in (".jpg", ".png")):
                failures.append(f"no credited derivative for: {original.name}")
    if refs and not (assets / "CREDITS.md").exists():
        failures.append("assets/CREDITS.md missing")
    credited = {}
    for line in credits.splitlines():
        match = re.match(r"^-?\s*`?([^\s`]+\.(?:jpe?g|png|webp))`?\s+—\s+(.+)$", line, re.I)
        if match and match[2].strip():
            credited[match[1]] = match[2].strip()
    hashes = set()
    for ref in sorted(refs):
        p = assets / ref
        if not p.exists():
            failures.append(f"missing file: assets/{ref}")
            continue
        if ref not in credited:
            failures.append(f"no CREDITS.md line for: {ref}")
        size = p.stat().st_size
        budget = BG_BUDGET if ref.startswith("plate_") or "bg" in ref else PHOTO_BUDGET
        if size > budget:
            failures.append(f"over budget: {ref} {size // 1024}KB > {budget // 1024}KB")
        try:
            from PIL import Image
            with Image.open(p) as im:
                if max(im.size) > MAX_WIDTH:
                    failures.append(f"dimensions exceed limit: {ref} {im.width}x{im.height}px > {MAX_WIDTH}px")
                im.load()
            if ref in credited:
                hashes.add(hashlib.sha256(p.read_bytes()).digest())
        except (OSError, ValueError, SyntaxError) as exc:
            failures.append(f"invalid image {ref}: {exc}")
    deck = root / "deck.pptx"
    if deck.exists():
        with ZipFile(deck) as archive:
            for name in archive.namelist():
                if not name.endswith(".rels"):
                    continue
                for rel in ET.fromstring(archive.read(name)):
                    if not rel.get("Type", "").endswith("/image"):
                        continue
                    target = rel.get("Target", "")
                    if rel.get("TargetMode") == "External":
                        failures.append("linked image in " + name)
                        continue
                    import posixpath
                    base = posixpath.dirname(posixpath.dirname(name))
                    part = posixpath.normpath(posixpath.join(base, target)).lstrip("/")
                    blob = archive.read(part)
                    digest = hashlib.sha256(blob).digest()
                    if digest not in hashes:
                        failures.append("embedded image has no exact credited asset: " + part)
    if failures:
        print(f"{len(failures)} image gate failure(s) in {root}:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"OK: {len(refs)} image(s) verified in {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
