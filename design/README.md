# Tesseract console: design (TES-19)

Static mock-ups with synthetic data, all in one look (round 14b, decided by the PO on 7 Dec 2026). Open any `.html` file in a browser; `index.html` lists them. Add `?theme=light` or `?theme=dark` to force a theme. Renders are in `png/`. Older rounds are in git history only.

| File | What |
|---|---|
| `overview-v3.html`, `change-list-v3.html`, `connections-v3.html`, `connect-tool-v3.html`, `wormhole-v3.html`, `engine-v3.html` | Console pages; shell and tokens in `v3.css` / `v3.js` (`?nav=collapsed` or `expanded`) |
| `verdict-fail-v3.html` (`?tune=open`), `verdict-risk-v3.html`, `verdict-pass-v3.html`, `impact-graph-v3.html` | The three verdicts and the impact graph |
| `sign-in-r14.html` | Sign-in with the intro (`?intro=1` replays it, `?at=ms` holds a frame, `?state=` shows a return state, incl. `signed-out`) |
| `verify-echo-r15.html` | Read a snapshot (VS-A1 echo), every state via `?state=` |
| `logo-r14.html` | The round tower mark, Inside out once |
| `logo/tesseract-mark-{light,dark,mono}.svg`, `logo/tesseract-favicon.svg`, `TOKENS-r16.md` | Hand-off to the console |

## Generators
Run from the repo root, in this order: `python design/_src/r14.py` (mark, logo page, sign-in, exports; sign-in panel source in `_src/sign-in-parts.html`), `python design/_src/r15.py` (read a snapshot), `python design/_src/r16.py` (palette, header mark and favicon on the console pages, `TOKENS-r16.md`). Each script asserts contrast: text at least 4.5:1, controls and the mark at least 3:1, both themes.

## Brand
The story is in `BRAND-story.md`; the decision in `BRIEF-round-14b.md`. Quiet neutral greys, one warm accent (the mark's sky cell and its light only), plain near-white / near-black surfaces; only the sign-in left pane carries a soft tint. Motion: Inside out, 1.5 s once; nothing moves under reduced motion, in print or when paused.
