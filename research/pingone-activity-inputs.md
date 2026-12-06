# PingOne audit activities vs sign-in evaluation inputs (TES-81)

Date: 2026-12-06. Method: primary sources only (Ping Identity's own API reference and product docs). Pages were fetched and read in full, not summarised from search snippets, unless stated.

Source hosts: `apidocs.pingidentity.com` now answers `301` to `https://developer.pingidentity.com/pingone-api/` (checked 2026-12-06), so the PingOne API reference cited below lives on `developer.pingidentity.com`. Product docs are on `docs.pingidentity.com`. Marking: **UNVERIFIED** = not confirmed by a primary source.

Short names used for URLs:

- **[AA]** https://developer.pingidentity.com/pingone-api/platform/audit-activities.html (data model, filtering, errors)
- **[AA-GET]** https://developer.pingidentity.com/pingone-api/platform/audit-activities/get-user-activities.html
- **[AA-POST]** https://developer.pingidentity.com/pingone-api/platform/audit-activities/get-user-activities-1.html
- **[AA-RESTORE]** https://developer.pingidentity.com/pingone-api/platform/audit-activities/post-restore-activities.html
- **[EVENTS]** https://developer.pingidentity.com/pingone-api/platform/reference/audit-reporting-events.html (per-event field tables; about 8 MB page)
- **[PAGING]** https://developer.pingidentity.com/pingone-api/platform/reference/paging-ordering-collections.html
- **[SUBS]** https://developer.pingidentity.com/pingone-api/platform/subscriptions-webhooks/index.html
- **[SUBS-CREATE]** https://developer.pingidentity.com/pingone-api/platform/subscriptions-webhooks/create-subscriptions.html
- **[SOP-ACTIONS]** https://developer.pingidentity.com/pingone-api/platform/sign-on-policies/sign-on-policy-actions/
- **[ROLES]** https://developer.pingidentity.com/pingone-api/platform/reference/roles-and-permissions-in-pingone/pingone-role-permissions.html
- **[REPORTING]** https://docs.pingidentity.com/pingone/monitoring/p1_reporting.html
- **[AUDITPARAMS]** https://docs.pingidentity.com/pingone/monitoring/p1_auditparameters.html
- **[WEBHOOKS-DOC]** https://docs.pingidentity.com/pingone/integrations/p1_webhooks.html

## Verdict (short)

PingOne audit activities do **not** carry enough to replay a sign-in against a policy snapshot and compare with PingOne's decision. They carry who (user id/name, population), which client, when, IP, user agent, a correlation id and a success/failure result. They do not document a sign-on policy id or name, the policy action (step) reached, the MFA method used, or the application's identity in a typed field. Geolocation is not a documented field. The documented `FLOW.*` events add `_embedded.intelligence.ip` and `_embedded.intelligence.lastSignOn`, but the reference gives no description for either and no sample payload (UNVERIFIED semantics). Risk level exists, but only on `RISK_EVALUATION.*` events, which exist only when PingOne Protect is used. Tesseract should treat activities as a partial oracle (outcome, timing, IP, risk level) and plan for a gap on policy and step. A real-tenant sample is needed to settle the UNVERIFIED items (see the end).

## 1. Reading audit activities

### 1.1 Endpoints

| Item | Fact | Source |
|---|---|---|
| Read all | `GET /v1/environments/{envID}/activities` | [AA-GET] |
| Read all (filter in body) | `POST /v1/environments/{envID}/activities`; body `filter` (required), `limit` (optional, default 100), `offset` (optional string, "next or current set of results"). Intended to keep sensitive or personal filter values out of the URL | [AA-POST] |
| Read one | `GET .../activities/{activityID}` (404 "No Audit Event Found" if absent) | [AA] errors table |
| Read activity resources | "Read Activity Resources" endpoint, used after a restore | [AA-RESTORE] |
| Restore from cold storage | `POST /v1/environments/{envID}/activityRestores` with `minTimestamp` and `maxTimestamp` (both required) | [AA-RESTORE], [AA] errors |
| Aggregate counts only | `GET .../userActivities` returns counts of successful/failed sign-ons and password resets (not events) | https://developer.pingidentity.com/pingone-api/platform/user-activities/read-user-activities.html |

### 1.2 Filters

From [AA] "Filtering data":

- The minimum filter must include a date range on `recordedat` (`gt`, `lt`, `ge`, `le`). Example from the doc: `filter=recordedat gt "2018-01-01T00:00:00Z" AND recordedat lt "2018-03-31T23:59:00Z"`.
- A filter "can also include any one of": population id, actor id (+ optional population), action type (+ optional population), resource id, resource type (+ optional population), or the `adminIdentityEvent` tag.
- `eq` is supported on: `correlationid`, `actors.user.id`, `actors.user.name`, `actors.client.id`, `action.type`, `resources.id`, `resources.type`, `resources.population.id`, `org.id`, `environment.id`.
- `and` is supported. `or` is supported on a **single attribute only**; multi-value OR works only for `action.type`, `resources.population.id` and `tags`. Cross-attribute OR is not supported (run one request per attribute and merge client-side).
- Not supported: `ne`, `co`, `ew`, `in`, `pr`, `sw`, `not`.
- Consequence: you can pull a window by time and one narrowing attribute, for example `action.type eq "FLOW.UPDATED"` or one `correlationid`. You cannot filter on application, IP or result server-side.

### 1.3 Paging and limits

- Cursor paging via `_links.next` (follow the link with the same token). Page size is `limit`; if omitted, "the lesser of the service-defined maximum page size or the number of items" ([PAGING]). The activities POST documents a default of 100 ([AA-POST]).
- The maximum `limit` for activities is **not stated**. The error text only says "The input limit '<limit>' is greater than the allowed maximum limit of <maxLimit>" ([AA] errors). UNVERIFIED (value).
- Rate limit: "The /activities endpoint has a lower rate limit than other endpoints, so should not be used for logins or other high-throughput processes. Instead, use Subscriptions API" ([AA]). The numeric rate is not given on that page. UNVERIFIED (value).
- Queries too wide can fail: HTTP 400 "Request cannot be served for the given filter. Narrow the time range and try again." ([AA] errors).
- The console report is limited to 14 days per query ([REPORTING]). Whether the API has the same 14-day window per request is not stated on the API pages. UNVERIFIED.

### 1.4 Role / permission

- Required permission for GET, POST and restore: `audit_reporting:read:activity` ([AA-GET], [AA-POST], [AA-RESTORE]). Missing it returns 403 ([AA] errors).
- A different permission, `audit_reporting:read:userActivity`, limits the actor to filters targeting only users or authorised populations; otherwise 401 ([AA] errors).
- Built-in roles whose Monitoring category lists "Read audit report and event data": Environment Admin, Identity Data Admin, Identity Data Read-Only Admin and Configuration Read-Only Admin ([ROLES]). The mapping of that wording to `audit_reporting:read:activity` is an inference. UNVERIFIED.
- Least privilege for Tesseract (recommendation, not from a source): a custom admin role holding only this permission, since the connector is read-only. Whether the custom-role permission picker offers `audit_reporting:read:activity` alone is UNVERIFIED.

### 1.5 Retention

From [REPORTING] (the page lists "three types of data"):

| Data | Retention |
|---|---|
| User events (user creation/deletion, authentications, updates, end-user activity) | 90 days |
| Admin console (configuration) events | 2 years |
| DaVinci administrative events | 90 days |

- Older data: [AUDITPARAMS] says data up to 14 days old is available immediately; older data must be requested (Audit page or API), takes "from 2 to 24 hours", max 14 days per request, one request pending at a time, requests cannot go back more than 2 years (730 days), and the retrieved data stays available for 14 days. The API form is `POST .../activityRestores` ([AA-RESTORE]: "initiate data retrieval from cold storage").
- Conflict inside Ping's docs: https://docs.pingidentity.com/pingone/getting_started_with_pingone/p1_logging_reporting_overview.html says DaVinci data is kept 30 days, while [REPORTING] says 90. Not relevant to sign-in replay but noted.
- To keep data longer, Ping says to "set up webhooks to stream the data to your own repository" ([REPORTING]).
- Implication: a replay corpus older than 90 days is not available for user (sign-in) events. Tesseract must store its own copy if it wants history.

### 1.6 Alternatives

- **Webhooks / subscriptions** (push): [WEBHOOKS-DOC] "Subscriptions are push-based ... to your monitoring system, such as Splunk, New Relic, and other ... SIEM systems". API facts ([SUBS], [SUBS-CREATE]): max 50 subscriptions per environment; filter by `filterOptions.includedActionTypes` (required), `includedApplications`, `includedPopulations`, `tags`; `format` is `ACTIVITY` (generic JSON), `SPLUNK` or `NEWRELIC`; payload formats `JSON_ARRAY`/`ND_JSON` (HTTPS) and `JSON_DOC`/`RFC_LOGLINE` (TCP); retries until HTTP 200, events are lost if the target is down more than 7 days; IPv4 only. Permission to create: `subscriptions:create:subscription`. This is the documented route for high-throughput sign-in capture.
- `filterOptions.ipAddressExposed` and `filterOptions.userAgentExposed` control whether the actor IP and User-Agent are present in the `source` section ([SUBS]). Replay needs the IP, so these must be true for Tesseract's feed. The default is not stated on the page. UNVERIFIED.
- [SUBS] says the subscription service "transmits messages about these events", but the subscription payload model is not shown there. Whether a webhook event equals an Activities API entry field for field is UNVERIFIED.
- SIEM export: Splunk/New Relic formats above ([SUBS]); a Splunk monitoring guide is referenced from [AUDITPARAMS]. No separate bulk-export API was found.

## 2. Authentication-related action types

The complete list of events is in [EVENTS] (554 `TYPE.ACTION` events found in one read). Event sections there give only attribute tables: **no sample payloads and no semantic notes**.

Common fields on every event (from [AA] data model and [EVENTS]): `id`, `recordedAt`, `createdAt`, `correlationId`, `internalCorrelation.sessionId`, `internalCorrelation.transactionId`, `externalCorrelation.sessionId/.transactionId` (from `X-Ping-External-*` request headers), `action.type`, `action.description`, `actors.user.{id,name,population.id,environment.id,href,type}`, `actors.client.{id,name,type,href,environment.id}`, `resources[]` (`type`, `id`, `name`, `href`, `environment.id`, `population.id`, `davinciId`), `result.{status,description,reason}`, `source.{ipAddress,userAgent}`, `tags`, `_embedded`. `result.status` is documented as "succeeded or failed" ([AA]); the sample on [AUDITPARAMS] shows `"status": "SUCCESS"`, so letter case and value set are inconsistent in the docs (UNVERIFIED which the live API returns).

| Action type | What the reference says | Extra fields beyond common |
|---|---|---|
| `FLOW.CREATED` "Flow Started", `FLOW.UPDATED` "Flow Updated", `FLOW.DELETED` "Flow Completed" | Names only | `_embedded.intelligence.ip`, `_embedded.intelligence.lastSignOn` (both: "Description ... was unavailable") |
| `FLOW_DEFINITION.*`, `FLOW_EXECUTION.CREATED/UPDATED`, `FLOW_POLICY_ASSIGNMENT.*` | Listed | not examined in detail |
| `AUTHENTICATION.CREATED/UPDATED` | Listed | `AUTHENTICATION.UPDATED` adds `_embedded.externalId`; `CREATED` has none beyond common |
| `USER.ACCESS_ALLOWED` / `USER.ACCESS_DENIED` | The sample on [AUDITPARAMS] shows client `PingOne Admin Console`, `result.description` "Passed role access control". The event-type description ("A user was allowed access in PingOne") came from a search excerpt of docs.pingidentity.com/r/en-us/pingone/pingone_event_types, which returned 404 on direct fetch | `resources.population.id`. Appears to be admin-console role access, not application sign-in. UNVERIFIED for end-user flows |
| `SESSION.CREATED/UPDATED/DELETED` | Listed | `resources.population.id` |
| `PASSWORD.CHECK_SUCCEEDED`, `PASSWORD.CHECK_FAILED`, `PASSWORD.CHECK_FAILED_USER_NOT_FOUND` | Listed | `resources.population.id` |
| `CIBA_AUTHENTICATION.SUCCEEDED/FAILED` | Listed | `_embedded.cibaAuthentication.{acr,amr,authReqId,client,decision,environment,session,user}` |
| `RISK_EVALUATION.CREATED/UPDATED` (also `STAGING_CREATED`) | Listed | `_embedded.riskEvaluation.{id,riskPolicySet,riskPolicySetTargets,result,event,details,...}`, `_embedded.riskEvent.{ip,userAgent,userId,username,userType,targetResourceId,targetResourceName,sessionId,completionStatus}`, `_embedded.riskResult.{level,value}`, `_embedded.riskDetails.<predictor>Level/Reason` (hundreds of predictor-named keys) |
| `ADAPTIVE_TRUST_POLICIES.EVALUATED` | Listed | `_embedded.adaptiveAccess.{decision,policies,request}` (no descriptions) |
| `SEEN_DEVICE.*`, `USER_SEEN_DEVICE.*` | Listed | `_embedded.seenDevice.{platform,osVersion,name,serialNumber,udid,...}` |
| `DEVICE.*` (MFA device lifecycle: ACTIVATED, LOCKED, BLOCKED, ...) | Listed | `_embedded.authenticator.*` on ACTIVATED |
| `SIGN_ON_POLICY_ASSIGNMENT.CREATED/UPDATED/DELETED` | Listed; these are **configuration** changes to the policy, not sign-in evaluations | common fields only |
| `DAVINCI_*` | Admin audit events of DaVinci, not sign-ins | n/a |

Not found in [EVENTS]: any event named for MFA challenge issued/passed, a sign-on policy evaluation, or a sign-on policy action reached. Searched for `SIGN_ON`, `MFA`, `LOGIN`, `FLOW`, `AUTHENT`, `SESSION`, `DEVICE`, `PASSWORD`. Only `MFA_SETTINGS.UPDATED` (config) and `DEVICE.*` (device lifecycle) matched the MFA prefix. The MFA method used in a sign-in is therefore not documented as recorded. Whether `FLOW.UPDATED` is emitted at each step with detail in `result.description` is UNVERIFIED.

## 3. Policy condition inputs vs activity fields

Condition inputs come from [SOP-ACTIONS] "Condition variables" and base data model.

| Input a sign-on policy condition needs | Condition variable ([SOP-ACTIONS]) | Activity field path | Status |
|---|---|---|---|
| Remote IP | `${flow.request.http.remoteIp}`, `conditions.ipRange` (CIDR list) | `source.ipAddress` (all events); `_embedded.intelligence.ip` (FLOW.*); `_embedded.riskEvent.ip` (RISK_EVALUATION.*) | Present. Must not be hidden via `ipAddressExposed=false` on webhooks. Which of the three is the one PingOne evaluated is UNVERIFIED |
| Geolocation / country | No plain geo variable; `${conditions.geovelocity}` (anomalous travel, via PingIntelligence) | No geo field in the common schema. A geo-related predictor may appear under `_embedded.riskDetails.*` (predictor-named keys) | MISSING in common schema. Tesseract would have to resolve its own geo-IP from `source.ipAddress`, which may differ from PingOne's. Geovelocity result: MISSING (UNVERIFIED in riskDetails) |
| IP reputation / anonymous network | `${conditions.ipRisk}` (minScore/maxScore), `${conditions.anonymousNetwork}` | Not as a field. Possibly in `_embedded.riskDetails.*Level/Reason` when Protect is used | MISSING (UNVERIFIED) |
| Last sign-on time | `${session.lastSignOn.withAuthenticator.pwd.at}`, `...mfa.at`; `conditions.secondsSince` | `_embedded.intelligence.lastSignOn` on FLOW.CREATED/UPDATED/DELETED | Present by name only, type String, "Description ... unavailable". Whether it is the password or the MFA time, a timestamp or an age, is UNVERIFIED. Per-authenticator split: MISSING |
| Risk level | Risk policy results (PingOne Protect); not a condition variable in [SOP-ACTIONS] | `_embedded.riskResult.level` (and `.value`) on `RISK_EVALUATION.*`; `_embedded.riskEvaluation.result` | Present only with Protect. Join to the sign-in by correlation id is UNVERIFIED |
| Application | Not a condition variable in [SOP-ACTIONS]; the policy is chosen per application via assignment | `actors.client.{id,name}` ("Name assigned to the client for PingOne sign-on"); possibly `resources[]` | The meaning of the actor client for a sign-in (application vs "PingOne Admin Console" in the sample) is UNVERIFIED. `filterOptions.includedApplications` exists on webhooks ([SUBS-CREATE]), implying application is known server-side |
| Population | `${user.population.id}` | `actors.user.population.id`; `resources.population.id`; filterable `resources.population.id eq` | Present |
| Other user attributes | `${user.*}` (string attributes) | No user attributes in activities | MISSING. Tesseract must read the user from the tenant (as of now, so values may have drifted) |
| Which policy / action applied | `signOnPolicy.id`, `type`, `priority` of assignments | No field | MISSING |

Note that `conditions.secondsSince` is described as "minutes" in the data model but is used as seconds in the example (`"greater": 50400`) on the same page ([SOP-ACTIONS]); the unit is unclear in Ping's own text.

## 4. Policy used, decision, and correlation

- **Policy used:** no sign-on policy id or name is documented on any authentication event ([EVENTS], [AA]). Only the configuration event `SIGN_ON_POLICY_ASSIGNMENT.*` references policy assignments. MISSING (UNVERIFIED that no embedded field exists in live payloads; the reference for FLOW.* shows only `_embedded.intelligence.*`).
- **Step / action reached (LOGIN, MULTI_FACTOR_AUTHENTICATION, ...):** not documented as a field. MISSING.
- **MFA asked or not, MFA method:** no documented field. Possible indirect signal from `DEVICE.*` or `FLOW.UPDATED` volume (a Tesseract inference, not from a source). MISSING.
- **Decision:** the only documented outcome field is `result.status` (`succeeded`/`failed`) with `result.description` and `result.reason`, per event ([AA]). `FLOW.DELETED` is titled "Flow Completed" ([EVENTS]), which suggests it is the end-of-sign-in event, but the doc does not say so. UNVERIFIED. For Protect, `_embedded.riskResult.level` and `ADAPTIVE_TRUST_POLICIES.EVALUATED._embedded.adaptiveAccess.decision` carry decisions with no field descriptions.
- **Correlation:** `correlationId` ("PingOne identifier (UUID) for multiple messages in a transaction"), `internalCorrelation.transactionId`, `internalCorrelation.sessionId`, and caller-supplied `externalCorrelation.*` ([AA]). Server-side filter: `correlationid eq` ([AA]); the console offers a Correlation ID filter ([AUDITPARAMS]). Whether one sign-in maps to one `correlationId` across FLOW, AUTHENTICATION, PASSWORD and RISK events is UNVERIFIED; the docs say only "multiple messages in a transaction".

## 5. PII and pseudonymisation

PII and sensitive fields found in the schema ([AA], [EVENTS]):

| Field | Why |
|---|---|
| `actors.user.name`, `resources.name` (user name when resource type is USER), `_embedded.riskEvent.username` | Username, a direct identifier |
| `actors.user.id`, `resources.id` (user), `_embedded.riskEvent.userId`, `actors.user.href` | Stable user identifiers |
| `source.ipAddress`, `_embedded.intelligence.ip`, `_embedded.riskEvent.ip` | IP address |
| `source.userAgent`, `_embedded.riskEvent.userAgent` | User agent (fingerprinting) |
| `_embedded.seenDevice.{serialNumber,udid,name}`, `_embedded.authenticator.{serialNumber,rawId,id}` | Device identifiers |
| `externalCorrelation.*`, `internalCorrelation.sessionId`, `_embedded.riskEvent.sessionId` | Session identifiers; caller-supplied header values can contain anything |
| `result.description` | Free text; may embed names (the sample in [AA-GET] has "Updated Application ... of type 'SERVICE'") |
| `_embedded.externalId` (AUTHENTICATION.UPDATED) | External identifier |

The docs state no PII classification themselves; the list above is Tesseract's reading of the schema (recommendation). Ping's controls: `ipAddressExposed` / `userAgentExposed` on webhooks, and POST reads that keep filter values (e.g. usernames) out of the URL ([AA-POST]).

Recommendation (not from a source), in line with CLAUDE.md "never log tokens or PII": at ingestion, replace user id, username, session and device ids with a keyed hash (HMAC with a per-tenant key held by the platform), and never write them to logs or fixtures. Evaluate IP against CIDRs and the geo-IP lookup at ingestion and store the derived result (in-range flag, country) plus a keyed hash or truncated prefix (IPv4 /24, IPv6 /48) rather than the raw address. Store only a normalised user-agent family. Drop `result.description` free text, or keep only a hash plus a reason-code classification. Use only synthetic activities in fixtures.

## 6. Synthetic example (shape only, not captured data)

```json
{
  "id": "00000000-0000-4000-8000-000000000001",
  "recordedAt": "2026-01-01T00:00:00.000Z",
  "correlationId": "00000000-0000-4000-8000-0000000000c1",
  "action": { "type": "FLOW.UPDATED", "description": "Flow Updated" },
  "actors": {
    "user": { "id": "00000000-0000-4000-8000-0000000000a1", "name": "synthetic.user",
              "population": { "id": "00000000-0000-4000-8000-0000000000b1" } },
    "client": { "id": "00000000-0000-4000-8000-0000000000d1", "name": "Synthetic App" }
  },
  "result": { "status": "succeeded" },
  "source": { "ipAddress": "192.0.2.10", "userAgent": "SyntheticAgent/1.0" },
  "_embedded": { "intelligence": { "ip": "192.0.2.10", "lastSignOn": "<format UNVERIFIED>" } }
}
```

Field names come from [EVENTS] and [AA]; values are invented and the `lastSignOn` format is not documented.

## 7. What this means for the replay idea

- Documented and usable: time, user id, population, client id/name, IP, user agent, correlation ids, per-event success/failure, risk level (Protect only).
- Missing for a faithful replay and diff: sign-on policy id, step reached, MFA method, geo, application as a typed field, user attributes at the time, PingIntelligence/Protect predictor results beyond `riskDetails`.
- Options for Tesseract (recommendations): compare only what is observable (outcome and, via risk events, level); snapshot the policy and user state at sign-in time ourselves; consider webhooks (push, with IP and user agent exposed) so the corpus is kept beyond 90 days.

## UNVERIFIED items, to settle with a real tenant sample

1. Maximum `limit` and the numeric rate limit for `/activities`.
2. Whether the API enforces the 14-day-per-request window that the console report states.
3. Semantics and format of `_embedded.intelligence.ip` and `.lastSignOn` on `FLOW.*`; whether `FLOW.DELETED` ends a sign-in.
4. Whether any sign-on policy id/name, step or MFA method appears in live `FLOW.*`/`AUTHENTICATION.*` payloads despite the reference listing none.
5. Whether `USER.ACCESS_ALLOWED/DENIED` is emitted for end-user application sign-in or only admin console access.
6. One `correlationId` per sign-in across event types.
7. Mapping of "Read audit report and event data" to `audit_reporting:read:activity`, and whether a custom role can hold only that permission.
8. `result.status` casing (`succeeded` vs `SUCCESS`).
9. Webhook payload equals Activities API entry; default of `ipAddressExposed` and `userAgentExposed`.
10. Whether geo or IP-reputation results appear under `_embedded.riskDetails.*`.
11. The event-type description for USER.ACCESS_ALLOWED was read from a search excerpt only (the pingone_event_types page returned 404 on direct fetch).
