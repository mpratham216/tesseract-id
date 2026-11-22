"""How Tesseract simulates a change and reaches PASS / RISK / FAIL."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawio_lib import Diagram  # noqa: E402

d = Diagram("Tesseract simulation and verdict", 1400, 990)

# 0 · inputs
d.group("g_in", 30, 20, 1350, 110, "Inputs")
d.node("in_use", 50, 55, 310, 60, ["Usage history", "90 days of sign-ins · device check-ins"], "blue")
d.node("in_s0", 385, 55, 310, 60, ["Current state S0", "snapshot from connector layer (config · groups · devices)"], "blue")
d.node("in_d", 720, 55, 310, 60, ["ChangeSet Δ", "proposed change + declared intent"], "blue")
d.node("in_inv", 1055, 55, 310, 60, ["Invariants", "break-glass · admin MFA strength · SoD · PAM-only prod"], "blue")

# 1 · apply
d.node("apply", 385, 160, 645, 56,
       ["① Apply Δ to an in-memory copy of the model → proposed state S1",
        "production is never touched · S0 and S1 now sit side by side"], "yellow")
d.edge("a1", "in_s0", "apply", [(540, 115), (540, 160)])
d.edge("a2", "in_d", "apply", [(875, 115), (875, 160)])

# 2 · access chain
d.group("g_chain", 30, 250, 1350, 140,
        "② Evaluate the cross-vendor access chain for S0 and S1 — Access(identity, app, context)")
chain = [
    ("c1", ["Saviynt", "roles & birthright rules", "→ group membership"]),
    ("c2", ["Entra Conditional Access", "which policies apply", "→ required grant"]),
    ("c3", ["Federation trust", "federatedIdpMfaBehavior", "Ping MFA claim / external MFA"]),
    ("c4", ["PingOne / PingID", "sign-on & MFA policy", "DaVinci flow"]),
    ("c5", ["Intune / device", "compliance · hybrid join", "(claims via Ping WS-Trust)"]),
    ("c6", ["App / cloud / PAM", "entitlement reached", "+ auth strength"]),
]
for k, (i, lines) in enumerate(chain):
    d.node(i, 50 + k * 222, 290, 200, 76, lines, "purple")
    if k:
        d.edge(f"ch{k}", chain[k - 1][0], i, [(50 + (k - 1) * 222 + 200, 328), (50 + k * 222, 328)])
d.edge("a3", "apply", "g_chain", [(707, 216), (707, 250)])

# 3 · simulate
d.group("g_sim", 30, 420, 1350, 180, "③ Simulate — two complementary ways")
d.node("rep", 50, 460, 640, 120,
       ["Replay simulation (concrete)",
        "re-run 90 days of real sign-ins & current devices through S0 and S1",
        "diff per user: loses access · gains access · weaker / stronger auth",
        "→ who actually breaks, with names and counts"], "green")
d.node("sym", 720, 460, 640, 120,
       ["Symbolic simulation (Z3 solver)",
        "context left open: network · device state · risk · platform · auth methods",
        "asks: is there ANY context where S1 is worse than S0, or an invariant breaks?",
        "UNSAT = proved it can never happen · SAT = concrete counterexample"], "green")
d.edge("s1", "g_chain", "rep", [(370, 390), (370, 460)])
d.edge("s2", "g_chain", "sym", [(1040, 390), (1040, 460)])
d.edge("s3", "in_use", "rep", [(50, 85), (15, 85), (15, 520), (50, 520)])
d.edge("s4", "in_inv", "sym", [(1365, 85), (1388, 85), (1388, 520), (1360, 520)])

# 4 · cross-check
d.group("g_orc", 30, 630, 1350, 100, "④ Cross-check on the real vendor engine (where one exists)")
d.node("orc", 50, 664, 1310, 54,
       ["Vendor oracles & shadow runs",
        "Entra: report-only deployment + What-If API · Okta Policy Simulation API · staging tenant synthetic sign-ins (high-risk changes)"],
       "grey")
d.edge("o1", "rep", "orc", [(520, 580), (520, 664)], "impacted users")
d.edge("o2", "sym", "orc", [(1040, 580), (1040, 664)], "counterexamples")

# 5 · verdict
d.group("g_v", 30, 760, 1350, 160, "⑤ Verdict rules")
d.node("pass", 50, 796, 420, 104,
       ["PASS → auto-approve", "every invariant proved (UNSAT)",
        "replay diff stays inside the declared intent", "no approximated parts involved"], "green")
d.node("risk", 495, 796, 420, 104,
       ["RISK → a human decides", "violation possible only through approximated parts",
        "(DaVinci custom node · Saviynt SQL rule · predicted device state)",
        "or replay shows an unintended loss / gain"], "yellow")
d.node("fail", 940, 796, 420, 104,
       ["FAIL → block + suggest a safe fix", "invariant broken by a concrete counterexample",
        "built only from exactly-modelled parts", "confirmed by the vendor oracle where one exists"], "red")
d.edge("v1", "orc", "pass", [(260, 718), (260, 796)])
d.edge("v2", "orc", "risk", [(705, 718), (705, 796)])
d.edge("v3", "orc", "fail", [(1150, 718), (1150, 796)])

d.text("note", 30, 935, 1350, 30,
       "Symbolic + replay run in seconds to minutes on every change · shadow runs take days and are reserved for high-risk changes and migrations")

d.write(sys.argv[1], "tesseract-simulation-flow")
print("ok")
