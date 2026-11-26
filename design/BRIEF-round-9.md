# Round 9 (TES-19): "You signed out" page
PO, 2026-11-26: Sign out lands on a short confirmation page, not straight on sign-in. Design only; sign-in is not built.

1. **signed-out-v3.html** (or a `?state=signed-out` state of `sign-in-v3.html`, your call; say which): "You are signed out of Tesseract." Plain words: the Tesseract session has ended; the organisation's own sign-in (identity provider) may still be signed in, so on a shared computer also sign out there or close the browser. One primary action "Sign in again" (to `sign-in-v3.html`). No account details, no email shown.
2. The shell's Sign out (all v3 pages and `index.html`) leads here. Add the page to `index.html`.
3. Same rules as rounds 7 and 8: v3 style and moving logo (calm, Pause, reduced motion shows the final state), no password, secret, key or token field, no vendor logos, fictional organisations; focus lands on the heading; keyboard path; check 1440 and 390 px, both themes, reduced motion.
One commit or more; push. Hand back in under 10 lines with what is UNVERIFIED.
