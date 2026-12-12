# Photograph as evidence or atmosphere

## Find the material that determines the layout

Start with what the audience should notice: an expression, a change of
scale, a place on a map, the exact item on a product. Inventory supplied
files, including embedded media and notes in reference decks. A reference
can suggest a source without granting reuse rights. Look for originals.

1. Write a short shot list: **subject + viewpoint + detail that must
   survive cropping**. Include secondary art where it helps: a real street
   sign, specimen label, paper edge, transparent product silhouette or
   illustrated pin. Don't approximate every object with PowerPoint shapes.
2. Search a primary collection first: the museum, municipal archive, team
   media kit, current product page or Wikimedia Commons file page. Try the
   local and historical names. For example, search `Hà Nội trường Bưởi`
   and `Hanoi Collège du Protectorat carte postale`. For a code walkthrough,
   capture the exact interface state instead of using stock laptops.
3. Check the file page, caption, date, creator, reuse terms and original
   resolution. Keep the page URL for credit and direct image URL for download.
   An upload date isn't a date of capture. Never turn generated art into
   documentary proof. When a key source is unavailable, use a different
   verified view or present the gap explicitly.
4. Compare candidates together. Reject wrong periods, watermarks, accidental
   repeats, distracting edges and detail that disappears at slide scale.
   Choose a lead and a counterpoint, not just the two prettiest shots.
   A paper texture may set the scene; a real document proves the point.

## Collect a shortlist

Save JSON in `PROJECT/sources.json`. Use direct HTTPS image URLs or file
paths relative to the manifest. A local example with a supplied scan:

```json
{
  "entrance": {
    "src": "incoming/gate.jpg",
    "credit": "Organizing team, supplied event photograph",
    "role": "Visitors recognize the striped awning above the east gate"
  }
}
```

Use 1–60 keys, lowercase letters first, then letters, digits, `_` or `-`
(40 characters total). Include creator, license and file-page link for
web sources. Run from the skill root:

```bash
python scripts/collect.py PROJECT/sources.json
python scripts/verify-images.py PROJECT
```

Inspect `PROJECT/sources-contact.jpg` and the chosen files at full size.
The collector preserves JPEG, PNG and WebP originals under `assets/originals/`,
writes an oriented JPG or transparent PNG under `assets/` and appends
`assets/CREDITS.md`. Use the derivative filename in `build.py`. Copy
relevant attribution to the slide notes or visible credit as required.
For another batch, use a fresh manifest name and unused keys. The verifier
checks the collected library and literal file references, not rights or
whether the photo actually proves a claim.

## Stage the asset twice

Show the whole source first when context matters. Then enlarge a meaningful
detail. Or let a small teaser in the margin become the next page's hero.
In `scripts/archive.py` the school appears at 3.42 inches wide on paper,
then expands to 6.54 inches against green. Same file, same `!!school`
name, same tape edge. The change of scale is the transition.

Check the crop at export resolution.
Use `rect_pic` for a centered editable crop, then pan to preserve the
subject. Use a plate only when the photograph earns the entire stage.
Rotate the frame, not the pixels inside a stretched box. Never stretch
faces. Repeat an image deliberately for continuity. No raster quota.
