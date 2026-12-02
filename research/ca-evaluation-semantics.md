# Entra Conditional Access evaluation semantics (TES-71)

Date: 2026-12-02. Sources: Microsoft Learn only (URL per claim). Anything not confirmed is marked **UNVERIFIED**.
Base paths: `CA` = https://learn.microsoft.com/en-us/entra/identity/conditional-access ; `G` = https://learn.microsoft.com/en-us/graph/api

## 1. How policies combine
- All applicable policies must be satisfied (MFA policy AND compliant-device policy means both). Within one policy, all configured assignments/conditions are ANDed. [CA/concept-conditional-access-policies]
- Two phases. Phase 1 collects session details (network, device) for enabled AND report-only policies. Phase 2 enforces, for enabled policies only. [CA/concept-conditional-access-policies]
- Any applicable policy with **Block** stops enforcement and blocks the user. Otherwise unmet grants are prompted in a fixed order: MFA, compliant device, hybrid joined, approved app, app protection, password change, terms of use, custom controls. Session controls apply after grants are satisfied. [CA/concept-conditional-access-policies]
- Grant validation order is by design (MFA, then device state, then ToU); logs can show an "interrupt" plus a failure for a later control until MFA completes. [CA/concept-conditional-access-grant#multiple-grant-controls]
- Minimum policy: name, users and/or groups, target resources, and a grant or block control. [CA/concept-conditional-access-policies]

## 2. Assignments: users
- Include: All users (includes B2B guests), guest/external user types (B2B collaboration guest, B2B collaboration member, B2B direct connect, local guest, service provider, other external; per-tenant or all tenants), built-in directory roles, users and groups. Nested membership is applied. [CA/concept-conditional-access-users-groups]
- **Exclude overrides include.** [CA/concept-conditional-access-users-groups#exclude-users]
- Role limits: only built-in directory roles; administrative-unit-scoped and custom roles are NOT supported. Users in more than 2048 groups (direct+nested) may be blocked. [same page]
- Role/group targeting is evaluated only when a token is issued; newly added members are not covered until a new token. [CA/concept-conditional-access-policies#users-and-groups]
- Workload identities: single-tenant service principals only; multitenant SaaS apps and managed identities are not covered. Agent identities (preview) support Block only. [CA/concept-conditional-access-users-groups; CA/concept-conditional-access-grant]

## 3. Target resources
- Include/exclude cloud apps, user actions (register security info, register/join devices), authentication contexts (c1-c99). Auth context and workload identities cannot share a policy. [CA/concept-conditional-access-cloud-apps]
- Policy applies to resources, not public clients; a confidential client requesting an ID token also triggers policies on itself. [same page]
- Microsoft Graph is an umbrella resource and not directly targetable; Office 365 and Microsoft Admin Portals are app groups (Admin Portals is for include, not a bulk exclusion). [same page]
- All resources with any resource exclusion: low-privilege scopes (User.Read etc.) were historically exempt; from a March 2026 phased rollout they are enforced as directory access (Azure AD Graph) when only those scopes are requested. [same page] Detail page `CA/concept-enforcement-resource-exclusions` not fetched: **UNVERIFIED**.
- Service dependencies (e.g. Teams depends on Exchange/SharePoint) matter for real sign-ins and are NOT considered by What If. [CA/what-if-tool]
- Report-only does not evaluate the User Actions scope. [CA/concept-conditional-access-report-only]

## 4. Conditions
- Default is all device platforms and all client app types when unconfigured. Platforms: Android, iOS, Windows, macOS, Linux; platform comes from unverified user-agent data, so it is spoofable. [CA/concept-conditional-access-conditions]
- Client apps: Browser, Mobile apps and desktop clients (modern); Exchange ActiveSync and Other clients (legacy). Legacy clients cannot do MFA or pass device state, so MFA/compliance grants block them. [same page]
- Network: Any location, All trusted, All Compliant Network (GSA), selected named locations (IPv4/IPv6 CIDR, countries by IP or GPS, optional "unknown countries"). The IP seen is the proxy's; X-Forwarded-For is ignored. Evaluated at sign-in and refresh-token use (about hourly). Limits: 195 named locations, 2000 ranges each. [CA/concept-assignment-network]
- Filter for devices: include/exclude mode with a rule over device attributes (isCompliant, trustType, operatingSystem, extensionAttribute1-15, ...), max 3072 chars. Unregistered devices have all properties null: positive operators do NOT match, negative operators DO match. extensionAttributes only populate for Intune-managed, compliant or hybrid-joined devices. Cannot combine with the deprecated device-state condition. [CA/concept-condition-filters-for-devices]
- Risk: sign-in risk, user risk (ID Protection), insider risk (Purview); preview: agent risk, authentication flows (device code, authentication transfer). [CA/concept-conditional-access-conditions]

## 5. Grant controls
- Block, or grant with one or more of: MFA, authentication strength, compliant device, hybrid joined, approved client app, app protection policy, password change, terms of use, identity verification. Multiple controls default to AND; "require one of" gives OR. [CA/concept-conditional-access-grant]
- Windows Hello for Business satisfies the MFA control. Compliant-device supports Windows 10+, iOS, Android, macOS, Linux Ubuntu; InPrivate Edge counts as non-compliant. [same page]
- Password change must target All resources and cannot be combined with other controls. Approved client app retires March 2026 in favour of app protection policy. [same page]
- Authentication strength is defined under Authentication methods. Whether it may coexist with the plain MFA control in one policy: **UNVERIFIED** (not on the fetched page).

## 6. Session controls
- App enforced restrictions (Exchange/SharePoint only), Conditional Access App Control (Defender for Cloud Apps), sign-in frequency, persistent browser session, customize CAE, disable resilience defaults, token protection, GSA security profile. [CA/concept-conditional-access-session]
- How session controls from several policies merge (e.g. which sign-in frequency wins): **UNVERIFIED** (not on fetched pages).

## 7. Report-only mode
- Graph state `enabledForReportingButNotEnforced`; portal "Report-only". Evaluated during sign-in, never enforced, logged on the Report-only tab. User Actions scope unsupported. Report-only compliance policies can still prompt for device certificates on macOS/iOS/Android. [CA/concept-conditional-access-report-only; G/resources/whatifanalysisresult]

## 8. Result values
Per-policy `appliedConditionalAccessPolicies[].result` (beta): `success`, `failure`, `notApplied`, `notEnabled` (policy disabled), `unknown`, `unknownFutureValue`, plus evolvable `reportOnlySuccess`, `reportOnlyFailure`, `reportOnlyNotApplied`, `reportOnlyInterrupted`, `notAppliedAllAppsExclusion`, `reportOnlyNotAppliedAllAppsExclusion`, `notEnoughInformation`. [G/resources/appliedconditionalaccesspolicy?view=graph-rest-beta]
- Portal meanings: Report-only Success = conditions and non-interactive controls met; Failure = conditions met, controls not met (includes block); User action required = conditions met but the user would need to act; Not applied = a condition unmet. Enabled Success "might still be blocked by a different policy". [CA/concept-conditional-access-report-only] Mapping "User action required" to `reportOnlyInterrupted` is inferred: **UNVERIFIED**.
- Sign-in level `conditionalAccessStatus`: `success`, `failure`, `notApplied`, `unknownFutureValue`. [G/resources/signin?view=graph-rest-beta]
- Per-policy detail: `conditionsSatisfied`/`conditionsNotSatisfied` (users, application, devicePlatform, location, clientType, signInRisk, userRisk, deviceState, ...), `includeRulesSatisfied`, `excludeRulesSatisfied`, `enforcedGrantControls`, `enforcedSessionControls`, `sessionControlsNotSatisfied`. [G/resources/appliedconditionalaccesspolicy]
- Permissions to read this on sign-ins are on `G/signin-list#permissions` (not fetched): **UNVERIFIED**.

## 9. What If evaluation API (cross-check oracle?)
- Exists: `POST https://graph.microsoft.com/beta/identity/conditionalAccess/evaluate` ("What If evaluation"). Beta: unsupported in production. [G/conditionalaccessroot-evaluate?view=graph-rest-beta]
- v1.0: the What If tool page calls it a "public and fully supported API" powering the portal, but the reference page fetched carries only a beta moniker. v1.0 GA: **UNVERIFIED**. [CA/what-if-tool]
- Permissions (delegated work/school and application): least privilege `Policy.Read.ConditionalAccess`; also `Policy.Read.All`, `Policy.ReadWrite.ConditionalAccess`. Personal accounts unsupported. [G/conditionalaccessroot-evaluate]
- Inputs: `signInIdentity` (userSignIn with userId; also external user or single-tenant service principal), `signInContext` (applicationContext with app IDs, authContext, userActionContext), `signInConditions` (devicePlatform, clientAppType, signInRiskLevel, userRiskLevel, insiderRiskLevel, country, ipAddress, authenticationFlow.transferMethod, deviceInfo.isCompliant), optional `appliedPoliciesOnly`. [G/conditionalaccessroot-evaluate]
- Output: collection of `whatIfAnalysisResult` = the policy object plus `policyApplies` (bool) and, when false, `analysisReasons`: `notEnoughInformation`, `invalidCondition`, `users`, `workloadIdentities`, `application`, `userActions`, `authenticationContext`, `devicePlatform`, `devices`, `clientApps`, `location`, `signInRisk`, `emptyPolicy`, `invalidPolicy`, `policyNotEnabled`, `userRisk`, `time`, `insiderRisk`, `authenticationFlow` (+ agent values). [G/resources/whatifanalysisresult?view=graph-rest-beta]
- Behaviour: only enabled and report-only policies are evaluated; the reason given is the FIRST unmet condition; applying policies list the grant/session controls to satisfy. [CA/what-if-tool]
- Limits: needs ALL sign-in parameters, otherwise unprovided conditions make a policy "not apply" (docs example: location+risk policy is Does not apply until both are supplied); apps must be App IDs, groups like "Office 365" do not match; no service dependencies. [CA/what-if-tool]
- Verdict for Tesseract: usable as a **cross-check oracle for applicability only** (which policies apply and why not). It returns no allow/block outcome and does not say whether grants are satisfied, reads the live tenant's current state, and is beta. Use it in tests against a test tenant, never as the verdict source ("math disposes"). Fidelity vs real sign-ins in edge cases (nested groups, token-time role membership, CAE) is **UNVERIFIED**.

## UNVERIFIED summary
1. v1.0 GA of `evaluate`. 2. Auth strength + MFA control coexistence. 3. Session-control merge across policies. 4. `reportOnlyInterrupted` = "User action required" mapping. 5. Sign-in log CA-read permission details. 6. Post-March-2026 resource-exclusion enforcement details. 7. Oracle fidelity in edge cases.
