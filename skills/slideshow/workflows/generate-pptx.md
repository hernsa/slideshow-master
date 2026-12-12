# From brief to PowerPoint

1. **Define the change.** Identify audience, setting, duration, deliverable
   and the question they bring. Inspect supplied material before asking.
   If a missing fact would reverse the conclusion, ask or frame the decision
   conditionally. Otherwise state assumptions briefly and proceed. Pause
   for approval when requested. Never invent a statistic, quotation, photo
   provenance or customer anecdote to fill a layout.
2. **Find the spine.** For a new project run `python scripts/scaffold.py PROJECT`
   from the skill root. Extract usable claims into `research-notes.md`:
   source/location, exact observation, inference and limitation. Write
   one sentence per slide. Read them aloud without visuals. Replace topic
   headings with what changes. Cut duplicate beats; add the missing bridge
   where a listener would have to take your word for it. End with an action
   or an earned image, not a generic closing page.
3. **Art direct.** Follow `references/direction.md`. Choose between two
   materially different treatments. Sketch the opening, densest proof and
   ending together. Record in `visual-plan.md` what the eye sees first,
   how it moves, and what changes across each cut. **Source before drawing.**
   Follow `references/media/images.md`: search by subject and period, review
   the source pages, collect candidates with `python scripts/collect.py PROJECT/sources.json`
   and inspect the contact sheet. Pick the crop and its next use. A missing
   photo changes the composition, not the truth of the story.
4. **Prototype the difficult pair.** Implement in `build.py`. Render the pair before
   multiplying its design across a long deck. Can the audience read the
   claim and locate the evidence at presentation distance? Revise the
   composition before tuning flourishes.
5. **Complete the sequence.** Use native charts/tables for editable data.
   Notes give the speaker a sentence they cannot read off the page, the
   source or qualification, and a handoff. Configure `FADE_SLIDES` and
   `animate(pres)` in `motion.py` using `references/animations.md`.
   Keep the settled page meaningful as a static export.
6. **Prove it.** Follow `references/verify-checklist.md`. Deliver the
   PPTX first, then requested derivatives, sources and any unverified
   behavior. Save revisions in the source scripts so a rebuild reproduces them.

## Quick build

Use the same sequence in miniature: one-line premise, headline strip,
one visual system, no optional effects. Keep evidence and render checks.
