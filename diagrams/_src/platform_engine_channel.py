"""VS-A1/A2 containers: console -> platform verification -> engine, outside egress (ADR-0010, ADR-0008)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawio_lib import Diagram  # noqa: E402

d = Diagram("Tesseract platform-to-engine channel", 1400, 540)

d.node("web", 20, 200, 170, 80, ["web console (browser)", "generated client", "calls only the platform"], "blue")

d.group("g_plat", 290, 20, 710, 450, "tesseract-platform (Spring Modulith) · red = vendor credential in memory")
d.node("ver", 390, 170, 280, 140,
       ["verification (VS-A1, ADR-0010)", "POST /api/verifications", "4 MiB cap · strict IrJson check",
        "EngineClient port -> HttpEngineClient", "the only HTTP client outside egress"], "purple")
d.node("ir", 390, 380, 280, 60, ["ir", "IrJson · hand-written records"], "white")
d.node("cred", 740, 50, 230, 70, ["credentials", "only reader of vendor secrets"], "red")
d.node("egr", 740, 170, 230, 100, ["egress", "vendor traffic only", "refuses private addresses", "never calls the engine"], "red")

d.node("vendor", 1090, 170, 280, 100, ["Vault · vendor APIs", "reached only through egress", "(ADR-0008)"], "orange")
d.node("eng", 1090, 330, 280, 110,
       ["tesseract-engine (FastAPI)", "POST /verify -> verification", "re-reads with strict_loads",
        "no credential, Vault address or token"], "grey")

d.edge("e1", "web", "ver", [(190, 240), (390, 240)], "POST /api/verifications")
d.edge("e2", "ver", "ir", [(530, 310), (530, 380)])
d.edge("e3", "cred", "egr", [(855, 120), (855, 170)])
d.edge("e4", "egr", "vendor", [(970, 220), (1090, 220)], "GET + credential")
d.edge("e5", "ver", "eng", [(670, 290), (710, 290), (710, 385), (1090, 385)],
       "snapshot bytes -> verification (verdict)")

d.text("note", 20, 490, 1360, 30,
       "POST /verify carries bytes only, no inbound headers copied · "
       "ArchUnit CLIENT_TYPES: HTTP clients only in egress and verification.HttpEngineClient · "
       "no auth between planes until C16 (ADR-0010 point 7)")

d.write(sys.argv[1], "tesseract-platform-engine-channel")
print("ok")
