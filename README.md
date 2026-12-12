# Slideshow Master

A skill for making editable PowerPoint presentations. Start with the change
the audience needs to make, choose the evidence, then design the sequence.
An invitation to a market and a board decision about its funding should
look and sound different even when they share a brief.

Read the [direction guide](skills/slideshow/references/direction.md) for
worked treatments, the [workflow](skills/slideshow/workflows/generate-pptx.md)
for the build, and the [photo example](skills/slideshow/scripts/example.py)
for a complete three-page performance with automatic effects and manual navigation.

Try the [archival photo essay](skills/slideshow/scripts/archive.py) from the
repository root. It downloads three Wikimedia Commons originals, makes a
contact sheet and credits, then builds an editable Vietnamese deck. The last
command adds PowerPoint Morph and exports the slides on Windows.

```bash
python skills/slideshow/scripts/archive.py hanoi
python skills/slideshow/scripts/verify-images.py hanoi
python hanoi/motion.py
```

For your own images, follow the [sourcing and crop guide](skills/slideshow/references/media/images.md).

## Install (one skill, every harness)

- **opencode:** copy `skills/slideshow/` → `.config/opencode/skills/slideshow/`
- **Antigravity IDE:** copy `skills/slideshow/` → `.gemini/config/skills/slideshow/`
  (the only IDE-scanned global path)
- **Claude Code / Codex:** copy `skills/slideshow/` → the harness's
  global skills dir

See [getting started](docs/getting-started.md) for dependencies, commands
and playback checks. Native content builds cross-platform. Animation and
rendering use Windows desktop PowerPoint. [FAQ](docs/faq.md)

## Contributing

Run `python scripts/check-repo.py` and `python -m unittest discover -s tests`.
For motion changes also rebuild the example, inspect the PNGs and play it in PowerPoint.
