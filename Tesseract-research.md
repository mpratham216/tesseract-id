# IAM Project Idea: Research & Recommendation
*Research date: 22 Nov 2026*

---

## TL;DR

**Build a vendor-neutral "change verifier" for the enterprise identity stack.** Project name: **Tesseract**.

> **Why the name:** in *Interstellar*, the tesseract is the place where Cooper sees every moment of a room at once and sends one precise signal that changes the outcome. That's what this product does: it sees every possible scenario of an identity change before it lands, then sends back one precise verdict.
> *Note:* "Tesseract" is also a well-known open-source OCR engine. Before any public launch, check trademark and domain availability; a full name such as *Tesseract Identity* may be needed.

Before *any* identity change goes live, Tesseract computes the consequences of that change across Okta / Entra / Ping, SailPoint / Saviynt, CyberArk / Delinea and AWS / Azure. The change can come from an admin, an IGA automation, Terraform, or one of the AI agents that now administer IAM. Tesseract answers:

- **Who gains and who loses** which *effective* access, and at what *authentication strength*?
- Does the change **break an invariant**? For example: "no contractor reaches prod admin without a PAM session + phishing-resistant MFA."
- Will it **lock anyone out** (break-glass, help desk)?
- Will it **break someone's real daily work**? This is checked against actual usage logs.

AI is used **only at the edges**: it reads vendor configs, turns English intent into checks, and explains results. The actual verdict comes from **deterministic logic (graph + SMT solver)**, so the AI is checked rather than trusted. The one-liner is **"AI proposes, math disposes."**

---

## 1. What the market looks like (late 2026)

**Consolidation is the main story.**
- Palo Alto closed CyberArk (Feb 2026) and CrowdStrike bought SGNL.
- ServiceNow bought Veza and Delinea bought StrongDM.
- Cisco bought Astrix, SailPoint bought Entro, Okta bought Permiso, and Cyera bought Oasis.
- Workday bought ConductorOne and 1Password bought Apono.

**AI-agent / NHI identity is saturated.** About half of all identity funding rounds since 2025 were agent/NHI pitches (49 of 99). Most of the independents in that space have already been acquired. Every incumbent shipped an "AI agents" product in 2026: Okta for AI Agents, Entra Agent ID, SailPoint Agentic Fabric, and CyberArk/Idira. **Don't enter here as a newcomer.**

**IAM admin itself is becoming agent-operated:**
- Okta and SailPoint ship MCP servers for their admin APIs.
- Microsoft's Conditional Access Optimization Agent drafts CA policies on its own.
- Veza "Access Agents", Linx "Autopilot" and Fabrix do autonomous remediation and revocation.

**Standards are still incomplete:**
- SSF/CAEP are final (Sept 2025).
- AuthZEN is close to final.
- IPSIE has **no final profiles yet**.
- Cross-vendor revocation is still "integration work rather than a protocol."

**Crowded categories (avoid):**
- Agent identity / NHI discovery.
- AI access reviews.
- AI entitlement descriptions. SailPoint already ships this, with a 98% median approval rate.
- Disconnected-app coverage (Orchid, Lumos, Cerby, Linx, Opti).
- Identity graphs / IVIP (Veza, Radiant Logic, AuthMind, Silverfort).
- ITDR.
- Identity backup/recovery (Rubrik, Semperis).

---

## 2. The unsolved problem

### The problem in one sentence
Enterprise identity is now changed by many actors (humans, IGA rules, Terraform, and since 2026 autonomous AI agents). But **each change is only ever checked inside the tool that makes it**, while its *consequences* spread across tools. No product on the market can tell you, before the change, what will actually happen end-to-end.

### Example
1. A SailPoint role change modifies an Okta group.
2. The Okta group drives an AWS IAM Identity Center permission set and a CyberArk safe membership.
3. Okta's authentication policy decides which MFA that new access requires.

No tool sees all four layers. Each vendor's "what-if" sees only its own:
- **Okta Access Testing Tool / Policy Simulation API:** Okta authentication policies only. Inputs are entered by hand.
- **Entra CA What-If:** documented to miss service dependencies (e.g. Teams → Exchange). Microsoft itself says CA effects are "difficult to predict."
- **SailPoint impact analysis:** role changes inside IIQ, plus SAP SoD what-if. Nothing downstream.
- **Veza** (now ServiceNow): can simulate provisioning inside its own graph. It does not model auth-policy logic (MFA strength, device, network, risk) or verify cross-vendor changes.
- **AWS Zelkova / Access Analyzer:** formal reasoning, but **AWS only**.
- **BloodHound OpenGraph:** attack-path reachability, not change-consequence verification.
- **Semperis / Rubrik:** undo *after* the damage. Semperis' auto-undo is AD-focused.
- **MCP gateways:** allow or deny by *tool name*. Even Okta's MCP scopes are too coarse: one scope covers both `add_user_to_group` and `delete_group`.

### Why this is a real pain (evidence)
1. **Least privilege fails because people fear breaking things.** Practitioners repeatedly say revoking access "feels riskier than granting it" and that teams "lack usage telemetry to prove which permissions are still needed." Unit 42 found 99% of cloud identities over-permissioned and 95% of granted permissions unused. A tool that can **prove a removal is safe** goes straight at that root cause.
2. **Identity changes cause outages.** CA lockouts are common enough that Microsoft's guidance is built around break-glass accounts. One tenant was locked out for over a week and needed Microsoft engineering to recover.
3. **The AI-agent approval bottleneck.** Agents make changes faster than humans can approve them, and the EU AI Act (Aug 2026) requires "effective human oversight." Okta's 2026 CISO survey found only 45% are confident they can authorize what individual agents do. Automated verification lets low-risk changes go through on their own and sends only the risky ones to a human, with a clear, plain-English diff.
4. **Forced migrations from consolidation.** Examples: CyberArk CIAM moving to Palo Alto, ForgeRock to Ping, IIQ to ISC, Okta ↔ Entra. Policy translation is **manual today**; Okta sign-on policies and Entra CA "do not map one to one." No one offers **proof that the migrated policy is equivalent**.

### Why nobody is doing it
- **Vendors won't model their competitors' semantics.** Okta won't faithfully model Entra CA, and vice versa. A **neutral third party** is structurally the only one that can.
- **Graph vendors model *state*, not *policy logic*.** "Who is in which group" is different from "who can reach app X with what MFA from which device, and what changes if I edit rule 3."
- **The trigger is new.** IAM admin became agent-operated in 2026, so "who verifies the AI admin?" is a question nobody had to answer before.
- **Feasibility is proven but unclaimed.** An open-source hobby project (`okta-policy-analyzer`, 0 stars, Sept 2026) already models Okta auth policies in Z3 SMT with a "formal diff as CI gate." That shows the technique works for one vendor, but nobody has made a cross-vendor product of it.

### Closest players checked (22 Nov 2026)

| Company | What they have | Does it do cross-vendor pre-change verification? | Risk to us |
|---|---|---|---|
| **CyberSolve** (Hexaware; IAM services firm) | "Power Tools": [Identity Beacon](https://www.cybersolve.com/identity-beacon/) (one correlated view across IGA, PAM and IdPs, with effective access and risk scores), [IdP Switch](https://www.cybersolve.com/idp-switch/) (automated Okta→Entra migration with a "validate and monitor" step), IDXP (AI app onboarding), StratoPAM (CyberArk PAS→Privilege Cloud), NeuroShield / NeuroID (agent governance, IAM task automation), IRiS (risk scores) | **No.** Identity Beacon only shows current access, and IdP Switch handles one vendor pair with no proof the result is equivalent. | **Medium.** The closest adjacent player: they could add simulation to Beacon or proofs to IdP Switch. As an SI they could also be a channel partner. |
| **Midships** (Ping/ForgeRock SI, Singapore/UK) | [Icebreaker](https://midships.io/icebreaker) (runtime checks on AI-agent actions: allow / needs approval / deny, patent pending), [Caravel](https://midships.io/caravel) (AI-led software delivery), Keycloak platform, Ping accelerators | **No.** Icebreaker gates agent actions in general but doesn't compute what an *identity config* change will do. | **Low–medium.** It overlaps with the AI-guardrail framing. As Ping specialists they're a good partner fit. |
| **ServiceNow + Veza** | Access Graph; simulates provisioning changes; ServiceNow Access Simulator; owns change management | Partly. Only within its own graph, and it doesn't model auth-policy logic (MFA strength, device, claims). | **High.** The biggest threat. |
| **SailPoint** | Policy Engine with impact simulation and blast radius; Access Risk Management what-if (SAP) | SailPoint-internal only | Medium |
| **Microsoft / Okta** | CA What-If + Live Preview + CA Optimization Agent; Okta Access Testing Tool + Policy Simulation API | Single vendor only | Medium. They'll improve in their own domain. We use their simulators as oracles. |
| **Oleria** | Drift monitoring of Okta / Entra settings (CA, sign-on policies) | Detects after the fact; no proofs | Low–medium |
| **Cayosoft / Semperis / Rubrik** | Change monitoring + rollback (mostly AD/Entra; Okta recovery) | After the fact | Low (complementary) |
| **SpecterOps BloodHound** | OpenGraph attack paths across AD, Entra, Okta, GitHub, AWS | Shows how an attacker could move; doesn't model policy logic or verify changes | Low (complementary) |
| **Strata (Maverics)** | Multi-IdP orchestration, failover | Runtime orchestration, not verification | Low |
| **Linx, Fabrix, Veza Access Agents** | Autonomous remediation and revocation | No. They are *change sources* that Tesseract would verify. | Partners / customers of the proxy |
| **okta-policy-analyzer** (open source) | Z3 formal verification of Okta auth policies, with a snapshot diff | Single vendor, hobby project (0 stars) | Proof the technique works |

**Bottom line:** nobody I found does cross-vendor verification of identity changes, with proofs, *before* they go live. The closest adjacent risks are CyberSolve (Identity Beacon / IdP Switch), ServiceNow + Veza, and SailPoint's Policy Engine.

---

## 3. The product: Tesseract

### Architecture

![Tesseract architecture](diagrams/tesseract-architecture.png)

*Diagram source: [diagrams/tesseract-architecture.drawio](diagrams/tesseract-architecture.drawio). Open it in draw.io / diagrams.net to edit. [tesseract-architecture.drawio.svg](diagrams/tesseract-architecture.drawio.svg) is also editable in draw.io.*

**How it flows:**
1. **Change sources.** Admins, IGA automation, AI agents, identity-as-code and migration plans all produce identity changes.
2. **Intake.** Each change becomes a *ChangeSet* (before → after). Changes are caught in three ways:
   - *Ahead of time*, by the verification proxy (for agents and IGA writes).
   - *Ahead of time*, by the CI gate (for code and migrations).
   - *After the fact*, by the change feed (for console edits made outside the process).
3. **Connector layer (code mode; product name TBD).** This layer reads every target system into the Identity IR. It doesn't depend only on vendor MCP servers:
   - Each vendor API is exposed as a **typed SDK**.
   - The LLM writes short scripts that run in a **sandbox with no network access**, only bindings to our API layer.
   - **Credentials are added on the host side**, so they never enter the sandbox.
   - Only final results return to the model.
   - Transports are REST, MS Graph, SCIM and LDAP. Vendor MCP is an optional extra.
4. **Verification core.**
   - The Identity IR holds both current and proposed state.
   - The graph engine and SMT engine compute effective access and policy logic.
   - The invariant library supplies the rules to prove.
   - The usage overlay predicts breakage from real sign-ins.
   - Oracle tests check our models against the vendors' own simulators.
   - AI sits only at the edges (dashed box), and the solver checks its work.
5. **Decision.** Every invariant holds → auto-approve. Otherwise the change is escalated or blocked with a safe fix. Every verdict goes to the evidence store. Approved changes are applied through the connector layer, which is read-only unless a change has been approved.

### How a verdict is computed (the simulation)

![Tesseract simulation and verdict flow](diagrams/tesseract-simulation-flow.png)

*Diagram source: [diagrams/tesseract-simulation-flow.drawio](diagrams/tesseract-simulation-flow.drawio)*

PASS, FAIL and RISK are the *output* of a simulation. The simulation always runs on a **model** of the identity stack, never on production:

1. **Fork the state.** The connector layer keeps a current snapshot, **S0**. Tesseract applies the proposed change Δ to an in-memory copy to get **S1**. Each change comes with its *declared intent*, e.g. "remove contractors from Salesforce admin".
2. **Evaluate the access chain end to end.** For S0 and S1, Tesseract computes `Access(identity, app, context)` by chaining each vendor's encoded logic. In your client's stack, the chain is:
   1. Saviynt rules decide group membership.
   2. That membership decides which Entra CA policies apply and what they require.
   3. The federation trust (`federatedIdpMfaBehavior`, the Ping MFA claim, external MFA) decides whether Ping's MFA satisfies Entra.
   4. PingOne / PingID policy decides what Ping itself requires.
   5. Intune compliance and hybrid-join state decide whether device conditions pass.
   6. The result is the app, cloud or PAM entitlement reached, plus the auth strength it required.
3. **Simulate in two complementary ways:**
   - **Replay (concrete).** Re-run the last 90 days of *real* sign-ins against S0 and S1, using current device states. Compare the outcomes per user. This answers "*who* actually breaks or gains access, with names and counts". It is only as complete as the history: it can't see situations that haven't happened yet.
   - **Symbolic (Z3).** Leave the context open (any network, device state, risk level, platform or auth method) and ask the solver: *"Is there **any** context where S1 is worse than S0, or where an invariant breaks?"*
     - *UNSAT* means it is mathematically impossible, so that rule is proved.
     - *SAT* gives a concrete counterexample, e.g. "user X, network Y, unmanaged device → reaches Exchange with no MFA".
     - This covers situations that have never happened yet.
4. **Cross-check on the real engine** where a vendor offers one:
   - Re-run counterexamples through Entra's What-If API or Okta's Policy Simulation API.
   - For risky Entra changes, deploy the change in **report-only** mode and compare the report-only results from real sign-ins.
   - For migrations and very high-risk changes, run synthetic sign-ins in a staging tenant.
   - This keeps our models honest. It's also how we validate model accuracy over time.
5. **Apply the verdict rules:**
   - **PASS:** every invariant is proved, the replay diff stays inside the declared intent, and no approximated part of the model was involved.
   - **FAIL:** an invariant is broken by a concrete counterexample built only from **exactly modelled** parts, and the vendor oracle confirmed it where one exists.
   - **RISK:** a violation is possible only through **approximated** parts (a DaVinci custom node, a Saviynt SQL rule, a predicted device state), *or* the replay shows an unintended loss or gain. A human decides, with the scenario in front of them.

**Three examples from a PingOne + Entra + Intune + Saviynt estate:**

| Proposed change | What the simulation finds | Verdict |
|---|---|---|
| Ping team adds "skip PingID on the corporate network" to a PingOne sign-on policy | Symbolic: on the corporate network, Ping still emits the MFA claim. The domain is set to `acceptIfMfaDoneByFederatedIdp`, so Entra CA "require MFA" is satisfied **with no second factor**. Replay: 1,240 users signed in from that network in the last 30 days. | **FAIL**: MFA bypass, with a concrete scenario and a suggested fix (emit the MFA claim only when PingID actually ran). |
| Intune compliance minimum OS raised to 14.2 | Replay with last-reported device OS: ~412 devices become non-compliant, and 37 of their users can reach Salesforce only through device-based CA. Device state is a *prediction*, since check-ins can be days old. | **RISK**: the approver sees the 37 names, and staged rollout is suggested. |
| New CA policy: phishing-resistant MFA for privileged roles | Symbolic: break-glass accounts are provably excluded. Every in-scope admin has a FIDO2 / WHfB method registered (from auth-methods data). Replay: no admin sign-in outcome changes beyond the intent. | **PASS** |

**Honest limits:** the simulation is only as faithful as our encoding of each vendor's behaviour. That's why the encoding is a sound over-approximation, why every FAIL comes with a reproducible scenario, and why oracle checks run continuously. Anything we can't model exactly (custom DaVinci nodes, scripted Saviynt rules, live risk scores) can only produce RISK, never a false PASS.

### Where the simulation actually runs

**Not in the client's tenants, and not log-based guessing.** The simulation runs in our own engine, either as a container in the client's own Azure/AWS subscription (data never leaves) or as SaaS. The client's systems are only **read**, through read-only API access. Nothing is executed in Ping, Entra or Saviynt.

**What "simulate" means here:** we re-implement each vendor's policy-evaluation logic and run it ourselves.
- A CA policy such as "group G, not a trusted location, non-compliant device → require MFA + compliant device" is a rule our evaluator computes exactly as Entra would.
- Likewise for PingOne sign-on/MFA policies, the domain's MFA-trust setting and Saviynt role rules.
- We evaluate both today's state (S0) and the changed state (S1), and the solver reasons over every possible context.
- This is the same idea as AWS IAM Access Analyzer, which proves things about S3 access by reasoning over policy text without sending a single request to S3.

**What the logs are for:**

| Job | How | Certainty |
|---|---|---|
| **1. Prove our model is accurate** | Run *today's* config through our evaluator and compare against what the vendor actually decided. Entra sign-in logs record `appliedConditionalAccessPolicies` and the result for every sign-in; Okta's System Log records the matched policy rule. Every mismatch is a model bug. This gives a continuous, measurable accuracy score. | Ground truth |
| **2. Feed the replay with real scenarios** | Tells us which users, devices, networks and apps actually occur, so impact is reported as "1,240 real users", not "someone could be". | Exact for the past |
| **3. Predict state we don't control** | A device's next compliance check-in, live risk scores. | Prediction, so it can only produce **RISK** |

**When the client's environment is touched** (optional, always approved first):

| Method | What it does | Changes the tenant? |
|---|---|---|
| Entra What-If API | Asks Entra's real engine to evaluate a scenario; used to confirm a counterexample | No (read-only) |
| Entra report-only mode | Deploys the changed CA policy as non-enforcing and watches real sign-ins | Yes, non-enforcing; needs approval |
| Non-production environment | Synthetic sign-ins in a separate PingOne environment or test Entra tenant | No (separate environment); for migrations and very high-risk changes |

**The catch:** because the main simulation runs on our re-implementation, its value depends on how faithful that re-implementation is. That's the hardest engineering in the product and the real moat. It's also why accuracy check #1 is mandatory: we prove the model matches reality on today's state before trusting what it says about tomorrow's.

### Four ways it gets used (same engine)
1. **AI-agent guardrail (the wedge).** An MCP *verification proxy* sits in front of the Okta MCP, Graph, SailPoint MCP and so on. Each write is simulated first. If every invariant holds it auto-approves; otherwise it blocks or escalates with a diff a human can read in 10 seconds.
2. **CI gate for identity-as-code.** Adds semantic checks to `terraform plan`, for example "this PR gives 312 contractors weaker MFA on Salesforce."
3. **Safe revocation.** Proves removing access X breaks no one, using 90 days of usage, so least-privilege cleanups can finally ship.
4. **Migration equivalence.** Translates Entra CA → Okta policies (or IIQ → ISC), then **proves equivalence** or lists exactly where the two differ.

### What makes it hard to copy
- Faithful cross-vendor semantic models, validated against each vendor's own simulator (differential testing). This takes a long time to build.
- An invariant library written in IAM-architect language: SoD, break-glass, phishing-resistant MFA for admins, PAM-only paths to prod.
- **Neutrality.** The more the market consolidates into Palo Alto / CrowdStrike / ServiceNow / Okta / Microsoft platforms, the more the multi-platform enterprise needs a referee none of them own.

---

## 4. Ideas I considered and ranked lower

| Idea | Why it's ranked lower |
|---|---|
| Agent delegation-chain identity (user → agent → sub-agent) | Real gap, but it's a standards war (six competing IETF drafts) and every incumbent is building it. A newcomer would get crushed. |
| Cross-platform "kill switch" (revoke every session, token and OAuth grant) | Real gap, but SSF/CAEP and ITDR vendors (Okta+Permiso, CrowdStrike+SGNL) are converging on it. It also needs write access to everything, which is a hard sell. **Good later module for Tesseract.** |
| AI entitlement descriptions / meaningful access reviews | SailPoint already ships it; ConductorOne, Lumos and Oleria are close behind. Commoditized. |
| Disconnected-app coverage (only ~15–50% of apps are under IGA) | Real, but crowded: Orchid, Lumos, Cerby, Linx, Opti and others. |
| Cross-app SoD with semantic understanding | Valuable, but Pathlock / SafePaaS / Veza are partly there. **Fits better as a Tesseract invariant pack later.** |
| M&A identity integration | Real but episodic and services-heavy. **A use case of Tesseract's migration mode.** |

---

## 5. Honest risks and kill criteria

1. **Model fidelity.** Vendor policy behaviour has undocumented edge cases, and one wrong "PASS" destroys trust. *Mitigation:* model *soundly over-approximated*, so a PASS is always true and FAIL findings come with a witness to check. Differential-test against vendor simulators, and ship in **advisory mode** first.
2. **Integration grind.** Every vendor is months of work. *Mitigation:* start with Okta + Entra CA + AWS IAM Identity Center only.
3. **Painkiller or vitamin?** "Change safety" alone may not unlock budget; the AI-agent guardrail and migration angles probably do. **This is the biggest unknown and I can't settle it from the web.** It needs 10–15 conversations with IAM leads and architects.
4. **Incumbent response.** ServiceNow + Veza (which also owns change management) is the most dangerous potential competitor. Microsoft and Okta will improve their own single-vendor what-ifs. The realistic outcome may be an **acquisition**: in the funding data, 7 of 89 funded identity startups were acquired, a median of 224 days after their last round.
5. **Sitting in the write path.** A proxy adds latency and a new failure point. *Mitigation:* start advisory and read-only, and fail open with an alert (configurable).

**Kill criteria:** stop or pivot if, after the interviews, fewer than ~4 of 10 IAM leads say they'd pilot the AI-guardrail or migration mode, *or* if the Okta + Entra models can't reach very high agreement with the vendor simulators in Phase 1.

---

## 6. Suggested build plan (prototype first)

| Phase | Scope | Demo at end |
|---|---|---|
| 0 (1–2 wks) | 10–15 practitioner interviews. Pick the wedge: AI guardrail or migration | Validated problem statement |
| 1 (3–4 wks) | Okta + Entra CA read-only ingestion → IR → Z3. "Who can reach app X with what strength", snapshot diff, invariants. Oracle tests vs Okta Simulation API / Entra What-If | "This CA change locks out break-glass" caught before applying |
| 2 (3 wks) | Cross-layer: Okta/Entra groups → AWS IAM Identity Center permission sets; SailPoint ISC roles (read) | End-to-end effective access diff across 3 vendors |
| 3 (2–3 wks) | MCP verification proxy in front of the Okta MCP server / Graph | An AI agent tries 5 changes; Tesseract auto-approves 3, blocks 2 with plain-English reasons |
| 4 | Usage overlay (System Log, sign-ins, CloudTrail) → safe-revocation proofs | "Remove these 1,200 grants; provably nobody used them in 90 days" |

**Tech:** Python or TypeScript, Z3 (SMT), Neo4j or an in-memory graph, vendor SDKs, an MCP server/proxy, and Claude for config→IR translation, NL→invariants and explanations. It runs fine on a laptop. Free developer tenants exist for Okta, Entra (M365 dev program) and AWS.

> **Next:** the agent team, frameworks and component roadmap are in [docs/01-delivery-plan.md](docs/01-delivery-plan.md).

### Agreed build approach (for later phases)
- **Diagrams:** draw.io only (`.drawio` source plus an exported image).
- **First build target:** the connector layer, under a unique product name (TBD). It uses our own **code-mode** design rather than relying only on vendor MCP servers ([Cloudflare Code Mode](https://blog.cloudflare.com/code-mode/)):
  - Typed SDK.
  - Sandboxed scripts that reach the outside only through bindings.
  - Credentials held on the host.
  - A *search + execute* pair for large API surfaces such as MS Graph.
  - Context: MCP is being squeezed by code execution, Skills/CLIs and adjacent protocols, but it is still the right tool where OAuth, per-user permissions and audit matter ([Mysore, Oct 2026](https://medium.com/@visrow/mcp-isnt-dying-it-s-being-squeezed-from-three-sides-in-2026-7017c17eb697)).
- **Method:** software factory, **lit and dark** ([Osmani, Jul 2026](https://addyosmani.com/blog/software-factories/)).
  - **Dark loops** (no human reads the code) only where the check is cheap, frequent and hard to fake: type gates, schema-generated SDK code, property tests, and differential tests against vendor simulators.
  - **Lit loops** (a human reviews) wherever a wrong call is expensive: the semantic models of vendor policy logic, the verifier core, credential and sandbox boundaries, and architecture.
  - Human judgment goes upstream into short plans and specs. Workflows are explicit graphs, and each loop gets only as much autonomy as we can cheaply verify.

---

## 7. Note on research method
- About 45 searches and page reads covering market maps, funding data, analyst summaries, vendor docs, practitioner writing and standards bodies.
- Many statistics come from **vendor-authored sources**; I flagged this above where it matters.
- Gartner's primary reports are paywalled; I relied on summaries.
- Desk research has found the gap. Whether people will pay to close it still needs the practitioner interviews in Phase 0.

### Key sources
- [Gupta, Identity Market Map 2026](https://guptadeepak.com/identity-market-map-2026/)
- [SWI Identity Funding Report 2026](https://startwithidentity.com/reports/identity-funding-report-2026/)
- [IDSync, State of AI Agent Identity 2026](https://idsync.com/reports/state-of-ai-agent-identity-2026)
- [Okta Access Testing Tool](https://help.okta.com/oie/en-us/content/topics/identity-engine/policies/access-testing-tool.htm)
- [Okta Policy Simulation API](https://developer.okta.com/docs/guides/policy-simulation/-/main/)
- [Entra CA What-If tool](https://learn.microsoft.com/entra/identity/conditional-access/what-if-tool)
- [Entra CA Optimization Agent](https://learn.microsoft.com/entra/identity/conditional-access/agent-optimization)
- [SailPoint IIQ impact analysis](https://documentation.sailpoint.com/identityiq_83/help/rolemgmt/impact_analysis_.htm)
- [SailPoint GenAI entitlement descriptions](https://www.sailpoint.com/blog/trust-at-scale-genai-entitlement-descriptions)
- [Veza Access AuthZ (simulation claims)](https://veza.com/product/access-authz/)
- [ServiceNow: Enterprise identity control plane](https://www.servicenow.com/blogs/2026/enterprise-identity-control-plane-is-here)
- [BloodHound expands to Okta/GitHub/Mac](https://specterops.io/blog/2026/03/18/bloodhound-enterprise-expands-beyond-microsoft-mapping-identity-attack-paths-across-okta-github-and-mac-environments/)
- [okta-policy-analyzer (Z3 formal verification, hobby project)](https://github.com/SapphireBeehive/okta-policy-analyzer)
- [Barndoor: Okta MCP server security](https://barndoor.ai/okta-mcp-server-security-governance/)
- [P0 Security: limits of MCP tool filtering](https://p0.dev/blog/from-mcp-tool-filtering-to-runtime-access-control/)
- [Okta: migrate CA policies from Entra](https://help.okta.com/oie/en-us/content/topics/miscellaneous/ms-entra-id-migration/migrate-policies.htm)
- [Entra tenant lockout Q&A](https://learn.microsoft.com/en-gb/answers/questions/1600190/everyone-locked-out-of-tenant-due-to-a-faulty-cond)
- [Cerbos: privilege creep](https://www.cerbos.dev/blog/privilege-creep-time-bomb-why-timely-access-review-is-critical)
- [Opslog: Nobody enforces least privilege](https://opslog.substack.com/p/nobody-enforces-least-privilege-because)
- [OpenID: SSF/CAEP final](https://openid.net/press-release-openid-foundation-finalizes-global-standards-for-real-time-identity-security/)
- [IPSIE specifications](https://openid.net/wg/ipsie/specifications/)
- [CSA: IAM at agent velocity](https://cloudsecurityalliance.org/articles/ai-security-iam-delivered-at-agent-velocity)
- [Okta Global CISO Insights 2026](https://www.okta.com/newsroom/articles/global-ciso-insights-2026/)
- [Linx Security AI agent](https://www.linx.security/blog/announcing-the-linx-ai-agent-autonomous-identity-security-and-governance-in-action)
- [Semperis: undo risky AD changes](https://www.semperis.com/blog/how-to-undo-risky-changes-in-active-directory/)
- [Rubrik identity resilience](https://www.rubrik.com/products/identity-resilience)
