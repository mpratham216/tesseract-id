# Graph read surface for the M1 snapshot (TES-70)

Researched 2026-12-02 from Microsoft Learn / Graph reference only. No tenant data, no secrets.
All endpoints below exist in **v1.0** (each reference page was read on the v1.0 moniker). "App perm" is the
least-privileged READ-ONLY *application* permission the page lists. Anything not read on a primary page is **UNVERIFIED**.

## Table

| Entity | Endpoint (v1.0) | App perm (least privileged, read) | Paging / `$top` | Delta | Source |
|---|---|---|---|---|---|
| CA policies | `GET /identity/conditionalAccess/policies` | `Policy.Read.All` (no lower option) | `$top`, `$skip` supported; default/max size UNVERIFIED | No (not in delta list) | [list policies](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-list-policies?view=graph-rest-1.0) |
| Named locations | `GET /identity/conditionalAccess/namedLocations` (`ipNamedLocation`, `countryNamedLocation`; `$filter=isof(...)`) | `Policy.Read.All` | `$top`, `$skip`; sizes UNVERIFIED | No | [list namedLocations](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-list-namedlocations?view=graph-rest-1.0) |
| Auth strengths | `GET /policies/authenticationStrengthPolicies` (built-in + custom) | `Policy.Read.AuthenticationMethod` (`Policy.Read.All` also works) | Only `$filter` on `policyType`/`policyName`; no `$top` documented | No | [list authStrength](https://learn.microsoft.com/en-us/graph/api/authenticationstrengthroot-list-policies?view=graph-rest-1.0) |
| Auth-methods policy | `GET /policies/authenticationMethodsPolicy` (singleton, embeds `authenticationMethodConfigurations`) | `Policy.Read.AuthenticationMethod` | Single object; no query params | No | [get authMethodsPolicy](https://learn.microsoft.com/en-us/graph/api/authenticationmethodspolicy-get?view=graph-rest-1.0) |
| Domains | `GET /domains` | `Domain.Read.All` (from memory, page not fetched: UNVERIFIED) | UNVERIFIED | No (not in delta list) | [delta overview list](https://learn.microsoft.com/en-us/graph/delta-query-overview#supported-resources) |
| Federation (`federatedIdpMfaBehavior`) | `GET /domains/{id}/federationConfiguration` (one `internalDomainFederation`; 404 if none) | `Domain-InternalFederation.Read.All` | One object; no query params | No | [list federationConfig](https://learn.microsoft.com/en-us/graph/api/domain-list-federationconfiguration?view=graph-rest-1.0), [resource](https://learn.microsoft.com/en-us/graph/api/resources/internaldomainfederation?view=graph-rest-1.0) |
| Users | `GET /users` | `User.Read.All` | Default 100; `$top` up to 999 (UNVERIFIED for users, the 999 is confirmed only for group members); `$select=signInActivity` caps `$top` at 500 and needs P1/P2 + `AuditLog.Read.All` | Yes, `GET /users/delta` (v1.0) | [list users](https://learn.microsoft.com/en-us/graph/api/user-list?view=graph-rest-1.0), [user delta](https://learn.microsoft.com/en-us/graph/api/user-delta?view=graph-rest-1.0), [paging](https://learn.microsoft.com/en-us/graph/paging) |
| Groups | `GET /groups` | `Group.Read.All` works; page text shows an odd least-privileged cell (`Group-NestingSupport.ReadWrite.All`), so the true minimum is UNVERIFIED | Max `$top` UNVERIFIED | Yes, `GET /groups/delta` (v1.0) | [list groups](https://learn.microsoft.com/en-us/graph/api/group-list?view=graph-rest-1.0), [group delta](https://learn.microsoft.com/en-us/graph/api/group-delta?view=graph-rest-1.0) |
| Group memberships | `GET /groups/{id}/members` (direct, not transitive); `transitiveMembers` also exists (RU cost 5) | `GroupMember.ReadBasic.All` (limited fields for non-readable types); `GroupMember.Read.All` for full | Default 100, max 999 | Via `groups/delta?$select=members` (`members@delta`, ids only) | [list members](https://learn.microsoft.com/en-us/graph/api/group-list-members?view=graph-rest-1.0), [group delta](https://learn.microsoft.com/en-us/graph/api/group-delta?view=graph-rest-1.0) |
| Role assignments | `GET /roleManagement/directory/roleAssignments` (`$filter` on `principalId`, `roleDefinitionId`; `$expand=principal`) | `RoleManagement.Read.Directory` | Sizes UNVERIFIED. `directoryRole` (legacy) does not page | No for `roleAssignments`; `directoryRole` delta exists | [list roleAssignments](https://learn.microsoft.com/en-us/graph/api/rbacapplication-list-roleassignments?view=graph-rest-1.0) |
| Devices (Entra) | `GET /devices` | `Device.Read.All` | `$top` supported; max UNVERIFIED | Yes, `GET /devices/delta` (v1.0) | [list devices](https://learn.microsoft.com/en-us/graph/api/device-list?view=graph-rest-1.0), [device delta](https://learn.microsoft.com/en-us/graph/api/device-delta?view=graph-rest-1.0) |
| Sign-ins | `GET /auditLogs/signIns` | `AuditLog.Read.All`; plus `Policy.Read.All` (or `Policy.Read.ConditionalAccess`) to get `appliedConditionalAccessPolicies` | Default and max 1,000; newest first; `$skiptoken` | No (not in delta list) | [list signIns](https://learn.microsoft.com/en-us/graph/api/signin-list?view=graph-rest-1.0) |

Intune `managedDevice` (devices as Intune sees them) was not in the asked scope list beyond "devices"; its endpoint and
permission (`DeviceManagementManagedDevices.Read.All`) are UNVERIFIED here (page not read).

## Throttling (all from [throttling-limits](https://learn.microsoft.com/en-us/graph/throttling-limits))

Global: 130,000 requests / 10 s per app across tenants. Page was read only to character 100,000 of 133,255; later
sections (some Intune and others) are UNVERIFIED. Limits "are subject to change".

| Area | Limit |
|---|---|
| CA policies, named locations (`conditionalAccessPolicy`, `namedLocation`, ...) | **1 request / second per tenant for all apps**. 429s carry no `Retry-After` header. Tightest limit in M1. |
| Users, groups, devices, directoryRole, org (identity and access service) | Token bucket in resource units (RU): per app+tenant 3,500 (<50 users) / 5,000 (50-500) / 8,000 (>500) RU per 10 s; per app 150,000 RU per 20 s. `GET users` = 2 RU, `groups/{id}/members` = 3, `transitiveMembers` = 5, unlisted GET = 1. `$select` -1, `$expand` +1, `$top`<20 -1. |
| Sign-in and audit logs (`signIn`, `directoryAudit`, `signInActivity`) | 5 requests / 10 s per app per tenant (122 / 10 s per app all tenants). `signInActivity` GET: 10 / minute. |
| Identity providers | 300 / min per tenant, 200 / min per app per tenant (not obviously in M1 scope). |
| Auth methods policy, auth strengths, federation, domains, role assignments | Not listed in the part of the page read: UNVERIFIED which bucket applies. |
| Headers | `x-ms-throttle-limit-percentage` (above 0.8), `x-ms-throttle-scope`, `x-ms-throttle-information`; request header `x-ms-throttle-priority` (low/normal/high). |

## Delta query facts ([delta-query-overview](https://learn.microsoft.com/en-us/graph/delta-query-overview))

- Delta is supported for user, group, device, directoryRole, directoryObject, application, servicePrincipal, administrativeUnit, oAuth2PermissionGrant, and others. The page lists **none** of the CA / policy / signIns / domains / roleAssignments resources.
- Directory-object delta tokens are valid **7 days**; after that, full sync. A `410 Gone` means restart full sync. Replays and delays are possible.
- On users and groups, `$top`, `$expand`, `$orderby` are not supported in delta; `$filter` only by object id (max 50 ids).
- `$deltatoken=latest` gives a "sync from now" link with no data.
- `signInActivity` and `licenseAssignmentStates` changes are not tracked by user delta.
- Not supported in External ID external tenants or B2C.

## Sign-ins detail

- **Retention** ([data retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention)): sign-ins 7 days on Free, **30 days on P1 and on P2** (no difference between P1 and P2). Risky sign-ins: 7 / 30 / 90 days (Free / P1 / P2). Going to Premium is not retroactive. Longer retention needs export (storage account, Azure Monitor).
- **Latency** ([log latency](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-log-latency)): the page gives **no numeric SLA for sign-in log ingestion**. It states: up to 24 h for `signInActivity` (last sign-in), up to 3 days to reach a Log Analytics workspace, about 24 h after a P1/P2 upgrade or a new SIEM/storage setup. A typical "minutes" figure appears only in Q&A threads (not primary): UNVERIFIED. Design for eventual consistency.
- **Filters** ([list signIns](https://learn.microsoft.com/en-us/graph/api/signin-list?view=graph-rest-1.0)): endpoint supports `$top`, `$skiptoken`, `$filter` (no `$skip`, `$orderby`, `$select` listed). Docs advise always filtering by `createdDateTime` range to avoid timeouts; examples use `createdDateTime ge/le` and `startsWith(appDisplayName, ...)`. Full list of filterable properties is on the signIn resource page, not read: UNVERIFIED. The applied-policy `id` is documented as supporting `$filter` (`eq`) ([resource](https://learn.microsoft.com/en-us/graph/api/resources/appliedconditionalaccesspolicy?view=graph-rest-1.0)); the exact filter syntax (for example an `any()` lambda) is UNVERIFIED.
- **appliedConditionalAccessPolicies**: each item has `id`, `displayName`, `enforcedGrantControls`, `enforcedSessionControls`, `result`. Results: `success`, `failure`, `notApplied`, `notEnabled`, `unknown`, plus `reportOnlySuccess/Failure/NotApplied/Interrupted` (the report-only values need header `Prefer: include-unknown-enum-members`). The property is **omitted** if the app lacks `Policy.Read.All` / `Policy.Read.ConditionalAccess` / `Policy.ReadWrite.ConditionalAccess`, even with `AuditLog.Read.All`. Sign-in log lists only interactive-style sign-ins plus successful federated ones per the page text; non-interactive coverage in this endpoint is UNVERIFIED.

## Notes for the snapshot design

1. Minimal M1 app-permission set from this table: `Policy.Read.All`, `Policy.Read.AuthenticationMethod` (covered by `Policy.Read.All`), `Domain-InternalFederation.Read.All`, `User.Read.All`, `Group.Read.All` (or `GroupMember.Read.All`), `RoleManagement.Read.Directory`, `Device.Read.All`, `AuditLog.Read.All`, plus `Domain.Read.All` (UNVERIFIED). All are read-only; none of the pages shows a lower-privileged read option than listed.
2. CA policies and named locations share a 1 req/s per-tenant limit with Identity Protection resources: serialize those calls and do not paginate in parallel.
3. Only users, groups (with `members`), and devices have v1.0 delta; every policy entity needs a full re-read per snapshot (it is a small set), so snapshot diffing for those is done client-side.
4. `GET /groups/{id}/members` in v1.0 does not list service principals (known issue noted on the page); use `groups/{id}?$expand=members` or beta as a workaround.
5. Page-size defaults and maxima differ per API, and some APIs ignore or error on an oversized `$top`: always follow `@odata.nextLink`, and on retry reuse the token from the last successful (non-retry) response ([paging](https://learn.microsoft.com/en-us/graph/paging)).
6. Retention (30 days) and no latency SLA mean sign-in evidence is a rolling window; persist what Tesseract needs as evidence at snapshot time.
