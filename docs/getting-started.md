# Build a deck

From `skills/slideshow/` install `python -m pip install python-pptx Pillow`.
On Windows with PowerPoint 365 also run `python -m pip install pywin32`.

## Run the example

Use a photograph of produce with one conspicuous red detail near the center.
Replace the example path and credit with your own. Use a fresh destination.

```powershell
python scripts/example.py market shelf.jpg --credit "Photo by the presenter"
python scripts/verify-images.py market
python scripts/verify-pptx.py market/deck.pptx --content-only
python market/motion.py
python scripts/verify-pptx.py market/deck.pptx --cinematic 3
```

Inspect `market/renders/`. Play the file: the title builds automatically,
the photograph changes scale on Next, then a diagram isolates the principle.
If the crop misses the subject, adjust the placement in `market/build.py`.
Rebuild with `python market/build.py` before repeating the motion pass.

## Start your own

Run `python scripts/scaffold.py talk`. Follow [the workflow](../skills/slideshow/workflows/generate-pptx.md).
Edit `talk/build.py` and `talk/motion.py`. Run `python talk/build.py` then
the checks above with `talk` in place of `market`. Omit `--cinematic 3`
unless slide 3 uses the special effects. Keep source files with the assets.
