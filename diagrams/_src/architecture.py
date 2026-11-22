"""Generate Tesseract architecture as native draw.io XML + an editable .drawio.svg."""
import html
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

W, H = 1500, 1090

# palette: (fill, stroke)
C = {
    "src": ("#dae8fc", "#6c8ebf"),
    "intake": ("#fff2cc", "#d6b656"),
    "conn": ("#d5e8d4", "#82b366"),
    "ir": ("#e1d5e7", "#9673a6"),
    "eng": ("#ffffff", "#9673a6"),
    "ai": ("#f5f5f5", "#666666"),
    "verdict": ("#ffe6cc", "#d79b00"),
    "ok": ("#d5e8d4", "#82b366"),
    "esc": ("#fff2cc", "#d6b656"),
    "block": ("#f8cecc", "#b85450"),
    "ev": ("#f5f5f5", "#666666"),
    "tgt": ("#f5f5f5", "#666666"),
    "group": ("#fafafa", "#b3b3b3"),
}

nodes = []  # (id, x, y, w, h, lines, kind, extra)
groups = []  # (id, x, y, w, h, title)
edges = []  # (id, src, tgt, points(list of (x,y)) incl. start & end, label, dashed)


def node(i, x, y, w, h, lines, kind, dashed=False):
    nodes.append((i, x, y, w, h, lines, kind, dashed))


def group(i, x, y, w, h, title):
    groups.append((i, x, y, w, h, title))


def edge(i, s, t, pts, label="", dashed=False):
    edges.append((i, s, t, pts, label, dashed))


# ---------- groups ----------
group("g_src", 20, 20, 1460, 110, "1 · Change sources")
group("g_in", 20, 160, 1460, 110, "2 · Intake")
group("g_conn", 20, 310, 420, 480, "3 · Connector layer — code mode (name TBD)")
group("g_core", 470, 310, 1010, 480, "4 · Verification core")
group("g_dec", 470, 810, 1010, 120, "5 · Decision")
group("g_tgt", 20, 960, 1460, 110, "Target identity systems (read always · write only when approved)")

# ---------- sources ----------
src = [
    ("s_admin", "Admins & engineers", "console edits"),
    ("s_iga", "IGA automation", "Saviynt / SailPoint rules & roles"),
    ("s_ai", "AI agents", "vendor MCP · Entra CA agent · our copilot"),
    ("s_iac", "Identity-as-code", "Terraform / CI pipelines"),
    ("s_mig", "Migration plans", "Okta↔Entra · IIQ→ISC · ForgeRock→Ping"),
]
for k, (i, a, b) in enumerate(src):
    node(i, 40 + k * 290, 60, 260, 56, [a, b], "src")

# ---------- intake ----------
node("i_feed", 40, 200, 260, 56, ["Change feed", "audit logs / webhooks → out-of-band edits"], "intake")
node("i_proxy", 400, 200, 420, 56, ["Verification proxy", "sits in front of admin APIs & vendor MCP servers"], "intake")
node("i_ci", 960, 200, 480, 56, ["CI gate", "plan → verify → merge (identity-as-code, migrations)"], "intake")

# ---------- connector layer ----------
conn = [
    ("c_sdk", "Typed vendor SDK", "generated from OpenAPI · Graph · SCIM schemas"),
    ("c_box", "Code-mode sandbox", "LLM writes short scripts · isolate · no network, bindings only"),
    ("c_cred", "Credential broker", "tokens injected host-side · read-only by default"),
    ("c_tx", "Transports", "REST · MS Graph · SCIM · LDAP · vendor MCP (optional)"),
    ("c_snap", "Snapshot + delta sync", "normalises each vendor → Identity IR"),
]
for k, (i, a, b) in enumerate(conn):
    node(i, 40, 350 + k * 82, 380, 60, [a, b], "conn")

# ---------- core ----------
node("ir", 500, 350, 600, 60,
     ["Identity IR — one vendor-neutral model (current + proposed state)",
      "identities · groups · roles · auth policies · claims · devices · PAM safes · cloud perms"], "ir")
node("ai", 1120, 350, 330, 60,
     ["AI at the edges", "config → IR · English → invariants · explanations"], "ai", dashed=True)
eng = [
    ("e_graph", "Graph engine", "effective access", "across layers"),
    ("e_smt", "SMT engine (Z3)", "policy logic · diff", "counterexamples"),
    ("e_inv", "Invariant library", "English → formal", "human-approved"),
    ("e_use", "Usage overlay", "sign-ins · CloudTrail", "→ breakage prediction"),
    ("e_orc", "Oracle tests", "vs Okta Policy Sim", "& Entra What-If"),
]
for k, (i, a, b, c) in enumerate(eng):
    node(i, 500 + k * 194, 440, 176, 90, [a, b, c], "eng")
node("verdict", 500, 600, 950, 70,
     ["Verdict: PASS · FAIL · RISK",
      "plain-English diff · who gains/loses what · auth-strength change · counterexample · safe fix",
      "sound over-approximation: PASS is a proof · RISK always comes with a concrete scenario to check"], "verdict")

# ---------- decisions ----------
dec = [
    ("d_ok", "Auto-approve", "every invariant holds", "ok"),
    ("d_esc", "Escalate to approver", "diff readable in 10 seconds", "esc"),
    ("d_blk", "Block", "with suggested safe fix", "block"),
    ("d_ev", "Evidence store", "audit & compliance trail", "ev"),
]
for k, (i, a, b, kind) in enumerate(dec):
    node(i, 500 + k * 240, 845, 220, 60, [a, b], kind)

# ---------- targets ----------
tg = [
    ("t_ping", "PingOne · PingFederate", "DaVinci · PingID"),
    ("t_entra", "Entra ID", "Conditional Access · external MFA"),
    ("t_intune", "Intune", "compliance · hybrid join"),
    ("t_sav", "Saviynt / SailPoint", "roles · birthright rules"),
    ("t_cyb", "CyberArk / Delinea", "safes · sessions"),
    ("t_aws", "AWS / Azure / GCP", "IAM Identity Center · RBAC"),
]
for k, (i, a, b) in enumerate(tg):
    node(i, 40 + k * 240, 1000, 220, 56, [a, b], "tgt")

# ---------- edges ----------
cx = lambda x, w: x + w / 2
edge("e1", "s_admin", "i_feed", [(170, 116), (170, 200)])
edge("e2", "s_iga", "i_proxy", [(460, 116), (460, 200)])
edge("e3", "s_ai", "i_proxy", [(750, 116), (750, 200)])
edge("e4", "s_iac", "i_ci", [(1040, 116), (1040, 200)])
edge("e5", "s_mig", "i_ci", [(1330, 116), (1330, 200)])
edge("e6", "i_feed", "ir", [(170, 256), (170, 290), (640, 290), (640, 350)])
edge("e7", "i_proxy", "ir", [(720, 256), (720, 350)], "ChangeSet (before → after)")
edge("e8", "i_ci", "ir", [(1200, 256), (1200, 300), (1000, 300), (1000, 350)])
edge("e9", "c_snap", "ir", [(420, 708), (455, 708), (455, 380), (500, 380)])
edge("e10", "ai", "ir", [(1120, 380), (1100, 380)], "", dashed=True)
edge("e11", "ai", "e_inv", [(1140, 410), (1140, 425), (976, 425), (976, 440)], "", dashed=True)
edge("e12", "ir", "e_graph", [(588, 410), (588, 440)])
edge("e13", "ir", "e_smt", [(782, 410), (782, 440)])
edge("e14", "e_inv", "e_smt", [(888, 485), (870, 485)])
for k, (i, *_r) in enumerate(eng):
    if i == "e_inv":
        continue
    x = 500 + k * 194 + 88
    edge(f"ev{k}", i, "verdict", [(x, 530), (x, 600)])
for k, (i, *_r) in enumerate(dec):
    x = 500 + k * 240 + 110
    edge(f"dv{k}", "verdict", i, [(x, 670), (x, 845)])
edge("e20", "d_ok", "g_conn", [(500, 875), (330, 875), (330, 790)], "apply approved change")
edge("e21", "g_conn", "g_tgt", [(230, 790), (230, 960)], "read · gated write")

# note node shouldn't be crossed by verdict→decision edges visually; it is text-only, fine.

# ---------- draw.io XML ----------
def esc(s):
    return html.escape(s, quote=True)


def label_html(lines):
    first = f"<b>{html.escape(lines[0])}</b>"
    rest = [html.escape(l) for l in lines[1:]]
    return "<br>".join([first] + rest)


cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
for i, x, y, w, h, title in groups:
    f, s = C["group"]
    style = (f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};dashed=1;"
             "verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;fontSize=13;fontColor=#333333;")
    cells.append(f'<mxCell id="{i}" value="{esc(title)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
for i, x, y, w, h, lines, kind, dashed in nodes:
    if kind == "note":
        style = "text;html=1;align=center;verticalAlign=middle;fontSize=11;fontStyle=2;fontColor=#555555;"
        val = esc(html.escape(lines[0]))
    else:
        f, s = C[kind]
        style = (f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=11;"
                 + ("dashed=1;" if dashed else ""))
        val = esc(label_html(lines))
    cells.append(f'<mxCell id="{i}" value="{val}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
for i, s, t, pts, label, dashed in edges:
    style = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#555555;"
             "fontSize=10;labelBackgroundColor=#ffffff;" + ("dashed=1;" if dashed else ""))
    (sx, sy), (tx, ty) = pts[0], pts[-1]
    mids = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in pts[1:-1])
    arr = f'<Array as="points">{mids}</Array>' if mids else ""
    cells.append(f'<mxCell id="{i}" value="{esc(label)}" style="{style}" edge="1" parent="1" source="{s}" target="{t}">'
                 f'<mxGeometry relative="1" as="geometry">'
                 f'<mxPoint x="{sx}" y="{sy}" as="sourcePoint"/><mxPoint x="{tx}" y="{ty}" as="targetPoint"/>{arr}'
                 f'</mxGeometry></mxCell>')

model = ('<mxGraphModel dx="1500" dy="1090" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
         f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
         f'<root>{"".join(cells)}</root></mxGraphModel>')
mxfile = (f'<mxfile host="Electron" agent="Claude Code" version="24.7.17">'
          f'<diagram id="tesseract-arch" name="Tesseract architecture">{model}</diagram></mxfile>')

with open(os.path.join(OUT, "tesseract-architecture.drawio"), "w", encoding="utf-8") as fh:
    fh.write(mxfile)

# ---------- SVG rendering (same geometry) ----------
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'content="{esc(mxfile)}" style="background:#ffffff" font-family="Helvetica, Arial, sans-serif">',
       '<defs><marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" '
       'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#555555"/></marker></defs>',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
for i, x, y, w, h, title in groups:
    f, s = C["group"]
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{s}" stroke-dasharray="6 4"/>')
    svg.append(f'<text x="{x+10}" y="{y+20}" font-size="13" font-weight="bold" fill="#333333">{html.escape(title)}</text>')
for i, x, y, w, h, lines, kind, dashed in nodes:
    if kind == "note":
        svg.append(f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-size="11" font-style="italic" '
                   f'fill="#555555">{html.escape(lines[0])}</text>')
        continue
    f, s = C[kind]
    da = ' stroke-dasharray="5 3"' if dashed else ""
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{f}" stroke="{s}"{da}/>')
    n = len(lines)
    lh = 14
    y0 = y + h / 2 - (n - 1) * lh / 2 + 4
    for k, line in enumerate(lines):
        fw = ' font-weight="bold"' if k == 0 else ""
        svg.append(f'<text x="{x+w/2}" y="{y0+k*lh}" text-anchor="middle" font-size="11"{fw} fill="#222222">'
                   f'{html.escape(line)}</text>')
for i, s, t, pts, label, dashed in edges:
    d = "M" + " L".join(f"{px},{py}" for px, py in pts)
    da = ' stroke-dasharray="5 3"' if dashed else ""
    svg.append(f'<path d="{d}" fill="none" stroke="#555555" stroke-width="1.3"{da} marker-end="url(#arr)"/>')
    if label:
        # label on longest segment midpoint
        best = max(range(len(pts) - 1), key=lambda k: abs(pts[k+1][0]-pts[k][0]) + abs(pts[k+1][1]-pts[k][1]))
        (ax, ay), (bx, by) = pts[best], pts[best + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        tw = len(label) * 5.6 + 8
        svg.append(f'<rect x="{mx-tw/2}" y="{my-8}" width="{tw}" height="15" fill="#ffffff"/>')
        svg.append(f'<text x="{mx}" y="{my+3}" text-anchor="middle" font-size="10" fill="#444444">'
                   f'{html.escape(label)}</text>')
svg.append("</svg>")
with open(os.path.join(OUT, "tesseract-architecture.drawio.svg"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(svg))
print("ok", len(nodes), "nodes", len(edges), "edges")
