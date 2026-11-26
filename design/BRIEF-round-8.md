# Round 8 (TES-19): Sign-in, PO answers (2026-11-26)
The PO answered the six round 7 questions. Apply them to `sign-in-v3.html` and the v3 shell; design only, sign-in is still not built.

1. **Unknown domain:** show the same neutral message for every domain, so the page never reveals which organisations use Tesseract (e.g. "If your organisation uses Tesseract, we will send you to its sign-in. If nothing happens, ask your identity team."). Remove the distinct "unknown email domain" wording; keep the state reachable in the demo control as the neutral message.
2. **Protocols:** OIDC and SAML both, chosen per organisation. No visible change needed; if any copy names a protocol, keep it neutral.
3. **Sign out:** add a Sign out item to the v3 shell's account menu (all v3 pages that share the shell) that leads to `sign-in-v3.html`.
4. **Contact:** every error state says to ask "your identity team" (not a named Tesseract administrator).
5. **Session:** Tesseract sets a maximum session and an idle limit and also respects the provider's. The "session expired" state may say so in plain words; no numbers.
6. **Passkeys:** if they go ahead, the customer's identity provider holds them, not Tesseract. Reword the "Idea, not planned" passkey path accordingly ("Use a passkey at your organisation's sign-in").
Same rules as round 7: no password, secret, key or token field; no vendor logos; fictional organisations; check 1440 and 390 px, both themes, keyboard, reduced motion. One or two commits; push. Hand back in under 12 lines with what is UNVERIFIED.

**PO, 2026-11-26 (after round 8):** accepted that a matched domain redirecting to its organisation's sign-in still hints which organisations use Tesseract (residual risk; revisit when login is planned). Still open: whether Sign out lands on a "You signed out" page.
