# Native direction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** Improve judgment and execution on contrasting presentation briefs.

**Architecture:** Route through a short editorial workflow. Use a shared native render pass and inspect saved OOXML.

**Tech Stack:** Python 3.12, python-pptx, Pillow, Windows PowerPoint COM.

**Spec:** ../specs/2026-12-13-direction.md

## Global Constraints
Editable 16:9, manual advance, no process termination.

## Review Focus
Sparse evidence, inappropriate photos, click triggers, off-stage objects, reruns.

- [x] Compare market and board briefs before/after SKILL.md and workflow changes. No invented claims or forced images.
- [x] Run `python -m unittest discover -s tests` against scaffold and verifier before and after changes. Preserve edits, reject clicks, count actual effects.
- [x] Build the example, render in PowerPoint, check notes, timing and image composition.
- [x] Run `python scripts/check-repo.py` and verify both example decks and their assets.

Release: publish the reviewed commit to main and compare both installations against the shipped files by SHA-256.
