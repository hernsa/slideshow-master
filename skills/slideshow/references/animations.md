# Choreograph attention

Decide what persists, what changes, and where the viewer should look next.
For a comparison keep the axes still. For a detail, carry the subject into
a tighter crop. Cut to a different surface when switching from observation
to explanation. A static proof page is often the strongest pause.

## Three beats you can run

`scripts/example.py` creates both source files. See the repository's
getting-started guide or run `python scripts/example.py --help`.
In `build.py`, keep the photograph named `!!shelf` on both pages. The
double bang tells PowerPoint to match like objects; names must be unique
within a slide. Change its frame on page two. Do not fade that object in
again. Page three trades the photograph for editable dots.

Use this inside the generated `motion.py`, with the example's shape names:

```python
FADE_SLIDES = {1, 3}
CINEMATIC_SLIDES = {3}

def animate(pres):
    first = pres.Slides(1)
    stagger_entrances(first, [(n, first.Shapes(n)) for n in ("series", "verb", "target")])
    last = pres.Slides(3)
    add_wipe_entrance(last, last.Shapes("rule"), WIPE_RIGHT, 100)
    add_zoom_entrance(last, last.Shapes("answer"), 220)
    parked_flight(last, "traveller", 13.76, 6.56, duration_ms=550, delay_ms=340)
```

Read these as **start times** from one automatic group. Three 300 ms
fades start at 100, 220 and 340 ms and finish by 640 ms. After Previous
would add the durations and turn this into a queue. The last path above
ends at 890 ms. Its delta is −7.20 inches / slide width, about −0.54.
The starting left edge must match the actual shape. The path is a visual
accent; leave the answer readable in the static layout too.

## Adapt the motion to the story

- **Rotating selector:** keep the center and radius fixed. For four named
  photos use angles 0°, 90°, 180°, 270°; subtract 90° on the next page.
  Recompute centers as `(cx + r*cos(a), cy + r*sin(a))` in radians.
  The pictures stay upright. PowerPoint interpolates centers along chords;
  for a rigid wheel rotate a single matched group instead and check the arc.
- **Progressive fill:** duplicate a named outline and a left-aligned fill.
  Change only the fill width and the adjacent native value. Preserve the
  denominator. If the next page measures something else, fade across the cut.
- **Off-stage arrival:** prefer two matched positions across pages when the
  final placement must print. Use a path only for a transient cue.

Default to no entrances. When timing helps, use up to three automatic
effects per page. The verifier accepts wipe, zoom and path on one named
page (`--cinematic 3` above). Check timing and direction in Slide Show;
a still render cannot prove either. Next must advance a whole page.
