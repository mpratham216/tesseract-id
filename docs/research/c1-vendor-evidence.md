# C1 vendor evidence (Entra / Microsoft Graph)
*Status: **Proposed** · C1-S1 (TES-37) · Architect · 2026-11-25 · [C1 plan](../plans/C1-identity-ir.md), section 3*

**How to read it.** Evidence is a web search restricted to `learn.microsoft.com`: the result's summary of the linked page, not the page itself (no page was opened and no tenant was read).
- **VERIFIED**: the summary of an official page states exactly what the row says, nothing wider.
- **UNVERIFIED**: not stated by any result. The fallback in the row applies until it is checked.
- **opaque**: the value has no name of ours and becomes `opaque` (union) or `approximated` (`Fact`).

Unless marked *beta*, pages are Graph v1.0. Microsoft says `/beta` APIs can change and are not supported in production (stated on the [beta signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-beta) page). Some pages were reported 1 to 2.5 years old by the search index.

**Rule for every closed enum below:** a value not listed, `unknownFutureValue`, or null is never passed through: it is `opaque` or `approximated`.

## 1. Directory
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `User.accountEnabled` | `accountEnabled` (Boolean; needs `$select`) | [user](https://learn.microsoft.com/en-us/graph/api/resources/user?view=graph-rest-1.0) | VERIFIED. Absent because not selected = `notCollected`, never false |
| `User.userType` `member\|guest` | `userType`: `Member`, `Guest` (needs `$select`) | same | VERIFIED, both values; filtering on null is documented, so null occurs: approximated |
| `User.domainId` | none found; would be derived from the sign-in name suffix in the platform | none | **UNVERIFIED.** Fallback: a domain that does not resolve is a `danglingReference` |
| `Group.membershipKind` `dynamic` | `groupTypes` contains `DynamicMembership` | [group](https://learn.microsoft.com/en-us/graph/api/resources/group?view=graph-rest-1.0) | VERIFIED |
| `Group.membershipKind` `assigned` | absence of that value | same | Inferred (no vendor value named assigned) |
| `Group` rule, not modelled | `membershipRule`, `membershipRuleProcessingState` `On`/`Paused` | same | VERIFIED. Paused: the member list can be out of date; C3 decides the effect |
| `GroupMembership` from nested closure | `transitiveMembers`: direct and transitive members | same | VERIFIED; member types include users, groups and **devices** |
| `GroupMembership.direct` | `GET /groups/{id}/members` | none | **UNVERIFIED** (endpoint not in results) |
| `GroupMembership.memberId` (user or group) | device members also exist | group | Devices cannot be expressed; see finding F5 |
| `RoleAssignment.principalId` | `principalId`: users, role-assignable groups, service principals | [unifiedRoleAssignment](https://learn.microsoft.com/en-us/graph/api/resources/unifiedroleassignment?view=graph-rest-1.0) | VERIFIED |
| `RoleAssignment.roleId` | `roleDefinitionId` | same | VERIFIED. That CA `includeRoles` uses the same id: **UNVERIFIED** |
| `RoleAssignment.active` true | `unifiedRoleAssignmentScheduleInstance` is the instance of an **active** assignment; `assignmentType` `Assigned`/`Activated` | [schedule instance](https://learn.microsoft.com/en-us/graph/api/resources/unifiedroleassignmentscheduleinstance?view=graph-rest-1.0) | VERIFIED |
| `RoleAssignment.active` false | eligible assignments (another resource) | none | **UNVERIFIED** |
| (missing) scope | `directoryScopeId`: `/`, administrative unit, application, attribute set | unifiedRoleAssignment | VERIFIED; see finding F1 |

## 2. Conditional Access policy
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `CaPolicy.state` `on\|off\|reportOnly` | `state`: `enabled`, `disabled`, `enabledForReportingButNotEnforced` | [conditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccesspolicy?view=graph-rest-1.0) | VERIFIED, all three |
| `sessionControls[]` | `sessionControls` (enforced after sign-in) | same | Property VERIFIED; members UNVERIFIED: each is `opaque` in v0 |
| Condition `users`: `all`, `none`, `named`, `id` | `includeUsers`: ids, `All`, `None`, `GuestsOrExternalUsers`; `includeGroups`, `includeRoles` and the `exclude` counterparts | [conditionalAccessUsers](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessusers?view=graph-rest-1.0) | VERIFIED. Typed guest object (`includeGuestsOrExternalUsers`): property VERIFIED, content `opaque` |
| Condition `applications`: `all`, `named`, `id` | `includeApplications`: ids, `All`, `Office365`, `MicrosoftAdminPortals`; user actions | [conditionalAccessApplications](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessapplications?view=graph-rest-1.0) | VERIFIED. `None` **UNVERIFIED**; user actions `opaque` |
| Condition `locations`: `all`, `named`, `id` | `includeLocations`: ids, `All`, `AllTrusted` | [conditionalAccessLocations](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccesslocations?view=graph-rest-1.0) | VERIFIED (`excludeLocations` `AllTrusted` too, in a [sample](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-post-policies?view=graph-rest-1.0)) |
| Condition `platforms` | `platforms` | [conditionSet](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessconditionset?view=graph-rest-1.0) | Property VERIFIED; platform values **UNVERIFIED**: `opaque` |
| Condition `devices` | `devices` | same | Property VERIFIED; device filter **UNVERIFIED**: `opaque` |
| Condition `clientApps` | `clientAppTypes`: `all`, `browser`, `mobileAppsAndDesktopClients`, `exchangeActiveSync`, `easSupported`, `other` | same | VERIFIED. `easUnsupported` (to be deprecated): `opaque` |
| Condition `riskLevels` | `signInRiskLevels` (`low`, `medium`, `high`, `hidden`, `none`), `userRiskLevels` | same | Sign-in values VERIFIED; user values: type only. **Two** vendor properties; see finding F2 |
| Condition `opaque` | `authenticationFlows`, `insiderRiskLevels` (`minor`, `moderate`, `elevated`; docs disagree on the shape) | same | Existence VERIFIED; `opaque` |
| `grant` `block`; items `mfa`, `compliantDevice`, `hybridJoinedDevice` | `builtInControls`: `block`, `mfa`, `compliantDevice`, `domainJoinedDevice` | [grantControls](https://learn.microsoft.com/en-us/graph/api/resources/conditionalaccessgrantcontrols?view=graph-rest-1.0) | Values VERIFIED; that `domainJoinedDevice` means hybrid joined is **UNVERIFIED** |
| `grant` item `opaque` | `approvedApplication`, `compliantApplication`, `passwordChange`, `riskRemediation` (only with the `Prefer` header, see F4), `customAuthenticationFactors`, `termsOfUse` | same | VERIFIED; `opaque` |
| `grant.operator` | `operator` (string); `OR` in samples | same | Property and `OR` VERIFIED; `AND` **UNVERIFIED** |
| `grant` item `authStrength` | `authenticationStrength` | none | **UNVERIFIED** (absent from results). Schema may keep the arm; C3 cannot emit it until verified |
| `grant` `none` | no grant controls | none | Our value; vendor form **UNVERIFIED** |

## 3. Locations, authentication, domains, devices
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `NamedLocation` `ipRanges.cidrs`, `trusted` | `ipRanges` (IPv4 CIDR or IPv6), `isTrusted` (default false) | [ipNamedLocation](https://learn.microsoft.com/en-us/graph/api/resources/ipnamedlocation?view=graph-rest-1.0) | VERIFIED |
| `countries.codes`, `includeUnknown` | `countriesAndRegions` (two-letter codes), `includeUnknownCountriesAndRegions` (default false) | [countryNamedLocation](https://learn.microsoft.com/en-us/graph/api/resources/countrynamedlocation?view=graph-rest-1.0) | VERIFIED |
| `opaque` location | `countryLookupMethod`: `clientIpAddress` (default), `authenticatorAppGps` | same | VERIFIED. GPS is not IP-based: the whole definition is `opaque` |
| `AuthStrength.allowedCombinations` | `allowedCombinations`: single values or comma-joined (`password,sms`; spacing varies in docs) | [authenticationStrengthPolicy](https://learn.microsoft.com/en-us/graph/api/resources/authenticationstrengthpolicy?view=graph-rest-1.0) | VERIFIED. C3 splits on comma and trims |
| Method names (one closed enum) | `password`, `voice`, `hardwareOath`, `softwareOath`, `sms`, `fido2`, `windowsHelloForBusiness`, `microsoftAuthenticatorPush`, `deviceBasedPush`, `temporaryAccessPassOneTime`, `temporaryAccessPassMultiUse`, `email`, `x509CertificateSingleFactor`, `x509CertificateMultiFactor`, `federatedSingleFactor`, `federatedMultiFactor` | same | VERIFIED, all sixteen, for this API only |
| Approximated strength | `combinationConfigurations` (e.g. allowed FIDO2 AAGUIDs) narrow a combination | [combinations](https://learn.microsoft.com/en-us/graph/api/resources/authenticationstrengthpolicy?view=graph-rest-1.0) | VERIFIED for `fido2`. Non-empty: that entity is approximated |
| `AuthMethodPolicy.method` | configuration `id` (e.g. `fido2` in a path) | [authenticationMethodConfiguration](https://learn.microsoft.com/en-us/graph/api/resources/authenticationmethodconfiguration?view=graph-rest-1.0) | `id` VERIFIED; its values and mapping to the enum above **UNVERIFIED**: unmapped is approximated |
| `AuthMethodPolicy.enabled` | `state`: `enabled`, `disabled` | same | VERIFIED |
| `AuthMethodPolicy.targets` | `includeTargets` (derived types), `excludeTargets` (base type) | same; [fido2 update](https://learn.microsoft.com/en-us/graph/api/fido2authenticationmethodconfiguration-update?view=graph-rest-1.0) | VERIFIED; see finding F3 |
| `UserAuthMethods.methods` | `userRegistrationDetails.methodsRegistered`: strings, e.g. `mobilePhone`, `email`, `passKeyDeviceBound` | [userRegistrationDetails](https://learn.microsoft.com/en-us/graph/api/resources/userregistrationdetails?view=graph-rest-1.0) | Property VERIFIED (example values *beta*). **Not the same names as the enum above**; mapping UNVERIFIED: approximated |
| `Domain.name` | `id`: fully qualified domain name; a key that cannot change | [domain](https://learn.microsoft.com/en-us/graph/api/resources/domain?view=graph-rest-1.0) | VERIFIED |
| `Domain.authentication` | `authenticationType`: `Managed`, `Federated` | same | VERIFIED |
| `federation.issuer` | `issuerUri` | [internalDomainFederation](https://learn.microsoft.com/en-us/graph/api/resources/internaldomainfederation?view=graph-rest-1.0) | VERIFIED. A list endpoint exists; more than one configuration: `opaque` |
| `MfaBehavior` | `federatedIdpMfaBehavior`: `acceptIfMfaDoneByFederatedIdp`, `enforceMfaByFederatedIdp`, `rejectMfaByFederatedIdp` | same | VERIFIED, all three; keep the vendor names |
| `MfaBehavior` absent | documented default is "accept" only if legacy `SupportsMfa` is also unset | same | VERIFIED. We do not read `SupportsMfa`: absent is **approximated**, never the default |
| `Device.trustType` | `trustType`: `Workplace`, `AzureAd`, `ServerAd` | [device](https://learn.microsoft.com/en-us/graph/api/resources/device?view=graph-rest-1.0) | VERIFIED |
| `Device.compliant` | `isCompliant` | same | VERIFIED |
| `Device.managed` | `isManaged`: v1.0 sample and beta table, **not** the v1.0 table | same | v1.0 support **UNVERIFIED**; absent is `notCollected` |
| `Device.os`, `osVersion` | `operatingSystem`, `operatingSystemVersion` (strings) | same | VERIFIED; free strings, not an enum |
| `Device.userIds` | `registeredOwners` or `registeredUsers` (two relations; equal at registration) | same | Both VERIFIED; **which one is meant is undecided**, finding F5 |

## 4. Sign-ins
| Our name | Vendor name | Source | Status |
|---|---|---|---|
| `occurredAt` | `createdDateTime` | [signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-1.0) | VERIFIED (sample). Precision **UNVERIFIED** |
| `userId` | `userId` | none | **UNVERIFIED** (excerpts truncated) |
| `context.appId`, `ip` | `appId`, `ipAddress` | [signIn *beta*](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-beta) | VERIFIED on beta; v1.0 not stated |
| `context.clientApp` | `clientAppUsed`: e.g. `Browser`, `IMAP`, `SMTP` | v1.0 (name); *beta* (values) | VERIFIED. **Not** the policy's `clientAppTypes` names; mapping UNVERIFIED: approximated |
| `context.country` | `location` / `countryOrRegion` | none | **UNVERIFIED** |
| `context.risk` | `riskLevelDuringSignIn` and others | none | **UNVERIFIED**; see F2 |
| `context.device` | `deviceDetail`: `deviceId`, `isCompliant`, `isManaged`, `operatingSystem`, `trustType` | [deviceDetail](https://learn.microsoft.com/en-us/graph/api/resources/devicedetail?view=graph-rest-1.0) | VERIFIED. Nulls and empty `deviceId` occur in a sample: `notCollected`, never false. `trustType` strings UNVERIFIED (not the `device` values) |
| `context.methodsUsed` | `authenticationMethodsUsed`, `authenticationDetails` | signIn *beta* | VERIFIED **on beta only**; values are labels (`SMS`, `Authenticator App`, `FIDO`, ...): mapping UNVERIFIED |
| `observed.result` | `conditionalAccessStatus`: `success`, `failure`, `notApplied` | v1.0 (name); *beta* (values) | VERIFIED |
| `observed.policyResults[]` | `appliedConditionalAccessPolicies` (`id`, `result`) | [appliedConditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/resources/appliedconditionalaccesspolicy?view=graph-rest-1.0) | VERIFIED; **omitted** when the caller lacks permission to read CA data: finding F4 |
| its `result` | `success`, `failure`, `notApplied`, `notEnabled`, `unknown`, `reportOnlySuccess`, `reportOnlyFailure`, `reportOnlyNotApplied`, `reportOnlyInterrupted` | same | VERIFIED; the report-only four need `Prefer: include-unknown-enum-members`. `notAppliedAllAppsExclusion` and its report-only twin (preview, [what's new](https://learn.microsoft.com/en-us/graph/whats-new-overview)): `opaque` |

**Is the order of `methodsUsed` meaningful?** No result on either collection says so; neither does any sample. It stays a **set**. Steps carry `authenticationStepDateTime` ([authenticationDetail](https://learn.microsoft.com/en-us/graph/api/resources/authenticationdetail?view=graph-rest-beta), *beta*), so a later need for order would use that field, not array position.

## 5. Vendor ids
| Entity | Key | Status |
|---|---|---|
| `CaPolicy` | `id`, documented as identifier, read-only | VERIFIED |
| `Domain` | `id` = domain name, key that cannot change | VERIFIED; it is a name by design |
| `User` | `id` (string, in the JSON representation) | Existence VERIFIED; immutability UNVERIFIED |
| `AuthMethodPolicy` | configuration `id` | Existence VERIFIED; immutability UNVERIFIED |
| `Group`, `Device`, `NamedLocation`, `AuthStrength`, `RoleAssignment`, `SignIn` | `id` expected | **UNVERIFIED**: excerpts did not state it. `RoleAssignment` also depends on which resource is read |
| `GroupMembership`, `UserAuthMethods` | none assumed: composite keys of plan section 4 | That the vendor gives none is UNVERIFIED; the composite key is valid either way |

No source proves any vendor id case-insensitive, so **nothing is lower-cased**. `Domain` against `User.domainId` is the case that could mismatch; it fails closed as `danglingReference`.

## 6. Findings for the plan (not applied; PO decides)
| # | Finding | Proposal |
|---|---|---|
| F1 | A role assignment has a scope; the IR has no field, so an administrative-unit assignment would read as tenant-wide | Add `scope: tenant \| opaque` |
| F2 | Sign-in risk and user risk are separate policy conditions; the IR has one `riskLevels` and one `context.risk` | Split into `signInRiskLevels` and `userRiskLevels`, and the same in `context` |
| F3 | Auth-method policies have exclusions; `targets[]` cannot express them | `targets` {`include[]`, `exclude[]`} |
| F4 | `policyResults` is omitted without permission, and an empty array would read as "no policy applied". C3 must also send the `Prefer` header or lose report-only results | Make `policyResults` a `Fact` |
| F5 | `Device.userIds` has two candidate sources; group members can be devices | `userIds` = `registeredUsers`, named in the C3 plan; allow a device as `memberId` |
| F6 | `methodsUsed` is on beta only | Stay on v1.0: `methodsUsed` is `notCollected` until the PO allows beta reads. This limits C6's MFA comparison |

## 7. Still UNVERIFIED
1. `User.domainId` source; `/groups/{id}/members`; eligible role assignments; role id join with `includeRoles`.
2. `None` for applications; platform values; device filter; user risk values; session-control members; operator `AND`; `authenticationStrength` on grants; meaning of `domainJoinedDevice`; form of "no grant".
3. Mapping of registered methods, method-policy ids, sign-in method labels and `clientAppUsed` to our enums.
4. `isManaged` on v1.0; sign-in `userId`, country, risk, `trustType` strings; v1.0 `appId` and `ipAddress`.
5. Vendor ids marked in section 5; id case; timestamp precision.

Items with no verified value stay `opaque` or `approximated` in the schemas, which meets the C1-S1 criterion. Fields with no verified vendor source (`User.domainId`, `SignIn.userId`) are the exception: **verify them before C1-S2a/S2b or remove them**. Vendor ids must be confirmed too.
