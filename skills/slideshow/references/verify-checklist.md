# Review the deck in three passes

## 1. Editorial cut

Read only the headlines in order. Can someone retell the case, including
the decision or ending? Remove redundant context. For each number compare
units, denominator, period and source against the notes. Distinguish
observations from projections. Check the actual ask against the evidence.
Read notes aloud; replace repeated headlines with interpretation or a bridge.

## 2. Structure

From the skill root, substitute the project directory:

```powershell
python scripts/verify-images.py PROJECT
python scripts/verify-pptx.py PROJECT/deck.pptx --content-only
python PROJECT/motion.py
python scripts/verify-pptx.py PROJECT/deck.pptx
```

For a cinematic beat append `--cinematic N` to the final command with its
one-based page number. Use `--min-rasters N` only for an explicit image
requirement. Resolve errors in source and rebuild. Content checks alone
do not certify motion. Shape bounds cannot detect every wrap or collision.

## 3. Watch and revise

Inspect every current render at thumbnail and full size. At thumbnail
size point to the first fixation and the next piece of evidence. If they
compete, change scale, alignment or crop. At full size look for clipped
descenders, missing accents, labels crossing data, stretched faces, weak
contrast on the brightest photo region and accidental edge tangencies.
Check the weakest spread against the chosen direction; revise and render again.

Play the saved file from the beginning. Let each page settle. Press Next
once per page; reject click builds, auto-advance, jumps and duplicate
objects. Check the path endpoint and the static export separately.
Confirm the notes and native objects are editable. Report what was actually
reviewed and any unavailable checks with the deliverable.
