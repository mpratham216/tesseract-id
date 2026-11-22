"""Tesseract software factory: who does what, and where the lights stay on."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawio_lib import Diagram  # noqa: E402

d = Diagram("Tesseract software factory", 1500, 800)

# owners
d.group("g_own", 20, 20, 1460, 110, "Owners")
d.node("po", 40, 55, 440, 60, ["You: Product Owner · IAM architect · final approver",
                               "set priorities · approve plans · review core code · accept sprints"], "yellow")
d.node("orc", 530, 55, 440, 60, ["Orchestrator (main Claude session) = Engineering Manager",
                                 "assigns stories · runs the workflow graph · enforces every gate"], "purple")
d.node("pm", 1020, 55, 440, 60, ["Project Manager agent",
                                 "backlog · user stories · acceptance criteria · sprint report"], "blue")

# delivery loop
d.group("g_loop", 20, 160, 1460, 420, "Delivery loop: one story per developer at a time")
top = [
    ("s1", ["① Story", "Project Manager", "story + acceptance criteria", "LIT: you prioritise"], "yellow"),
    ("s2", ["② Plan / spec", "Architect agent", "≤200-line plan · ADR · contracts", "LIT gate: you approve"], "yellow"),
    ("s3", ["③ Tests first", "QA agent", "acceptance + property tests", "must fail before code exists"], "blue"),
    ("s4", ["④ Implement", "Java dev · Python dev", "own git worktree per story", "DARK inside the loop"], "grey"),
    ("s5", ["⑤ Automated gates (CI)", "build · unit · property · contract", "ArchUnit / Modulith · SAST · deps", "DARK: cheap, frequent, hard to fake"], "grey"),
]
for k, (i, lines, c) in enumerate(top):
    d.node(i, 40 + k * 290, 210, 250, 110, lines, c)
    if k:
        d.edge(f"t{k}", top[k - 1][0], i, [(40 + (k - 1) * 290 + 250, 265), (40 + k * 290, 265)])

bottom = [  # right to left
    ("s6", ["⑥ Code review", "Reviewer agent (read-only)", "correctness · security · simplicity", "independent model, cannot edit"], "blue", 1200),
    ("s7", ["⑦ Human review", "You", "verifier core · vendor semantics", "credentials · sandbox → LIT"], "yellow", 910),
    ("s8", ["⑧ Merge + deploy non-prod", "Platform agent", "IaC · pipelines · environments", "DARK when every gate is green"], "grey", 620),
    ("s9", ["⑨ Regression & exploratory", "QA agent", "end-to-end against dev tenants", "manual + automated"], "blue", 330),
    ("s10", ["⑩ Sprint review", "You + Project Manager", "demo · accept · re-plan", "LIT"], "yellow", 40),
]
for k, (i, lines, c, x) in enumerate(bottom):
    d.node(i, x, 440, 250, 110, lines, c)
    if k:
        prev_x = bottom[k - 1][3]
        d.edge(f"b{k}", bottom[k - 1][0], i, [(prev_x, 495), (x + 250, 495)])
d.edge("down", "s5", "s6", [(1325, 320), (1325, 440)])
d.edge("fail", "s5", "s4", [(1260, 210), (1260, 190), (1060, 190), (1060, 210)], "fail → fix", dashed=True)
d.edge("chg", "s6", "s4", [(1240, 440), (1240, 390), (1035, 390), (1035, 320)], "changes requested", dashed=True)
d.edge("loop", "s10", "s1", [(165, 440), (165, 320)], "next story")

# activated later
d.group("g_later", 20, 610, 1460, 110, "Activated later (not needed for the first components)")
d.node("l1", 40, 645, 460, 60, ["UI/UX developer + Designer",
                                "join at the web-console component (C15)"], "white", dashed=True)
d.node("l2", 520, 645, 460, 60, ["Security reviewer",
                                 "a rubric inside Code Review until credential broker & sandbox land"], "white", dashed=True)
d.node("l3", 1000, 645, 460, 60, ["Infrastructure vs DevOps split",
                                  "one Platform agent now · split when non-prod + prod exist"], "white", dashed=True)

d.text("legend", 20, 735, 1460, 40,
       "LIT (yellow) = a human reads it before it ships · DARK (grey) = verified by machines only · "
       "autonomy is limited by how cheaply we can verify it")

d.write(sys.argv[1], "tesseract-factory-workflow")
print("ok")
