# Sign-in log records vs Conditional Access (CA) evaluation inputs (TES-72)

Date: 2026-12-02. Method: primary sources only (Microsoft Learn Graph reference and Entra CA docs, fetched 2026-12-02). No tenant data used. Items not confirmed against a primary page are marked **UNVERIFIED**.

## Sources
- S1 signIn, v1.0: https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-1.0
- S2 signIn, beta: https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-beta
- S3 appliedConditionalAccessPolicy, v1.0: https://learn.microsoft.com/en-us/graph/api/resources/appliedconditionalaccesspolicy?view=graph-rest-1.0
- S4 appliedConditionalAccessPolicy, beta: https://learn.microsoft.com/en-us/graph/api/resources/appliedconditionalaccesspolicy?view=graph-rest-beta
- S5 deviceDetail, beta: https://learn.microsoft.com/en-us/graph/api/resources/devicedetail?view=graph-rest-beta
- S6 networkLocationDetail, beta: https://learn.microsoft.com/en-us/graph/api/resources/networklocationdetail?view=graph-rest-beta
- S7 authenticationDetail, beta: https://learn.microsoft.com/en-us/graph/api/resources/authenticationdetail?view=graph-rest-beta
- S8 authenticationRequirementPolicy, beta: https://learn.microsoft.com/en-us/graph/api/resources/authenticationrequirementpolicy?view=graph-rest-beta
- S9 signInLocation, beta: https://learn.microsoft.com/en-us/graph/api/resources/signinlocation?view=graph-rest-beta
- S10 List signIns (permissions, event-type filter): https://learn.microsoft.com/en-us/graph/api/signin-list?view=graph-rest-beta
- S11 CA conditions: https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-conditional-access-conditions

## Key facts
- v1.0 `signIn` (S1) has only about 28 properties. Most fields useful for replay (`authenticationDetails`, `networkLocationDetails`, `signInEventTypes`, service-principal fields, `authenticationRequirement`, `userAgent`, `ipAddressFromResourceProvider`, `authenticationContextClassReferences`) are **beta only** (S2). Beta is unsupported for production (banner on S2).
- The log records what CA **decided** (per-policy `result`, matched rule keys), not a raw snapshot of the inputs CA saw (S4).
- `appliedConditionalAccessPolicies` is omitted unless the caller can read CA data: `Policy.Read.All` or `Policy.Read.ConditionalAccess`, or an admin role (S10).
- `GET /auditLogs/signIns` returns interactive sign-ins only unless `signInEventTypes` is filtered explicitly (S10).
- v1.0 `appliedConditionalAccessPolicy` (S3) lacks `conditionsSatisfied`, `conditionsNotSatisfied`, `includeRulesSatisfied`, `excludeRulesSatisfied`, `authenticationStrength`, `sessionControlsNotSatisfied` (beta only, S4).

## Table: CA input -> signIn field -> fidelity
Paths are on `signIn`. "beta" means not on v1.0 per S1 vs S2.

| CA input | signIn field path | Ver | Fidelity | Note |
|---|---|---|---|---|
| User (identity) | `userId`, `userPrincipalName`, `userDisplayName`; `userType` | v1.0; `userType` beta | exact | UPN lowercased; guests stored as true address, not `#EXT#` form (S1). `userType` is member/guest only (S2). |
| Group membership at sign-in | none. Only `appliedConditionalAccessPolicies[].includeRulesSatisfied`, e.g. `{"users":"Group"}` | beta | **absent** | Says a group rule matched, not which group nor the user's full set (S4). Historical membership is not retrievable from this log. |
| Directory roles of user | none (same `includeRulesSatisfied`) | beta | absent | UNVERIFIED which rule keys exist for roles; S4 gives only an example. |
| Target app / resource | `resourceId`, `resourceDisplayName`; `resourceServicePrincipalId`, `resourceTenantId`, `conditionalAccessAudiences` | v1.0 / beta | exact for resource; approximated for CA "cloud app" match | `appId`/`appDisplayName` is the **client** app, not the CA target (S1). `conditionalAccessAudiences` is the audience CA evaluated (S2). |
| User action / auth context | `authenticationContextClassReferences` | beta | exact (applied contexts) | S2. |
| Client app type | `clientAppUsed`; `authenticationProtocol`, `userAgent`, `incomingTokenType` | v1.0; rest beta | approximated | CA has 4 buckets: Browser, Mobile/desktop (modern), EAS, Other (S11). Log strings: `Browser`, `modern clients`, `Exchange ActiveSync`, `IMAP`, `MAPI`, `SMTP`, `POP`, `other clients` (S1). Browser vs mobile/desktop split is not 1:1 (UNVERIFIED mapping). |
| Device platform | `deviceDetail.operatingSystem` (OS name and version string); `userAgent` | v1.0; `userAgent` beta | approximated | CA derives platform from unverified user-agent data (S11). Log gives free text, not CA's 5-value enum (Android, iOS, Windows, macOS, Linux). No mapping table published (UNVERIFIED). |
| Device state: compliant | `deviceDetail.isCompliant` | v1.0 (UNVERIFIED parity, S5 is beta) | exact if device registered, else lossy | Browser, deviceId, displayName are "populated for devices registered in Microsoft Entra" (S5). Legacy auth passes no device state (S11). Example logs show `false` for unknown, so `false` is ambiguous (S10 examples). |
| Device state: joined / managed | `deviceDetail.trustType`, `isManaged`, `deviceId` | v1.0 (UNVERIFIED parity) | exact if registered, else ambiguous | `trustType` is free text (workplace, Entra-joined, domain-joined) (S5); empty string when unknown (S10). |
| Filter for devices (extension attributes, model, ...) | none | n/a | **absent** | Rule expression over device properties (S11). Log has only `deviceId`; attributes must be joined from the directory (current, not historical). |
| IP address | `ipAddress`; `ipAddressFromResourceProvider` | v1.0; second beta | exact (IP seen by Entra) | CA also evaluates IP seen by the resource provider; the field is "often null" (S2). Rule keys `ipAddressSeenByAzureAD` / `ipAddressSeenByResourceProvider` (S4). |
| Named location matched | `networkLocationDetails[].networkType` + `networkNames[]` | beta | approximated: names only | `networkType`: intranet, extranet, namedNetwork, trusted (S6). Gives names of matched networks, not location IDs or ranges. Name uniqueness UNVERIFIED. |
| Country / geo | `location.countryOrRegion`, `state`, `city`, `geoCoordinates` | v1.0 (UNVERIFIED parity) | approximated | Calculated from lat/long (S9). Agreement with CA country-location mapping UNVERIFIED. |
| Sign-in risk | `riskLevelDuringSignIn`, `riskEventTypes_v2`, `riskState`, `riskDetail`, `riskLevelAggregated` | v1.0 | exact value at sign-in, but lossy | `hidden` when not ID Protection P2 (S1). `riskState`/`riskDetail` can change after the fact (confirmSafe, dismiss methods, S1), so replay should use `riskLevelDuringSignIn`. Mutability of `riskLevelAggregated`: UNVERIFIED. |
| User risk | none | n/a | **absent** | `riskState`/`riskDetail` cover "user, sign-in, or risk event" ambiguously (S1). Rule key `userRisk` shows it was evaluated (S4). Source and retention of historical user risk: UNVERIFIED. |
| Insider risk, agent risk | none (`insiderRisk` rule key only) | beta | absent | S4, S11. |
| Auth methods satisfied | `authenticationDetails[]` (`authenticationMethod`, `succeeded`, `authenticationStepRequirement`, `authenticationStepResultDetail`); `authenticationMethodsUsed` | beta | exact per step | Values include `Previously satisfied` and `Satisfied by token` (S7): earlier-satisfied claims are visible but their origin method is not. `authenticationRequirement` "doesn't account for previously satisfied claims" (S2). |
| Auth-strength result | `appliedConditionalAccessPolicies[].authenticationStrength`; `authenticationRequirementPolicies[].requirementProvider = authenticationStrengths` | beta | approximated | Records the required strength object (S4) and that a strength required MFA (S8). No direct "strength satisfied" flag; infer from `authenticationDetails` plus the strength definition at that time (definition history UNVERIFIED). |
| Interactive vs non-interactive | `isInteractive` (v1.0); `signInEventTypes` (beta) | v1.0 / beta | exact | Non-interactive means the client used a token or code, user supplied no factor (S2). Default list returns interactive only (S10). |
| Service principal / managed identity | `signInEventTypes` (`servicePrincipal`, `managedIdentity`), `servicePrincipalId`, `servicePrincipalName`, `clientCredentialType`, `managedServiceIdentity`, `federatedCredentialId` | beta only | partial | None exist on v1.0 `signIn` (S1). No service-principal risk field (rule key `servicePrincipalRisk` only, S4). Whether another v1.0 resource covers these: UNVERIFIED (not fetched). |
| Time | `createdDateTime` | v1.0 | exact | UTC (S1). |
| Authentication flows | `authenticationProtocol` (e.g. `deviceCode`), `originalTransferMethod` | beta | exact-ish | S2; rule key `authenticationFlows` (S4). |
| Session controls outcome | `sessionLifetimePolicies`, `enforcedSessionControls`, `sessionControlsNotSatisfied` | beta | approximated | S2, S4. |
| CA outcome (oracle) | `conditionalAccessStatus`; `appliedConditionalAccessPolicies[].result`, `enforcedGrantControls`, `conditionsSatisfied/NotSatisfied` | v1.0 partial / beta | exact (ground truth) | `result` includes `reportOnly*`, `notEnoughInformation`, `notAppliedAllAppsExclusion` (S4). Use as expected outcome to validate a replay. |

## Replay fidelity by sign-in class
Replay = evaluate a policy set against recorded inputs and compare with the recorded outcome.

**Closest to exact (never fully exact):** interactive user sign-in, modern auth, Entra-registered/joined device, P2 risk data, beta fields read. Available: user, resource, IP, named-network names, device compliance/trust, risk at sign-in, MFA steps. Gaps remain even here: group membership, device-filter attributes, user risk, OS-to-platform mapping, location IDs.

**Approximate only:**
- Non-interactive user sign-ins: MFA often `Previously satisfied` (S7), so the decision depends on session state not in the log; also needs the explicit filter (S10).
- Browser on unregistered or unmanaged device: no device state; `isCompliant=false` cannot be told from "no signal" (S5, S11).
- Legacy auth (other clients, EAS): no device state passed to CA (S11); only block-style policies are meaningful.
- Tenants without ID Protection P2: risk is `hidden` (S1); risk-based policies cannot be replayed.
- Guest / cross-tenant: `crossTenantAccessType`, `homeTenantId` exist (beta), but home-tenant MFA/device trust handling is not recorded (UNVERIFIED).
- Service-principal and managed-identity sign-ins: beta only, thin context (S1, S4).
- Failed primary auth: not evaluated by CA; reported as `singleFactorAuthentication` (S2).

**Needs a directory join at replay time (current state, so "as of replay"):** group/role membership, device attributes, named-location definitions, strength definitions, user risk.

## PII and sensitive fields
| Field | Why |
|---|---|
| `userPrincipalName`, `userDisplayName`, `userId`, `signInIdentifier` | direct identity; `signInIdentifier` may be a phone number or proxy address (`signInIdentifierType`) |
| `ipAddress`, `ipAddressFromResourceProvider`, `globalSecureAccessIpAddress`, `autonomousSystemNumber` | IP is personal data |
| `location.city/state/countryOrRegion/geoCoordinates` | geolocation |
| `deviceDetail.displayName`, `deviceId`, `browser`, `operatingSystem`; `userAgent` | device name is often hostname-style (S10 example); fingerprintable |
| `authenticationDetails[].authenticationMethodDetail` | documented to hold phone number and device name (S7) |
| `authenticationAppDeviceDetails`, `authenticationProcessingDetails` | device, app, server names; S10 example includes OAuth scope info |
| `correlationId`, `sessionId`, `uniqueTokenIdentifier`, `originalRequestId`, `id` | linkable identifiers; `uniqueTokenIdentifier` tracks tokens (S2) |
| `homeTenantId`, `homeTenantName`, `resourceTenantId`, `appOwnerTenantId` | organisation identifiers |
| `servicePrincipalCredentialThumbprint`, `servicePrincipalCredentialKeyId`, `managedServiceIdentity.associatedResourceId`, `azureResourceId` | credential metadata and Azure resource paths: not secrets, but sensitive; vendor input is untrusted, never log |

Design implication: snapshot a minimised projection (pseudonymised user key, IP reduced to matched network name and ASN, no device name) for the engine; keep raw values in the platform only.

## UNVERIFIED summary
1. v1.0 `deviceDetail` / `signInLocation` parity with beta (only beta pages fetched).
2. Mapping of `clientAppUsed` strings to CA client buckets; OS string to platform enum.
3. Whether `riskLevelAggregated` / `riskState` change after sign-in; source and retention of user-risk history.
4. Vocabulary of `includeRulesSatisfied` keys (roles, guests); S4 shows only an example.
5. Authentication-strength definition history; existence of a v1.0 service-principal sign-in resource.
6. Cross-tenant (guest) trust behaviour in logs; log retention periods (link only, page not fetched).
7. Country-location GeoIP agreement between log and CA; network-name uniqueness.
