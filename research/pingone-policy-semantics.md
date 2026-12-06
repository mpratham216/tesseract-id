# PingOne sign-on policy semantics (TES-80)

Goal: how PingOne decides a sign-in, so Tesseract can recompute it from a snapshot.
Sources: only docs.pingidentity.com and the PingOne API reference. `apidocs.pingidentity.com` now 301-redirects to `developer.pingidentity.com/pingone-api/` (same owner); those URLs are cited as primary.
Method: pages were read through a summarising fetcher, so quotes are close paraphrase, not verified verbatim. Re-check wording before encoding rules. Anything not stated by a page is marked **UNVERIFIED**.

Short names: APP = https://developer.pingidentity.com/pingone-api/platform/applications/application-sign-on-policy-assignments/index.md ; BASE = https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/index.md ; OIDC = https://developer.pingidentity.com/pingone-api/auth/openid-connect-oauth-2/

## 1. Which policy runs

| Fact | Source |
|---|---|
| No assignment: app uses the environment's single default sign-on policy; if the default changes, the app follows. | APP |
| One assignment: the app always uses it. | APP |
| 2+ assignments: `priority` is an integer, lower is evaluated first (1 = highest). Flow starts with priority 1. | APP |
| Failover: if a policy fails, the flow moves to the next priority; ends when one completes successfully or all have failed. | APP; https://docs.pingidentity.com/pingone/applications/p1_auth_policies_for_applications.html |
| `acr_values` on the authorize request (OIDC apps) overrides the assignment flow: only the policies named are evaluated, in the order listed; if the last fails, sign-on fails and no other assigned policy is tried. | APP |
| `acr_values` is either one DaVinci flow policy ID or one or more sign-on policy names (space separated); predefined names `Single_Factor`, `Multi_Factor`. That the policies must be assigned to the app comes from a search summary only: **UNVERIFIED** against page text. | OIDC |
| `max_age`: max seconds since the user last authenticated; exceeded means re-authenticate. | OIDC |
| `prompt=none`: user is never prompted to log in. `prompt=login`: if time since last login exceeds max-age, the current session is "stashed" and treated as absent; same user re-signing keeps the session ID, a different user deletes the old session. | OIDC |
| Admin console itself uses a system policy (Settings > Administrator Security) and cannot be reassigned. | https://docs.pingidentity.com/pingone/applications/p1_auth_policies_for_applications.html |
| A DaVinci license lets you choose PingOne policies or DaVinci flow policies, not both, per app. | same |

Gaps (**UNVERIFIED**): whether `prompt=login` or `max_age=0` forces a fresh policy run versus only re-auth; how unknown/unassigned `acr_values` names behave; SAML equivalents (`ForceAuthn`, `RequestedAuthnContext`) were not found; whether a "failed" policy includes a deliberate deny versus a user failing a challenge.

## 2. Inside a policy: actions and conditions

- A policy has at most 20 actions; a 21st returns `REQUEST_FAILED`. BASE
- Action `type`s: `LOGIN`, `MULTI_FACTOR_AUTHENTICATION`, `IDENTIFIER_FIRST`, `PROGRESSIVE_PROFILING`, `PROGRESSIVE_PROFILING_FORM`, `IDENTITY_PROVIDER`, `AGREEMENT`, `PINGID_AUTHENTICATION`. BASE
- Order: `priority` integer 1..maxInt, 1 is evaluated first. https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-login.md . Tie-break for equal priority: **UNVERIFIED**.
- Applicability: "At least one condition must be met to execute the action"; if conditions are omitted the action always executes (same page; prose says `conditions`, bodies use `condition`). So a condition is a trigger: true means the step is required; false means the step is skipped.
- Condition expression language (BASE): `and` (all true), `or` (at least one), `not`; data rules `equals`, `greater`; `secondsSince` with `${session.lastSignOn.withAuthenticator.pwd.at}` or `...mfa.at` (mfa sub-options: email, sms, voice, authenticator, user, applications.id); `ipRange` (CIDR list) tested against `${flow.request.http.remoteIp}`, wrapped in `not` for "outside range"; user attributes via `${user.*}` (string core/standard/custom only; complex types need a sub-attribute).
- Protect-licensed conditions (BASE): `${conditions.geovelocity}`, `${conditions.ipRisk}` (`minScore` exclusive, `maxScore` inclusive; UI defaults 80 and 100), `${conditions.anonymousNetwork}` (whitelist CIDRs excluded). Only one rule of each type per action.
- Units conflict: BASE describes `secondsSince` as "minutes" in one row and seconds elsewhere (its example uses 50400 and calls it one hour). Treat as seconds, **UNVERIFIED**. Another example, `greater: 600` on pwd.at: https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-identifier_first.md
- Combining (console view): the MFA step runs if one or more of last-sign-on-older-than, IP outside CIDR range, population member, user attribute, IP reputation high, geovelocity, anonymous network are met (OR). Multiple attribute conditions are OR. https://docs.pingidentity.com/pingone/authentication/p1_add_mfa_step.html . How the console serialises these into the API `condition` tree (top-level `or`?) is **UNVERIFIED**.
- "Skip" in the docs means: the condition is false so the step does not run; or, for optional progressive profiling, the user presses Skip; or, in MFA, "Bypass" for users with no usable device. There is no separate skip flag on an action.
- First MFA step cannot have population or user-attribute conditions; deleting the first step strips conditions from the new first. https://docs.pingidentity.com/pingone/authentication/p1_edit_auth_policy.html
- Single-factor (Login) policy settings: recovery, registration, last-sign-on age, external IdPs, block locked accounts; no MFA conditions section. same page.
- Risk as a condition: `ipRisk` above is IP reputation only. Full Protect risk policies are evaluated by an explicit Protect call, not as a sign-on action (section 4).

## 3. Per action type: what the user must supply

| Action | Requirement | Source |
|---|---|---|
| LOGIN | Credentials (username and password). Condition "last sign-on older than" forces re-login. Options: recovery by emailed OTP, registration (PingOne or external target), external IdPs, block locked accounts from presented IdPs. Remember-me and session persistence not documented on this page. | https://docs.pingidentity.com/pingone/authentication/p1_add_login_auth_step.md |
| MULTI_FACTOR_AUTHENTICATION | Enrolled device matching the linked MFA (device authentication) policy's allowed methods. `deviceAuthenticationPolicy.id` is required on the action. "None or incompatible methods": Block, or Bypass (only if user already authenticated by password step or signed `login_hint_token`). | https://docs.pingidentity.com/pingone/authentication/p1_add_mfa_step.md ; https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-mfa.md |
| MFA policy settings (device authentication policy) | `authentication.deviceSelection` (DEFAULT_TO_FIRST, PROMPT_TO_SELECT, ALWAYS_DISPLAY_DEVICES), `ignoreUserLock`, `blockDisabledUsers`, `blockUsersWithDisabledMfa` (false lets MFA-disabled users bypass), `newDeviceNotification`, per-method `enabled` and `pairingDisabled`, `rememberMe.web`. | https://developer.pingidentity.com/pingone-api/mfa/device-authentication-policy/ ; https://docs.pingidentity.com/pingone/strong_authentication_mfa/p1_creating_an_mfa_policy_for_strong_auth.html |
| PINGID_AUTHENTICATION | Same shape; needs PingID licence and service. | https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-pingid_authentication.md |
| IDENTIFIER_FIRST | Username. Discovery rules: each has "Username Contains" plus an IdP; a rule matches if the username contains the value; rules are evaluated in list order; a matched rule's IdP takes the user; no match authenticates against PingOne. Conditions: last sign-on older than, user attribute (OR). Case sensitivity and first-match-wins: **UNVERIFIED** (list order is stated; first match is inferred). `discoveryRules` was not on the API create page. | https://docs.pingidentity.com/pingone/authentication/p1_add_identifier_first_auth.md |
| IDENTITY_PROVIDER | Sign-in at the external IdP; API examples use `secondsSince` conditions. Further details **UNVERIFIED**. | BASE |
| PROGRESSIVE_PROFILING | Must follow an authenticated step (cannot be first). Attributes: string standard/custom (e.g. `name.family`); not core or JSON. `required:true` blocks sign-on until supplied; optional ones can be skipped. "Re-prompt every" (`promptIntervalSeconds`) suppresses the prompt if all attributes were updated by any progressive profiling action in that window. `preventMultiplePromptsPerFlow` / "show when no other progressive profiling shown". Example condition: `or` of `user.population.id` equals and `user.type` equals. | https://docs.pingidentity.com/pingone/authentication/p1_add_progressive_profiling.md ; https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-progressive_profiling.md |
| PROGRESSIVE_PROFILING_FORM | Form-based variant; skippable if all form attributes optional. | https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-progressive_profiling_form.md |
| AGREEMENT | User gives or declines consent to the agreement (`agreement.id`, `disableDeclineOption`). Whether consent is stored and when it is re-shown: not stated (**UNVERIFIED**). | https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/create-sign-on-policy-action-agreement.md ; https://docs.pingidentity.com/pingone/authentication/p1_add_agreement_prompt.md |
| ID verification | No ID verification action type exists in the base model and no sign-on step for PingOne Verify was found. Verify is documented through DaVinci/PingFederate/AIC integrations. Treat as outside the sign-on policy engine: **UNVERIFIED**. | BASE; https://docs.pingidentity.com/integrations/pingone/pingone_verify_integration_kit/pf_p1_verify_ik_adding_p1_verify_to_your_authentication_policy.html |

## 4. Non-deterministic or hidden inputs

- Session state: conditions read `${session.lastSignOn.withAuthenticator.pwd.at}` / `mfa.at`. A config snapshot does not contain these; Tesseract must take last-sign-on times as explicit scenario inputs. BASE
- Request context: `${flow.request.http.remoteIp}`, `acr_values`, `max_age`, `prompt`, `login_hint_token` are per-request inputs. OIDC; BASE
- Protect signals: geovelocity depends on the user's previous sign-on location; anonymous network and IP reputation come from Ping's service. The risk docs do not say scoring is deterministic and do not describe the model. Treat as external oracle inputs. https://docs.pingidentity.com/pingone/threat_protection_using_pingone_protect/p1_protect_risk_policies.html ; https://docs.pingidentity.com/pingone/authentication/p1_edit_auth_policy.html
- Protect risk policy itself: predictors give scores, the aggregate maps to Low/Medium/High by thresholds, overrides fix a level, mitigation rules are first-match top to bottom; targeted policies are processed in list order and stop at the first whose target criteria match. The New Device predictor only applies if the flow supplies device data. Deterministic given inputs, but inputs are hidden. (risk page above)
- Remember me: `rememberMe.web.enabled` plus `lifeTime` (1 hour to 90 days) in the device authentication policy lets users skip MFA on remembered devices, but only if a remember-me option was implemented via the PingOne API. Whether a given device is remembered is per-user runtime state, not snapshot state. https://developer.pingidentity.com/pingone-api/mfa/users/remembered-devices/create_mfa_policy_with_remember_me.html ; MFA policy doc above
- Device trust (mobile "device authorization"): a trusted device authenticates automatically only when access is requested from that same device; extra verification Disabled/Permissive/Restrictive (permissive grants access if no push is received). MFA policy doc above
- User state: MFA enabled/disabled flag, account lock, user status, enrolled devices and their methods all gate the MFA outcome (flags in section 3). Passcode failure limits and lock durations are per-method counters (runtime).
- Population and user attributes are directory data; readable from the tenant but stale between snapshot and sign-in.
- **UNVERIFIED**, not covered by any page read: sign-on policy and application session lifetimes; how `prompt=login` interacts with policies.

## 5. DaVinci flow policies vs sign-on policies

- Per app, PingOne sign-on policies or DaVinci flow policies, not both. https://docs.pingidentity.com/pingone/applications/p1_auth_policies_for_applications.html
- `acr_values` can carry a single DaVinci flow policy ID instead of sign-on policy names. OIDC
- A flow policy is created on the app's Flow Policy tab; "PingOne Flow Policy" launches via PingOne and cannot be changed after creation; it can only include flows with the PingOne Flow setting on. https://docs.pingidentity.com/davinci/applications/davinci_configuring_a_flow_policy.html
- Flow selection is by weight: each flow version has weight 1..100, and a policy with several flows picks one with that percent chance (non-deterministic by design); an optional IP allow list ignores weights and triggers the specified flow. same page
- Optional session bypass on PingOne flow policies: skip the flow if an existing session has password and/or MFA authentication method references within a time range. same page
- App-level `priority` ordering of flow policy assignments appears only in the Ping CLI reference (lower runs first), not confirmed in the API docs: **UNVERIFIED**.
- Consequence for Tesseract: when an app uses a flow policy, the sign-on action model does not apply. The decision is an arbitrary DaVinci graph (connectors, functions, Protect calls) with weighted selection. Switching procedure: https://docs.pingidentity.com/davinci/integrating_flows_into_applications/davinci_switch_between_flow_integrations.html . The MFA policy doc says "block users with MFA disabled" is ignored by custom sign-on policy flows, which always block bypass attempts, showing DaVinci flows treat some MFA policy flags differently.

## 6. Open questions to close before modelling

1. Exact serialisation of console conditions into the API `condition` tree (is the top level `or`?).
2. Units of `secondsSince` (seconds vs minutes) and whether `greater` is strict.
3. Tie-breaking when two actions share a priority.
4. What counts as a policy "failure" for failover versus a hard deny.
5. SAML equivalents of `acr_values`, `prompt`, `max_age`.
6. Agreement re-consent rules; ID verification placement.
7. Whether `acr_values` naming an unassigned policy is ignored or rejected.
