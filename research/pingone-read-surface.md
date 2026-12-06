# PingOne Platform read surface for a read-only worker app (TES-79)

Date: 2026-12-06. Method: Ping's first-party API docs, read as Markdown renderings.
`apidocs.pingidentity.com/pingone/...` now returns a 301 to `developer.pingidentity.com/pingone-api/...` (Ping's own domain), so every URL below is on `developer.pingidentity.com`, abbreviated `DEV =` `https://developer.pingidentity.com/pingone-api`. `docs.pingidentity.com` is cited where used. No tenant was called; nothing here comes from a live response. Items not confirmed are marked **UNVERIFIED**.

## 0. Findings that change the design

1. **Secrets are readable through read-only-looking roles.** `Configuration Read-Only Admin` lists "Read application secret" (permission `applications:read:secret`, marked sensitive). Gateway reads show a RADIUS `defaultSharedSecret` in plaintext in the doc example; DaVinci application reads return `apiKey.value` and `oauth.clientSecret` in plaintext in the doc example. The snapshot connector must drop these fields before anything is stored or logged (CLAUDE.md "No secrets", ADR-0008). Never call `/davinciApplications` or the secret endpoints; use `/flowPolicies` for the app link.
2. **The built-in read-only roles do not cover everything in one role.** Policies sit in Configuration Read-Only, users and group memberships in Identity Data Read-Only, DaVinci flows in DaVinci Read-Only. A snapshot worker needs all three assigned (section 3).
3. **DaVinci replaces sign-on policy per app, not both at once** (section 5).
4. Role assignments for a worker app are inherited from its creator by default; turn that off with `assignActorRoles: false` (section 2).

## 1. Endpoints

All paths are under the regional API host (section 2). `{envID}` is the environment UUID. All require `Authorization: Bearer <worker token>`.

| Resource | Method and path | Permission | List params documented | Source |
|---|---|---|---|---|
| Environments | `GET /v1/environments` (one: `/v1/environments/{id}`) | `orgmgt:read:environment` | `filter` (SCIM; `sw`,`co` on `name`; `eq` on `id`,`envId`,`orgId`,`organization.id`,`pingoneAccountId`,`license.id`,`status`; `and`), `limit`, `order` (`name` or `created` only), `cursor` | DEV/platform/environments/index.md |
| Populations | `GET /v1/environments/{envID}/populations` | `dir:read:population` | `limit` 1-1000, `filter` (attribute list not given); `cursor` not mentioned on this page | DEV/platform/populations/index.md |
| Users | `GET /v1/environments/{envID}/users` | `dir:read:user` | `limit` 1-200, `filter` (SCIM; e.g. `username`, `email`, `enabled`, `externalId`, `population.id`, `updatedAt` with per-attribute operators), `expand=populations`, `order`; `count` may be inaccurate for bounded `updatedAt` filters | DEV/platform/users/users-1/read-all-users.md |
| Groups | `GET /v1/environments/{envID}/groups` (one: `/groups/{groupID}`, `include=totalMemberCounts`) | `dir:read:group` | `limit` 1-1000, `filter` (`name`,`externalId`: `eq`,`sw`,`and`,`or`; `displayName`: `eq`,`sw`; `id`,`population.id`,`sourceId`: `eq`), `expand=group` | DEV/platform/groups/index.md |
| Nested groups | `GET /groups/{groupID}/memberOfGroups` | not stated on page | `limit` 1-1000, `expand` | DEV/platform/groups/index.md |
| Groups of a user | `GET /users/{userID}/memberOfGroups` (also `?include=memberOfGroupIDs` or `memberOfGroupNames` on `GET /users/{userID}`) | `dir:read:groupMembership` | `limit` 1-1000, `expand=group` | DEV/platform/groups/index.md ; DEV/platform/users/group-membership/index.md |
| Users in a group | exists ("Read All Users in a Group") but **path UNVERIFIED** (not shown on the pages read) | `dir:read:groupMembership` (page-level) | UNVERIFIED | DEV/platform/groups/index.md |
| Applications | `GET /v1/environments/{envID}/applications` | `applications:read:application` | none documented | DEV/platform/applications/applications-1/read-all-applications.md |
| App sign-on policy assignments | `GET /v1/environments/{envID}/applications/{appID}/signOnPolicyAssignments` | `applications:read:signOnPolicyAssignment` | none documented. Fields: `id`, `application.id`, `environment.id`, `signOnPolicy.id`, `priority` (lower evaluates first) | DEV/platform/applications/application-sign-on-policy-assignments/read-all-sop-assignments.md ; .../index.md |
| App flow policy assignments (DaVinci) | `GET /v1/environments/{envID}/applications/{appID}/flowPolicyAssignments` | `applications:read:flowPolicyAssignment` | none documented. Fields: `id`, `application.id`, `environment.id`, `flowPolicy.id`, `priority` | DEV/platform/applications/application-flow-policy-assignments/read-all-flow-policy-assignments.md |
| Sign-on policies | `GET /v1/environments/{envID}/signOnPolicies` | `authn:read:signOnPolicy` | none documented. Fields: `id`, `name`, `description`, `default` (true marks the policy used by apps with no assignment), `environment.id`, `_links.actions` | DEV/platform/sign-on-policies/sign-on-policies-1/read-all-sign-on-policies.md ; .../index.md |
| Sign-on policy actions | `GET /v1/environments/{envID}/signOnPolicies/{policyID}/actions` | `authn:read:signOnPolicy` | none documented. Fields: `id`, `type`, `condition`, `priority`, `signOnPolicy.id`, plus type-specific blocks | DEV/platform/sign-on-policies/sign-on-policy-actions/read-all-sign-on-policy-actions.md |
| MFA (device authentication) policies | `GET /v1/environments/{envID}/deviceAuthenticationPolicies` | `mfa:read:deviceAuthenticationPolicy` | none documented. Fields incl. `default`, `forSignOnPolicy`, `authentication.deviceSelection`, per-method blocks (`sms`,`email`,`voice`,`whatsApp`,`mobile`,`totp`,`fido2`,`oathToken`,`securityKey`,`platform`,`pingIdDesktopGen2`), `rememberMe.web`, `newDeviceNotification` | DEV/mfa/device-authentication-policy/read-device-authentication-policies.md |
| DaVinci flow policies | `GET /v1/environments/{envID}/flowPolicies` | `flowPolicies:read:flowPolicy` | none documented. Fields: `id`, `name`, `enabled`, `application.id`, `application.name` | DEV/platform/flow-policies/read-all-flow-policies.md |
| DaVinci flows | `GET /v1/environments/{envID}/flows` (one: `/flows/{flowID}`) | `davinci:read:dvFlows` | `attributes=name,id,enabled` (top-level properties to keep) | DEV/davinci/davinci-admin-apis/admin-flows/read-flows.md ; .../read-one-flow.md |
| DaVinci flow versions | `GET /v1/environments/{envID}/flows/{flowID}/versions/{versionID}` | `davinci:read:flowVersions` | n/a | DEV/davinci/davinci-admin-apis/admin-flow-versions/read-one-flow-version.md |
| Gateways | `GET /v1/environments/{envID}/gateways` | `gateways:read:gateway` | none documented. Types LDAP and RADIUS. Beware secrets (section 0) | DEV/platform/gateway-management/gateways/read-all-gateways.md |
| Audit activities | `GET` (and `POST`, same filter) `/v1/environments/{envID}/activities` | `audit_reporting:read:activity` | required filter: `recordedat` range (`gt`/`ge`, `lt`/`le`, ISO 8601); optional `eq` on `correlationid`, `actors.user.id`, `actors.client.id`, `action.type`, `resources.id`, `resources.type`, etc.; `limit` > 0 (max not stated); Base64 `cursor`; ordering not documented; retention not stated | DEV/platform/audit-activities/index.md |

### Sign-on policy actions and conditions

Action `type` values listed: `LOGIN`, `MULTI_FACTOR_AUTHENTICATION`, `IDENTIFIER_FIRST`, `PROGRESSIVE_PROFILING`, `PROGRESSIVE_PROFILING_FORM`, `IDENTITY_PROVIDER`, `AGREEMENT`, `PINGID_AUTHENTICATION` (source: DEV/platform/sign-on-policies/sign-on-policy-actions/index.md). The same page mentions `PINGID_WINLOGIN_PASSWORDLESS_AUTHENTICATION` only in an error table: treat that type as **UNVERIFIED**.

Condition grammar on the same page: logical `and`, `or`, `not`; data rules `value`, `equals`, `greater`, `contains`, `ipRange` (CIDR list), `secondsSince`. Variables: `${session.lastSignOn.withAuthenticator.pwd.at}`, `${session.lastSignOn.withAuthenticator.mfa.at}`, `${flow.request.http.remoteIp}`, `${user.*}` (e.g. `${user.population.id}`, `${user.name.firstName}`), `${conditions.geovelocity}`, `${conditions.ipRisk}` (needs `minScore`, `maxScore`), `${conditions.anonymousNetwork}`. The IP-risk conditions need a PingOne Protect license. Whether this list is exhaustive for the evaluator is **UNVERIFIED**; the examples on the read-all page show `secondsSince`/`greater`, `anonymousNetwork`/`valid` and `not`/`ipRange`/`contains`.

Engineering note: the read-all docs show no `limit`, `filter` or `cursor` on sign-on policies, applications, actions, MFA policies or gateways. The generic rule (section 4) is to follow `_links.next` if present. Whether those endpoints ever return a `next` link is **UNVERIFIED**; the connector should loop until `_links.next` is absent rather than assume one page.

## 2. Regions and tokens

**Hosts.** Pattern `https://api.pingone.{tld}` and `https://auth.pingone.{tld}` (source: DEV/foundations/conventions/pingone-api-requests.md):

| Region | tld | API host | Auth host |
|---|---|---|---|
| North America (excl. Canada), default | `com` | `api.pingone.com` | `auth.pingone.com` |
| Canada | `ca` | `api.pingone.ca` | `auth.pingone.ca` |
| European Union | `eu` | `api.pingone.eu` | `auth.pingone.eu` |
| Australia | `com.au` | `api.pingone.com.au` | `auth.pingone.com.au` |
| Singapore | `sg` | `api.pingone.sg` | `auth.pingone.sg` |
| Asia-Pacific | `asia` | `api.pingone.asia` | `auth.pingone.asia` |

The DaVinci admin page confirms the same six API hosts (DEV/davinci/davinci-admin-apis/index.md). Other regions or sovereign clouds: **UNVERIFIED** (none listed in the sources read). The region is a property of the customer tenant, so the connector must take the tld as config and allow-list these six hosts.

**Token.** Source: DEV/foundations/authentication-concepts/authorization-and-authentication-by-application-type/worker-applications.html.
- `POST https://auth.pingone.{tld}/{envID}/as/token`, `Content-Type: application/x-www-form-urlencoded`, `grant_type=client_credentials`. `{envID}` is the environment that holds the worker app. The doc sample sends `client_id` and `client_secret` in the body. A search summary says the developer guide uses Basic auth; that was **not confirmed** on a page I read.
- Token endpoint auth methods: `CLIENT_SECRET_POST`, `CLIENT_SECRET_BASIC`, `CLIENT_SECRET_JWT`, `PRIVATE_KEY_JWT` (RS256/RS384/RS512; needs a `jwks` or an https `jwksUrl` on the app) and `NONE` (source: https://docs.pingidentity.com/pingone/applications/p1_token_endpoint_authentication_methods.html). The worker app editor offers the same options (https://docs.pingidentity.com/pingone/applications/p1_edit_application_worker.html). So `private_key_jwt` is supported for worker apps; the exact `client_assertion` request shape for the token call was not read here (**UNVERIFIED**; search result points at DEV/auth/auth-config-options/create-a-private-key-jwt-property-jwt.html).
- A worker token carries no scopes; "the application's role assignments are used." Access tokens live 60 minutes by default (DEV/foundations/authentication-concepts/access-tokens-and-id-tokens/index.md). Tokens are RS256 JWTs.
- Worker apps "have no roles by default" when created in the console, and you cannot assign roles you lack (docs.pingidentity.com worker page above). Via API, the app inherits its creator's role assignments unless `assignActorRoles=false`, which Ping recommends (DEV/platform/applications/applications-1/create-application-oidc-protocol---worker-app.md). The create example uses `grantTypes: CLIENT_CREDENTIALS`.
- Role assignments "can be cross-environment" (DEV/foundations/pingone-roles-scopes-and-permissions/administrator-permissions-and-role-assignments.md). Ping advises one worker app per environment. Design implication: one worker per customer environment, with roles assigned at that environment's scope.

## 3. Roles

Built-in admin roles (source: DEV/platform/roles/predefined-roles/index.md): Organization Admin, Environment Admin, Identity Data Admin, DaVinci Admin, Custom Roles Admin, Application Owner, Identity Data Read-Only Admin, Configuration Read-Only Admin, DaVinci Read-Only Admin, Client Application Developer, Help Desk Admin, Advanced Help Desk Admin, PingOne Privilege Admin, PingOne Privilege Read-Only Admin, Promotion Admin, Authorize Gateway Policy Evaluator (plus three Advanced Identity Cloud roles). Read-only ones: Identity Data Read-Only, Configuration Read-Only, DaVinci Read-Only, PingOne Privilege Read-Only.

Permissions per role (display names, from DEV/platform/reference/roles-and-permissions-in-pingone/pingone-role-permissions.md; the page shows names, not identifiers):

| Need | Role that shows the permission |
|---|---|
| Sign-on policies, sign-on policy assignments, device authentication policies, MFA settings, applications, groups, populations, gateways, flow policies, audit | **Configuration Read-Only Admin**: "Read sign-on policy", "Read sign-on policy assignment", "Read device authentication policy", "Read MFA settings", "Read application", "Read application secret", "Read group", "Read population", "Read gateway", "Read flow policy", "Read audit report and event data" |
| Users, group membership, populations, groups, audit | **Identity Data Read-Only Admin**: "Read user", "Read group membership", "Read group", "Read population", "Read audit report and event data" (no sign-on, MFA or application read) |
| DaVinci flows, applications, connections, variables | **DaVinci Read-Only Admin**: "Read DaVinci flows", "Read DaVinci applications", "Read DaVinci connections", "Read DaVinci variables" (no audit) |

Answers:
- **Reads policies:** Configuration Read-Only Admin.
- **Reads audit activities:** Configuration Read-Only and Identity Data Read-Only (display name "Read audit report and event data"); the matching identifier is `audit_reporting:read:activity` per DEV/platform/audit-activities/index.md. Mapping that identifier to those two roles is by display name and is **UNVERIFIED** at identifier level.
- **Least privilege for a full snapshot:** assign the three read-only roles above to the worker app at environment scope. Whether "Read environments" (`orgmgt:read:environment`) is held by any read-only role is **UNVERIFIED**: the environments page says Environment Admin is required (DEV/platform/environments/index.md). For a single known `envID`, the connector can avoid `GET /v1/environments` and use `GET /v1/environments/{id}` (permission for that call **UNVERIFIED**).
- **Warning:** Configuration Read-Only includes "Read application secret", so the "read-only" role can read application client secrets. The platform must never request or persist them.
- **Custom role:** possible. A custom admin role is an environment-level set of permissions with `applicableTo` of ORGANIZATION, ENVIRONMENT, POPULATION, APPLICATION or GROUP, assignable to a user, group or worker app; creating one needs Custom Role Admin (DEV/platform/roles/custom-roles/index.md). A custom role would let us drop `applications:read:secret`. Caveat: "Custom admin roles aren't supported for PingOne DaVinci", so DaVinci reads still need the built-in DaVinci Read-Only Admin. The identifiers needed for a custom role are in `pingone-permissions-by-identifier`; the full table was not read (2.4 MB page), so which identifiers exist for each endpoint above is as quoted in section 1 and otherwise **UNVERIFIED**.
- Not shown on the pages read: whether a read-only role holds `applications:read:flowPolicyAssignment` or `authn:read:signOnPolicy` identifiers. Test with a real worker in a sandbox tenant before locking the role set.

## 4. Rate limits, pagination, response shape

**Response shape** (DEV/foundations/conventions/pingone-api-responses.md; DEV/platform/reference/paging-ordering-collections.md): HAL. Top-level `_links` (`self`, `next`, `prev`), `count` (total items), `size` (items on this page), and `_embedded.<collection>` (for example `_embedded.populations`, `_embedded.signOnPolicies`, `_embedded.users`). Several read-all pages show `size` but not `count` (flow policies, flow policy assignments).

**Pagination.** `limit` is service-defined if omitted (lesser of the service max and the collection size). Honored size may be smaller than requested, so use `size`, not the request. `cursor` is URL-safe and appears only inside `next`/`prev` links; clients follow `_links.next` with the same token. `order=attr` or `-attr` (descending), comma list for THEN BY. `filter` takes SCIM expressions; per-resource operators differ (section 1). "Not all management endpoints support paging and ordering." Audit activities use a Base64 cursor.

**Rate limits.** Per tenant, by rate limit group (DEV/platform/rate-limiting/base-rate-limits.md):
- `rlgConfigRpm` 600 requests/minute: `/environments/*/signOnPolicies`, `/applications`, `/deviceAuthenticationPolicies`, `/flowPolicies`, `/gateways`, DaVinci `/flows`.
- `rlgAuditRps` 10 requests/second: `/environments/*/activities`. The audit page also says `/activities` has a lower limit and recommends the Subscriptions API for high-throughput use.
- `rlgAnalyticsRpm` 600/minute (analytics endpoints, not needed).
- Users, groups, populations, environments, token endpoint, default group: the table is 800 KB and the parts read did not show them: **UNVERIFIED**. Higher limits are not available to Trial licenses.
- Over limit: HTTP 429 `REQUEST_LIMITED` with `Retry-After` in seconds (DEV/platform/rate-limiting/index.html). The error-codes page documents `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (seconds) in the 429 message (DEV/platform/reference/error-codes.html). Retry guidance: honour `Retry-After`, otherwise exponential backoff with jitter, and validate the header value (search summary of DEV/before-you-begin/retry-best-practices.html; page itself not read, so the exact wording is **UNVERIFIED**). Sub-codes `LIMIT_EXCEEDED` and `QUOTA_EXCEEDED` also map to 429.

## 5. DaVinci versus sign-on policies

- An application is bound to **either** PingOne authentication (sign-on) policies **or** DaVinci flow policies. With a DaVinci license, the Policies tab lets an admin pick one type, not both; switching means clearing the other type's assignments. The first flow policy in the list is applied; PingOne policies apply in list order. Applications with no assignment fall back to the environment's default sign-on policy. Sources: https://docs.pingidentity.com/pingone/applications/p1_edit_application_native.html and https://docs.pingidentity.com/pingone/applications/p1_edit_application_singlepage.html (cited through a search summary; the exact sentences were not re-read, **UNVERIFIED** at quote level). Assignment page: DEV/platform/applications/application-flow-policy-assignments/index.md states apps without flow policy assignments use the environment's default sign-on policy or a designated sign-on policy assignment.
- **How a reader tells which one an app uses:** the application resource has no field for either (DEV/platform/applications/applications-1/read-all-applications.md shows none; the full application page was only read to 100 KB, so a field elsewhere in the model is **UNVERIFIED**). Read both lists per app: `signOnPolicyAssignments` and `flowPolicyAssignments`. Non-empty flow policy assignments mean DaVinci; non-empty sign-on assignments mean PingOne policies; both empty means the environment default sign-on policy (`default: true`). Both non-empty is not expected per the console rule; the API enforcing this is **UNVERIFIED**, so the connector should flag it.
- `GET /flowPolicies` gives `application.id` for each flow policy, an alternative join key.
- **Flow policy to flow:** `/flowPolicies` documents no flow ID or trigger field. The link from a flow policy to its flows is **UNVERIFIED** from the read-all page; "Read one flow policy" was not read.
- **DaVinci flow definitions are readable**, from the DaVinci admin API on the same host as the platform API: `GET /v1/environments/{envID}/flows/{flowID}` returns `graphData` (nodes under `graphData.elements.nodes`), `connectors`, `currentVersion`, `publishedVersion`, `enabled`, timestamps; permission `davinci:read:dvFlows` (DEV/davinci/davinci-admin-apis/admin-flows/read-one-flow.md). Whether `edges`, `settings` and `inputSchema` are returned is **UNVERIFIED** (not in the example). The flow-version read example shows no `graphData`: **UNVERIFIED** whether versions can return it. Whether a DaVinci Read-Only role token is accepted on these calls is not stated on the endpoint pages; the role does list "Read DaVinci flows" (permissions page above).
- Consequence for the product: evaluating a DaVinci-governed app means interpreting `graphData`, which is a vendor-specific graph, not a policy grammar. Treat DaVinci-bound apps as **RISK / not evaluable** until a DaVinci evaluator exists.

## 6. UNVERIFIED list

1. Token request exact shape for `private_key_jwt` (client_assertion form); Basic-auth variant for `client_credentials`.
2. Rate limits for users, groups, populations, environments, token endpoint, and the default group.
3. Whether the three read-only roles together include every permission identifier in section 1; identifier-level role mapping (the page read shows display names). Specifically `orgmgt:read:environment`, `authn:read:signOnPolicy`, `applications:read:flowPolicyAssignment`.
4. Paging on endpoints with no documented `limit`/`cursor` (applications, policies, actions, MFA policies, gateways, assignments).
5. Path for "Read All Users in a Group".
6. Environments beyond the six regional tlds.
7. `PINGID_WINLOGIN_PASSWORDLESS_AUTHENTICATION` action type; whether the condition list is exhaustive.
8. DaVinci: flow policy to flow link; `edges`, `settings`, `inputSchema` in flow reads; graph data in versions; token/role acceptance on `/flows`.
9. Console wording on DaVinci vs sign-on exclusivity was taken from search summaries of docs.pingidentity.com pages; and whether the API enforces it.
10. Audit activity retention period, max page size, ordering.
11. The generic rule and Retry-After wording from the retry best-practices page (not read directly).

Sources index: DEV pages named per row above; docs.pingidentity.com pages: p1_token_endpoint_authentication_methods.html, p1_edit_application_worker.html, p1_edit_application_native.html, p1_edit_application_singlepage.html.
