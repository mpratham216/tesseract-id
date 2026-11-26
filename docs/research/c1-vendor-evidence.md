# C1 vendor evidence (Entra / Microsoft Graph)
*Status: **Accepted with ADR-0007 (PO, 2026-11-26)** · C1-S1 (TES-37) · Architect · 2026-11-25, updated 2026-11-26 · [C1 plan](../plans/C1-identity-ir.md), section 3*

**How to read it.** Two kinds of evidence; no tenant was read.
- **VERIFIED (page)**: the Orchestrator read the official Graph v1.0 page in full on 2026-11-26 and it states exactly what the row says.
- **VERIFIED (weaker: page summary)**: from a full read whose tail came back as a model summary, not verbatim.
- **VERIFIED** (plain): a web search restricted to `learn.microsoft.com` summarised the linked page (2026-11-25); the page was not opened.
- **UNVERIFIED**: not stated by any source. The fallback in the row applies until it is checked.
- **opaque**: the value has no name of ours and becomes `opaque` (union) or `approximated` (`Fact`).

Unless marked *beta*, pages are Graph v1.0. Microsoft says `/beta` APIs can change and are not supported in production (stated on the [beta signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-beta) page).

**Rule for every closed enum below:** a value not listed, `unknownFutureValue`, or null is never passed through: it is `opaque` or `approximated`.

## 1. Directory
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `User.accountEnabled` | `accountEnabled` (Boolean; needs `$select`) | [user](https://learn.microsoft.com/en-us/graph/api/resources/user?view=graph-rest-1.0) | VERIFIED (page) for Boolean; `$select` plain VERIFIED. Absent because not selected = `notCollected`, never false |
| `User.userType` `member\|guest` | `userType`: `Member`, `Guest` | same | VERIFIED (weaker: page summary). Null occurs (filtering on null is documented): approximated |
| `User.domainId` | no domain property; only `onPremisesDomainName` (row not read). `userPrincipalName` is alias@domain | same | **UNVERIFIED** as a vendor field (UPN form: weaker, page summary). Finding F7 |
| `Group.membershipKind` `dynamic` | `groupTypes` contains `DynamicMembership`; `membershipRule` | [group](https://learn.microsoft.com/en-us/graph/api/resources/group?view=graph-rest-1.0) | VERIFIED (page) |
| `Group.membershipKind` `assigned` | absence of that value | same | Inferred (no vendor value named assigned) |
| `Group` rule, not modelled | `membershipRuleProcessingState` `On`/`Paused` | same | VERIFIED. Paused: the member list can be out of date; C3 decides the effect |
| `GroupMembership` from nested closure | `transitiveMembers` | same | VERIFIED (page) |
| `GroupMembership.direct` | `GET /groups/{id}/members`: direct only, "not transitive" | [list members](https://learn.microsoft.com/en-us/graph/api/group-list-members?view=graph-rest-1.0) | VERIFIED (page). Known issue: service principals are not listed on v1.0; finding F10 |
| `GroupMembership.memberId` (user or group) | members: users, organizational contacts, devices, service principals, groups | same | VERIFIED (page). Three kinds cannot be expressed; finding F5 |
| `RoleAssignment.principalId` | `principalId`: users, role-assignable groups, service principals | [unifiedRoleAssignment](https://learn.microsoft.com/en-us/graph/api/resources/unifiedroleassignment?view=graph-rest-1.0) | VERIFIED (page) |
| `RoleAssignment.roleId` | `roleDefinitionId` | same | VERIFIED (page). That CA `includeRoles` uses the same id: **UNVERIFIED**, so `includeRoles`/`excludeRoles` entries are `opaque` until verified |
| `RoleAssignment.active` true | `unifiedRoleAssignmentScheduleInstance`: instance of an **active** assignment; `assignmentType` `Assigned`/`Activated` | [schedule instance](https://learn.microsoft.com/en-us/graph/api/resources/unifiedroleassignmentscheduleinstance?view=graph-rest-1.0) | VERIFIED |
| `RoleAssignment.active` false | separate resource `unifiedRoleEligibilitySchedule`; `memberType` `Inherited`, `Direct`, `Group` | [eligibility schedule](https://learn.microsoft.com/en-us/graph/api/resources/unifiedroleeligibilityschedule?view=graph-rest-1.0) | VERIFIED (page). Other fields not read; finding F1 |
| (missing) scope | `directoryScopeId` (`/`, administrative unit, application, attribute set), `appScopeId` | unifiedRoleAssignment | Both properties VERIFIED (page); the `directoryScopeId` values plain VERIFIED. Finding F1 |

## 2. Conditional Access policy
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `CaPolicy.state` `on\|off\|reportOnly` | `state`: `enabled`, `disabled`, `enabledForReportingButNotEnforced` | [conditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccesspolicy?view=graph-rest-1.0) | VERIFIED, all three |
| `sessionControls[]` | `sessionControls` (enforced after sign-in) | same | Property VERIFIED; members UNVERIFIED: each is `opaque` in v0 |
| Condition `users`: `all`, `none`, `named`, `id` | `includeUsers`: ids, `All`, `None`, `GuestsOrExternalUsers`; `includeGroups`, `includeRoles` and the `exclude` counterparts | [conditionalAccessUsers](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessusers?view=graph-rest-1.0) | VERIFIED. Typed guest object (`includeGuestsOrExternalUsers`): property VERIFIED, content `opaque` |
| Condition `applications`: `all`, `named`, `id` | `includeApplications`: ids, `All`, `Office365`, `MicrosoftAdminPortals`; `excludeApplications`: ids, `Office365`, `MicrosoftAdminPortals` | [conditionalAccessApplications](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessapplications?view=graph-rest-1.0) | VERIFIED (page). `None` not stated: **UNVERIFIED**, so it is `opaque` (enum rule) and our `none` is not emitted. `includeUserActions` (`urn:user:registersecurityinfo`, `urn:user:registerdevice`) and `applicationFilter`: VERIFIED (page), `opaque` |
| Condition `locations`: `all`, `named`, `id` | `includeLocations`: ids, `All`, `AllTrusted` | [conditionalAccessLocations](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccesslocations?view=graph-rest-1.0) | VERIFIED (`excludeLocations` `AllTrusted` too, in a [sample](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-post-policies?view=graph-rest-1.0)) |
| Condition `platforms` | `includePlatforms`/`excludePlatforms`: `android`, `iOS`, `windows`, `windowsPhone`, `macOS`, `linux`, `all` | [conditionalAccessPlatforms](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessplatforms?view=graph-rest-1.0) | VERIFIED (page). `all` maps to `all`, the rest to `named` |
| Condition `devices` | `devices` | [conditionSet](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessconditionset?view=graph-rest-1.0) | Property VERIFIED (page); device filter **UNVERIFIED**: `opaque` |
| Condition `clientApps` | `clientAppTypes`: `all`, `browser`, `mobileAppsAndDesktopClients`, `exchangeActiveSync`, `easSupported`, `other` | same | VERIFIED (page), all six. Any other value (e.g. `easUnsupported`): `opaque` |
| Conditions `signInRiskLevels`, `userRiskLevels` | `signInRiskLevels`, `userRiskLevels`: `low`, `medium`, `high`, `hidden`, `none` | same | VERIFIED (page), both. **Two** properties (F2); `hidden` is not a level (F8) |
| Condition `opaque` | `authenticationFlows`; `servicePrincipalRiskLevels` (`low`, `medium`, `high`, `none`); `insiderRiskLevels` (`minor`, `moderate`, `elevated`) | same | VERIFIED (page); `opaque` |
| `grant` `block`; items `mfa`, `compliantDevice` | `builtInControls`: `block`, `mfa`, `compliantDevice` | [grantControls](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessgrantcontrols?view=graph-rest-1.0) | VERIFIED (page) |
| `grant` item `opaque` (not `hybridJoinedDevice`) | `domainJoinedDevice` | same | Value VERIFIED (page); that it means hybrid joined is **UNVERIFIED**, so it is `opaque`. The schema may keep the `hybridJoinedDevice` arm; C3 does not emit it until verified |
| `grant` item `opaque` | `approvedApplication`, `compliantApplication`, `passwordChange`, `riskRemediation` (only with `Prefer: include-unknown-enum-members`), `customAuthenticationFactors`, `termsOfUse` | same | VERIFIED (page); `opaque` |
| `grant.operator` | `operator`: `AND`, `OR` | same | VERIFIED (page), both |
| `grant` item `authStrength` | `authenticationStrength`: optional **relationship** to `authenticationStrengthPolicy`, not a property | same | VERIFIED (page). How C3 reads it **UNVERIFIED**; finding F9 |
| `grant` `opaque` (not `none`) | no grant controls | same | Not stated on the page: vendor form **UNVERIFIED**, so a policy without grant controls has grant `opaque`; C3 does not emit `none` until verified |

## 3. Locations, authentication, domains, devices
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `NamedLocation` `ipRanges.cidrs`, `trusted` | `ipRanges` (IPv4 CIDR or IPv6), `isTrusted` (default false) | [ipNamedLocation](https://learn.microsoft.com/en-us/graph/api/resources/ipnamedlocation?view=graph-rest-1.0) | VERIFIED |
| `countries.codes`, `includeUnknown` | `countriesAndRegions` (two-letter codes), `includeUnknownCountriesAndRegions` (default false) | [countryNamedLocation](https://learn.microsoft.com/en-us/graph/api/resources/countrynamedlocation?view=graph-rest-1.0) | VERIFIED |
| `opaque` location | `countryLookupMethod`: `clientIpAddress` (default), `authenticatorAppGps` | same | VERIFIED. GPS is not IP-based: the whole definition is `opaque` |
| `AuthStrength.allowedCombinations` | `allowedCombinations` (collection of `authenticationMethodModes`): single values or comma-joined (`password,sms`) | [authenticationStrengthPolicy](https://learn.microsoft.com/en-us/graph/api/resources/authenticationstrengthpolicy?view=graph-rest-1.0) | Property VERIFIED (page); comma form plain VERIFIED. C3 splits on comma and trims |
| Method names (one closed enum) | `password`, `voice`, `hardwareOath`, `softwareOath`, `sms`, `fido2`, `windowsHelloForBusiness`, `microsoftAuthenticatorPush`, `deviceBasedPush`, `temporaryAccessPassOneTime`, `temporaryAccessPassMultiUse`, `email`, `x509CertificateSingleFactor`, `x509CertificateMultiFactor`, `federatedSingleFactor`, `federatedMultiFactor` | [authenticationMethodModes](https://learn.microsoft.com/en-us/graph/api/resources/authenticationmethodmodes?view=graph-rest-1.0) (not the policy page) | VERIFIED (weaker: page summary), all sixteen, same names and order. The page also lists `unknownFutureValue` and `qrCodePin`; `qrCodePin` comes only with `Prefer: include-unknown-enum-members` (evolvable enum), so C3 must send that header (as for `riskRemediation`, F4) or receive `unknownFutureValue`. Both, and any value not listed, are approximated |
| Approximated strength | `combinationConfigurations` (e.g. allowed FIDO2 AAGUIDs) narrow a combination | same | VERIFIED for `fido2`. Non-empty: that entity is approximated |
| `AuthMethodPolicy.method` | configuration `id` (e.g. `fido2` in a path) | [authenticationMethodConfiguration](https://learn.microsoft.com/en-us/graph/api/resources/authenticationmethodconfiguration?view=graph-rest-1.0) | `id` VERIFIED; its values and mapping to the enum above **UNVERIFIED**: unmapped is approximated |
| `AuthMethodPolicy.enabled` | `state`: `enabled`, `disabled` | same | VERIFIED |
| `AuthMethodPolicy.targets` | `includeTargets` (derived types), `excludeTargets` (base type) | same; [fido2 update](https://learn.microsoft.com/en-us/graph/api/fido2authenticationmethodconfiguration-update?view=graph-rest-1.0) | VERIFIED; see finding F3 |
| `UserAuthMethods.methods` | `userRegistrationDetails.methodsRegistered`: strings, e.g. `mobilePhone`, `email`, `passKeyDeviceBound` | [userRegistrationDetails](https://learn.microsoft.com/en-us/graph/api/resources/userregistrationdetails?view=graph-rest-1.0) | Property VERIFIED (example values *beta*). **Not the same names as the enum above**; mapping UNVERIFIED: approximated |
| `Domain.name` | `id`: fully qualified domain name; a key that cannot change | [domain](https://learn.microsoft.com/en-us/graph/api/resources/domain?view=graph-rest-1.0) | VERIFIED |
| `Domain.authentication` | `authenticationType`: `Managed`, `Federated` | same | VERIFIED |
| `federation.issuer` | `issuerUri` | [internalDomainFederation](https://learn.microsoft.com/en-us/graph/api/resources/internaldomainfederation?view=graph-rest-1.0) | VERIFIED. A list endpoint exists; more than one configuration: `opaque` |
| `MfaBehavior` | `federatedIdpMfaBehavior`: `acceptIfMfaDoneByFederatedIdp`, `enforceMfaByFederatedIdp`, `rejectMfaByFederatedIdp` | same | VERIFIED, all three; keep the vendor names |
| `MfaBehavior` absent | documented default is "accept" only if legacy `SupportsMfa` is also unset | same | VERIFIED. We do not read `SupportsMfa`: absent is **approximated**, never the default |
| `Device.trustType` | `trustType`: `Workplace`, `AzureAd`, `ServerAd` | [device](https://learn.microsoft.com/en-us/graph/api/resources/device?view=graph-rest-1.0) | VERIFIED (page) |
| `Device.compliant` | `isCompliant` (Boolean, read-only) | same | VERIFIED (page) |
| `Device.managed` | `isManaged` (Boolean, MDM) | same | VERIFIED (page) on v1.0. Absent is still `notCollected` |
| `Device.os`, `osVersion` | `operatingSystem`, `operatingSystemVersion` (strings) | same | VERIFIED; free strings, not an enum |
| `Device.userIds` | `registeredUsers` (relationship); `registeredOwners` | same | `registeredUsers` VERIFIED (page), `registeredOwners` plain VERIFIED; `registeredUsers` is meant (finding F5, decided) |

## 4. Sign-ins
All on [signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-1.0) unless another source is named.

| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `occurredAt` | `createdDateTime` (DateTimeOffset, UTC) | signIn | VERIFIED (page). Precision not stated: **UNVERIFIED** |
| `userId` | `userId`: "ID of the user that initiated the sign-in" | signIn | VERIFIED (page) |
| `context.appId`, `ip` | `appId` (GUID string), `ipAddress` | signIn | VERIFIED (page) |
| `context.clientApp` | `clientAppUsed`: browser, modern clients, Exchange ActiveSync, IMAP, MAPI, SMTP, POP, other clients | signIn | VERIFIED (page) as described; exact strings beyond `Browser` and the mapping to `clientAppTypes` **UNVERIFIED**: approximated |
| `context.country` | `location` (`signInLocation`: "city, state, and country code"); `countryOrRegion` named only as a `$filter` target | signIn | `location` VERIFIED (page); sub-field name **UNVERIFIED** (signInLocation not read): approximated |
| `context.signInRisk` | `riskLevelDuringSignIn`, `riskLevelAggregated`: `none`, `low`, `medium`, `high`, `hidden` | signIn | VERIFIED (page); `hidden` means ID Protection not enabled (P2); findings F2, F8 |
| `context.userRisk` (F2) | none found: no signIn property read is stated to carry user risk | signIn | **UNVERIFIED**: approximated until a source is verified |
| `context.device` | `deviceDetail`: `deviceId`, `isCompliant`, `isManaged`, `operatingSystem`, `trustType` | [deviceDetail](https://learn.microsoft.com/en-us/graph/api/resources/devicedetail?view=graph-rest-1.0) | VERIFIED (sub-fields not on the signIn page). Nulls and empty `deviceId` occur in a sample: `notCollected`, never false. `trustType` strings UNVERIFIED |
| `context.methodsUsed` | `authenticationMethodsUsed`, `authenticationDetails` | signIn *beta* | **Not on v1.0** VERIFIED (page); on beta only. Labels (`SMS`, `Authenticator App`, ...): mapping UNVERIFIED. Finding F6 |
| `observed.result` | `conditionalAccessStatus`: `success`, `failure`, `notApplied` | signIn | VERIFIED (page) |
| `observed.policyResults[]` | `appliedConditionalAccessPolicies` (`id`, `result`) | signIn; [appliedConditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/resources/appliedconditionalaccesspolicy?view=graph-rest-1.0) | Collection on signIn VERIFIED (page); its `id`, `result` and the **omission** without permission to read CA data plain VERIFIED (that page was not read): finding F4 |
| its `result` | `success`, `failure`, `notApplied`, `notEnabled`, `unknown`, `reportOnlySuccess`, `reportOnlyFailure`, `reportOnlyNotApplied`, `reportOnlyInterrupted` | same | VERIFIED; the report-only four need the `Prefer` header. `notAppliedAllAppsExclusion` and its report-only twin (preview, [what's new](https://learn.microsoft.com/en-us/graph/whats-new-overview)): `opaque` |

**Is the order of `methodsUsed` meaningful?** No source says so. It stays a **set**; a later need for order would use `authenticationStepDateTime` ([authenticationDetail](https://learn.microsoft.com/en-us/graph/api/resources/authenticationdetail?view=graph-rest-beta), *beta*), not array position.

## 5. Vendor ids
| Entity | Key, as the page words it | Status |
|---|---|---|
| `CaPolicy` | `id`, identifier, read-only | VERIFIED |
| `Domain` | `id` = domain name, key that cannot change | VERIFIED; the only id stated to be immutable |
| `User` | `id`: "unique identifier", "should be treated as an opaque identifier", "Key", "Read-only" | VERIFIED (page). We never parse it |
| `Group`, `Device` | `id`: "Key", "Not nullable", "Read-only" | VERIFIED (page). `Device.deviceId` is an alternate key set by the Device Registration Service; our key is `id` |
| `RoleAssignment` | `unifiedRoleAssignment.id`: "Key", "Read-only" | VERIFIED (page). Eligibility schedule `id` not read |
| `NamedLocation` | `id`: "Read-only" (not called a key) | VERIFIED (page) |
| `AuthStrength` | `id`: string, system-generated | VERIFIED (page) |
| `SignIn` | `id`: "Unique ID representing the sign-in activity" | VERIFIED (page) |
| `AuthMethodPolicy` | configuration `id` | Existence VERIFIED; immutability UNVERIFIED |
| `GroupMembership`, `UserAuthMethods` | none assumed: composite keys of plan section 4 | Valid whether or not the vendor has one |

"Key" and "Read-only" say the id identifies the object and clients cannot set it; **no page except `domain` says an id never changes**. Ids are stable by assumption, not proof. No source states any id is case-insensitive, so **nothing is lower-cased**; `Domain` against `User.domainId` could mismatch and fails closed as `danglingReference`.

## 6. Findings for the plan (decided by the PO, 2026-11-26; applied in plan D8 and ADR-0007 rule 8)
| # | Finding | Proposal and decision |
|---|---|---|
| F1 | A role assignment has a scope (`directoryScopeId`, `appScopeId`); the IR has no field, so an administrative-unit assignment reads as tenant-wide. Eligible assignments are a separate resource whose `memberType` can be `Group` or `Inherited` | Add `scope: tenant \| opaque`: `tenant` only when `directoryScopeId` is exactly `/` and `appScopeId` is null; any other value, or either property absent, is `opaque`. `active: false` rows come only from `unifiedRoleEligibilitySchedule`; the C3 plan names both resources. **Decided (PO, 2026-11-26): yes** |
| F2 | Sign-in risk and user risk are separate policy conditions (values now verified for both); the IR has one `riskLevels` and one `context.risk` | Split into `signInRiskLevels` and `userRiskLevels`, and the same in `context`. **Decided (PO, 2026-11-26): yes** |
| F3 | Auth-method policies have exclusions; `targets[]` cannot express them | `targets` {`include[]`, `exclude[]`}. **Decided (PO, 2026-11-26): yes** |
| F4 | `policyResults` is omitted without permission; an empty array would read as "no policy applied". Report-only results and the `riskRemediation` grant need the `Prefer` header (what arrives without it, presumably `unknownFutureValue`, is UNVERIFIED) | Make `policyResults` a `Fact`; C3 always sends `Prefer: include-unknown-enum-members`. **Decided (PO, 2026-11-26): yes** |
| F5 | `Device.userIds` has two candidate sources; group members can be devices, organizational contacts and service principals | `userIds` = `registeredUsers`, named in the C3 plan; `memberId` becomes user, group, device or `opaque`. **Decided (PO, 2026-11-26): yes** |
| F6 | `methodsUsed` is not on v1.0 (now page-verified) | Unchanged: `notCollected` until the PO allows beta reads. Limits C6's MFA comparison. **Decided (PO, 2026-11-26): no Graph beta reads**; stays `notCollected` |
| F7 | **New.** `User.domainId` has no vendor field. An always-approximated `Fact<ref>` would not work: ADR-0007 rule 2 gives the approximated arm no value, so C5 could not pick a trust and it would equal removal. Option (a): the platform takes the `userPrincipalName` suffix (UPN form: weaker evidence) and the IR carries `domainId: Fact<ref>`, **exact** when the suffix equals a `Domain.name` in the same snapshot (exact string match, no lower-casing), else `approximated` (`danglingReference`). UPN stays out of the IR (D4). That the UPN suffix selects a user's federation is **UNVERIFIED** and must be read before C5 relies on it. Option (b): remove `domainId`; C5 cannot pick a user's federation trust until C7 | PO chooses (a) or (b) before C1-S2a. Architect leans (a): it fails closed on any mismatch. **Decided (PO, 2026-11-26): option (a).** UPN-suffix trust selection stays UNVERIFIED; the C5 plan verifies it before a verdict relies on it |
| F8 | **New.** Risk level `hidden` means ID Protection is not enabled, not a level | In `context.risk`: `approximated`; in a policy condition: an `opaque` member. **Decided (PO, 2026-11-26): yes** |
| F9 | **New.** `authenticationStrength` is a relationship: a policy read without it looks as if it had no strength | A grant read without the relationship is `opaque`, never "no strength"; the C3 plan names how it is read. **Decided (PO, 2026-11-26): yes** |
| F10 | **New.** v1.0 `members` omits service principals (known issue; workaround beta or `$expand=members`). Plan section 4 allows one coverage item per entity type, so `GroupMembership` cannot be "complete except service principals" | Option (a), shape change: a coverage item gains an optional `memberKinds[]` (absent = every vendor kind, including kinds mapped to `opaque`), and the v1.0 read must set `user`, `group`, `device` (a C3 test). Option (b), no shape change: `GroupMembership` coverage is never complete on v1.0, so every non-membership is approximated (much more RISK). Option (c): C3 adopts the workaround (its limits UNVERIFIED). Architect recommends (a). **Decided (PO, 2026-11-26): option (a)** |
| F11 | **New.** Plan section 4 asks for an immutable vendor id and says an entity without one needs its key approved in C1-S1. Only `Domain`'s id is stated to be immutable; the others are "Key" and/or "Read-only" (section 5) | Recommend the PO approve, for v0, the section 5 keys of `User`, `Group`, `Device`, `RoleAssignment`, `NamedLocation`, `AuthStrength`, `SignIn`, `CaPolicy` and `AuthMethodPolicy` as stable by assumption. If one ever changes, references to the old id dangle and become approximated (fails closed, ADR-0007 rule 4); the entity reads as deleted and re-added. Revisit if C3 sees an id change. **Decided (PO, 2026-11-26): accepted** as stable ids for v0; a changed id dangles and fails closed |

## 7. Still UNVERIFIED
Each item names its fallback; none is mapped to a named value of ours until verified.
1. `User.domainId`: UPN-suffix match per F7 (a), else approximated; that the suffix selects the federation trust is verified in the C5 plan. Role id join with `includeRoles` (`opaque`); `onPremisesDomainName` (not read); eligibility schedule fields other than `memberType` (not mapped).
2. `None` for applications (`opaque`); device filter (`opaque`); session-control members (`opaque`); meaning of `domainJoinedDevice` (`opaque`); form of "no grant" (`opaque`); how `authenticationStrength` is read (`opaque`, F9); exact `clientAppUsed` strings (approximated).
3. Mapping of registered methods, method-policy ids, sign-in method labels and `clientAppUsed` to our enums (approximated).
4. Pages not read in full (rows stay at plain VERIFIED): ipNamedLocation, countryNamedLocation, signInLocation (`countryOrRegion`, approximated), deviceDetail (`trustType` strings, approximated), appliedConditionalAccessPolicy, userRegistrationDetails, authenticationMethodConfiguration, conditionalAccessPolicy (`state`), conditionalAccessUsers, conditionalAccessLocations, domain, internalDomainFederation.
5. Id immutability (only `Domain`; others accepted as stable for v0, F11); id case (nothing lower-cased); timestamp precision (C3 decides, ADR-0007).

**C1-S1 criterion:** met. `User.domainId` has no vendor field; its fallback is F7 (a), decided by the PO on 2026-11-26. Every other unverified item above is `opaque` or `approximated`. `SignIn.userId` is VERIFIED. Every entity id is stated on an official page; only `Domain`'s is stated to be immutable (F11).
