# Native pipeline

`python -m pip install python-pptx Pillow` for authoring; add `pywin32`
on Windows with desktop PowerPoint 365. Use the same interpreter throughout.

1. Scaffold a new project. `build.py` owns native shapes, embedded photos,
   notes, charts and tables. Use inches for geometry, points for type,
   explicit RGB for color. Run the build to create `deck.pptx`.
2. `motion.py` uses the project's copy of `render.py` to add transitions,
   optional effects and PNG exports. For transitions alone use
   `python scripts/render.py PROJECT/deck.pptx --fades 1,3 --out PROJECT/renders`
   from the skill directory. Choose one pass.
3. Work from a clean build. The pass opens a temporary copy, saves and
   closes it, then replaces the target on success. Keep the target closed.
   If PowerPoint is busy, resolve its dialog or file lock and retry. Leave
   other presentations open. Never terminate PowerPoint to release a lock.

PowerPoint 365 is the playback target. Older viewers can display a fallback
transition. PNG exports show the authoring layout, not the animation timeline.
