# Round 7 (TES-19): Sign-in page
PO, 2026-11-26: wants an **interactive sign-in page with animations**, shown to them. Design mock-up only, in the v3 style (v3.css, v3.js, moving logo, BRIEF-motion). Login itself is not planned or approved yet: say "Design only, sign-in not built yet" on the page.

**How people sign in (assume, list as open questions in the hand-back):** Tesseract is used by enterprise identity teams, so sign-in is **single sign-on through the customer's own identity provider** (OIDC or SAML). The page has **no password field and no secret, key or token field** (house rule for every mock-up). Multi-factor happens at the identity provider, not on our page.

1. **sign-in-v3.html**: 
   - Work email, then "Continue". Animate the step that finds the customer's identity provider by email domain ("Looking up your organisation", then "Sending you to <fictional IdP name> to sign in"), with a short motion that shows the hand-off (our logo to the provider and back). No vendor logos: names as text, fictional organisations only.
   - An optional "Sign in with a passkey" path (mark it "idea, not planned").
   - Return states, each designed and reachable from a small "Show state" control for the demo: signed in (welcome, goes on to overview-v3.html), access denied by the organisation, account not assigned to Tesseract, unknown email domain, provider unreachable, session expired. Plain words; say what to do next and who to ask.
   - The moving logo is the hero; motion is calm and short, with Pause, and the final state is the default under reduced motion.
   - Keyboard path end to end, visible focus, errors announced to screen readers, labels on every field.
2. index.html lists the page; the v3 shell's "Sign out" (if any) leads here.

Check 1440 and 390 px, both themes, keyboard, reduced motion. Two commits or more; push. Hand back in under 20 lines with questions for the PO and what is UNVERIFIED.
