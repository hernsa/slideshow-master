"""Recoverable publication of a deck, numbered previews, and playback evidence."""
import hashlib
import json
import os
import re
import shutil
import uuid
from pathlib import Path


def atomic_json(path, value):
    temporary = path.with_name(path.name + ".new")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def numbered(folder):
    return sorted(p for p in folder.glob("s*.png") if re.fullmatch(r"s[1-9][0-9]*\.png", p.name))


def atomic_copy(source, destination):
    temporary = destination.with_name(destination.name + ".new")
    with source.open("rb") as src, temporary.open("wb") as dst:
        shutil.copyfileobj(src, dst)
        dst.flush()
        os.fsync(dst.fileno())
    os.replace(temporary, destination)


def recover(source, out):
    journal = source.parent / (".render-" + source.stem)
    record = journal / "transaction.json"
    if not record.exists():
        return
    plan = json.loads(record.read_text(encoding="utf-8"))
    if plan["source"] != str(source) or plan["out"] != str(out):
        raise RuntimeError("Recovery paths differ from the interrupted render")
    current = out / "current.json"
    committed = current.exists() and json.loads(current.read_text(encoding="utf-8")).get("generation") == plan["generation"]
    if not committed:
        atomic_copy(journal / "old.pptx", source)
        for image in numbered(out):
            if image.name not in plan["previews"]:
                image.unlink()
        for name in plan["previews"]:
            atomic_copy(journal / name, out / name)
    record.unlink()
    # Keep the recovery copies until the next transaction supersedes them.


def publish(source, out, staged, images, playback=None):
    journal = source.parent / (".render-" + source.stem)
    journal.mkdir(exist_ok=True)
    recover(source, out)
    generation = uuid.uuid4().hex
    bundle = out / "versions" / generation
    bundle.mkdir(parents=True)
    atomic_copy(staged, bundle / "deck.pptx")
    for image in images:
        atomic_copy(image, bundle / image.name)
    if playback:
        atomic_copy(playback, bundle / "playback.json")
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in bundle.iterdir()}
    manifest = {"generation": generation, "directory": "versions/" + generation, "files": files}
    atomic_json(bundle / "manifest.json", manifest)
    old = numbered(out)
    atomic_copy(source, journal / "old.pptx")
    for image in old:
        atomic_copy(image, journal / image.name)
    atomic_json(journal / "transaction.json", {
        "generation": generation, "source": str(source), "out": str(out), "previews": [p.name for p in old],
    })
    try:
        for image in images:
            atomic_copy(image, out / image.name)
        for image in old:
            if image.name not in {p.name for p in images}:
                image.unlink()
        atomic_copy(staged, source)
        # Readers resolve this pointer once to get one complete, immutable generation.
        atomic_json(out / "current.json", manifest)
    except BaseException:
        recover(source, out)
        raise
    (journal / "transaction.json").unlink()
    return manifest
