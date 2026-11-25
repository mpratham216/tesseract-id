---
name: impeccable
disable-model-invocation: true
description: Design guidance for working application screens (dashboards, tables, forms). Text only.
license: Apache-2.0
---

This file is written for Tesseract; it replaces the upstream `SKILL.md`. The files in `reference/` are unmodified copies from [pbakaus/impeccable](https://github.com/pbakaus/impeccable). Read only the one you need:

| When | Read |
|---|---|
| Before drawing or building a console screen | `reference/operate.md`, then `reference/craft-floor.md` |
| Reviewing a screen | `reference/critique-rubric.md` (personas Alex and Sam fit this product) |
| Errors, empty states, long data, keyboard use | `reference/harden.md` |
| Labels, messages, microcopy | `reference/clarify.md` |

- Ignore every `impeccable <command>`, `/impeccable ...`, hook, detector and font-download instruction. Those tools are not installed, and must not be.
- `CLAUDE.md`, the approved design direction and Product Owner decisions win. The PO asked for graphs, so "no sparklines standing in for content" means no decorative graphs, not no graphs.
