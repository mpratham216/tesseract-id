# Round 14 (TES-19): through the tower, into sign-in
PO, 2026-11-28, on round 13's Indian-root marks: "I loved it." Now he wants two things, built from those marks and `BRAND-story.md`.

## 1. Sign-in: fall through the tower (`sign-in-r14.html`)
The PO's words: the user goes through the Qutub Minar, inside it, "like it is falling inside it". Then "Tesseract ID" comes out of it into the left-side pane, and the sign-in page shows properly.
- **The sequence:** the view travels down (or up; show both and pick one) through the storeys of the tower, the nested tesseract frames. It arrives at the bright cell. The cell opens into the left pane, where the "Tesseract ID" wordmark settles. Then the sign-in form appears, the same content and states as `sign-in-v3.html`, restyled in the round 13 palette.
- **Make it beautiful.** This is the first thing a customer sees, so give it depth, light and the sandstone warmth. It should feel like arriving, not like loading.
- **Short and never in the way:**
  - The whole intro lasts 2.5 s or less.
  - It plays once per browser session.
  - A click, a key press or the Skip button jumps straight to the final page.
  - The form must be usable the moment it shows, and never waits for the animation.
- **Reduced motion:** a falling or zooming view can make people with vestibular conditions ill. Under `prefers-reduced-motion`, show the final page with no intro at all. With no script, the final page shows too.

## 2. The everyday logo, animated (`logo-r14.html`)
Make **3 or 4 animated options** of the header logo, based on **Storeys in time** (the PO's and the designer's front-runner). One of them is round 5's Inside out motion applied to it unchanged, because the PO loves that motion. The others are your own, from the story: layers in time, the future already known, light arriving from the top.
- Each plays once in 1.5 s or less and then rests; hovering or Replay plays it again. No endless loop, no pulse.
- Show each at header size and at 64 px, with the still (reduced motion), on light and dark. Favicon: the still at 16 and 32 px. Simplify it if the storeys turn to mud. Mark your pick.

## Rules (unchanged from round 13)
- The monument's geometry and rhythm only. No script, calligraphy or religious motif, and nothing from the film.
- No vendor look-alikes. Synthetic data, nothing remote, nothing fetched.
- Pause works as in `BRIEF-motion.md`. Text contrast is at least 4.5:1, and the mark is at least 3:1.
- Check at 1440 and 390 px. Edit only `design/`, and link both pages from `index.html`.

## Hand-back
Push, with a trailer naming your model. Hand back in under 8 lines: the sign-in sequence in one line, the logo animations in one line each, your pick, and what is UNVERIFIED.
