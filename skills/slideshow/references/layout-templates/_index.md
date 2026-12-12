# Layout templates — index

> Adapt these recipes to the subject and the evidence. Default stage: 13.333 × 7.5 inches. See [tokens](../tokens.md).

## All 8 types

| Type | Use when | File |
|---|---|---|
| framing | open, divide, or close the talk (hero, numbered divider, CTA + QR) | [framing.md](./framing.md) |
| photo-hero | true full-bleed photo beat, scrim 60%+, 25 words max | [photo-hero.md](./photo-hero.md) |
| photo-collage | photographic narrative — darkened plate + circular tiles + rotating disc | [photo-collage.md](./photo-collage.md) |
| pastel-collage | warm community — blobs behind rotated plates, copy on white card | [pastel-collage.md](./pastel-collage.md) |
| display-type | giant one-line statement at 72–96pt | [display-type.md](./display-type.md) |
| annotation-stage | showcase mode — pure `#000`, baked glow raster, leader callouts | [annotation-stage.md](./annotation-stage.md) |
| showcase | dark near-black product moment, photo is decoration | [showcase.md](./showcase.md) |
| motion | anchor-continuation contract across slides (names, slots, parked shapes) | [motion.md](./motion.md) |

Diagrams moved: architecture, flow, timeline live in `references/data-graphics/diagrams.md` §§1-3 — single ownership, picker points there.

Record the adapted text, layer order, assets, anchors and acceptance criteria in `visual-plan.md`.

## Helper API contract

Every recipe calls helpers with these exact signatures. The scaffold's `build.py` provides them — same names, same parameter order, every deck:

- `new_slide()` → blank 13.333×7.5in slide
- `solid_bg(slide, hex)` · `plate(slide, src, brightness)` · `scrim_left(slide, alpha)` / `scrim_right(slide, alpha)`
- `circle_pic(slide, name, src, cx, cy, d)` · `diamond_pic(slide, name, src, cx, cy, d, rot)` · `rect_pic(slide, name_or_None, src, x, y, w, h, rot=0)`
- `kicker(slide, text, x, y, color, name=None)` · `title(slide, text, x, y, w, size, color=INK, accent=None, accent_color=None, align="left", name=None, mono=False)` · `body(...)` same shape, default 16pt · `gloss(...)` same shape, default 11pt
- `pill(slide, text, x, y, w, fill, color, outline=None)` · `round_rect(slide, name, x, y, w, h, fill, line=None)`
- `deco_blob(slide, name, cx, cy, w, h, color)` · `deco_ring(slide, name, cx, cy, d, color)` · `glow(slide, cx, cy, d, color)`
- `leader(slide, name, x1, y1, x2, y2, label)` · `set_notes(slide, text)` · `set_alt(shape, text)`
- `connect(slide, name, x1, y1, x2, y2, color=ACCENT, width_pt=2.25, arrow=True)` · `dot(slide, name, cx, cy, d=0.16, color=ACCENT)` · `table(slide, name, x, y, w, h, rows, header_fill=ACCENT)` · `chart(slide, name, x, y, w, h, categories, series, kind="column")`

`rect_pic` crops and rotates natively; `diamond_pic` bakes rotation. Coordinates in inches. Use stable, unique shape names for Morph.

## Picker rule

1. Ask: is this section about **seeing something** or **reading something**?
   - Seeing, photographic, mood/history/archive → `photo-collage.md` (dark) or `pastel-collage.md` (warm).
   - Seeing, one subject on a stage → `annotation-stage.md` (showcase mode only).
   - Reading → the diagram/parallel routes below.
2. Sequential (steps, history, process) → `references/data-graphics/diagrams.md` flow or timeline.
3. Parallel (options, metrics, features) → `references/layouts.md` duo-boxes or stat rows.
4. Proof (voice, code) → quote or mono block per `references/layouts.md`; architecture → diagrams §1.
5. Framing (open, divide, close) → `framing.md`, `photo-hero.md`, `display-type.md`, or `showcase.md`.
6. Continuity across slides without entrances → `motion.md` (anchors, one moving element).
7. Count the items before picking the arrangement: 2 → contrast/duo,
   3 → trio or flow, 4+ → list, pills, or table — never force five
   items into a three-card grid. The count picks the form, not habit.
