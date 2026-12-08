"""C2 Wormhole core: modules, where a credential may travel, and who owns which schema (ADR-0008, ADR-0009, ADR-0011)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawio_lib import Diagram  # noqa: E402

d = Diagram("Tesseract C2 Wormhole core", 1400, 730)

d.group("g_plat", 30, 20, 1010, 510, "tesseract-platform (Spring Modulith) · red = credential values in memory")
d.node("conn", 60, 60, 240, 60, ["Connector (C3 onwards)", "depends on wormhole only"], "grey", dashed=True)
d.node("worm", 60, 170, 240, 100,
       ["wormhole", "sync · paging · retries", "holds an opaque authorizer,", "never a header or secret"], "purple")
d.node("cred", 440, 170, 250, 100,
       ["credentials", "only reader of vendor secrets", "token cache (memory only)", "returns VendorAuthorizer"], "red")
d.node("egr", 800, 170, 210, 100,
       ["egress", "GET + 2 exact POSTs · exact hosts", "no redirects · no proxy", "refuses a token echo", "keeps nothing after a call"], "red")
d.node("snap", 60, 420, 240, 80, ["snapshots", "canonical hash · versions", "publish · delta · leases"], "green")
d.node("aud", 440, 420, 250, 80, ["audit", "ATTEMPT before · OUTCOME after", "no ATTEMPT row = no call"], "green")

d.edge("e1", "conn", "worm", [(180, 120), (180, 170)])
d.edge("e2", "worm", "cred", [(300, 220), (440, 220)], "authorizer(id)")
d.edge("e3", "cred", "egr", [(690, 220), (800, 220)], "Vault r/w, token")
d.edge("e4", "worm", "egr", [(250, 270), (250, 320), (905, 320), (905, 270)], "get(uri) + opaque authorizer")
d.edge("e5", "worm", "snap", [(120, 270), (120, 420)], "stage, publish")
d.edge("e6", "worm", "aud", [(200, 270), (200, 370), (500, 370), (500, 420)])
d.edge("e7", "cred", "aud", [(675, 270), (675, 345), (675, 420)])
d.node("sys", 760, 420, 250, 80,
       ["system: Host filter (M1-S1-h)", "first on every path", "bad Host -> 421 (Tomcat: 400)", "never reads the body"], "white")
d.edge("e13", "sys", "cred", [(780, 420), (780, 290), (640, 290), (640, 270)], "Host allowed")

d.group("g_db", 30, 550, 1010, 110, "Postgres")
d.text("db_note", 730, 585, 280, 55, "one schema per module · no cross-schema SQL")
d.node("db_s", 60, 585, 240, 55, ["schema snapshots", "vendor-native JSON · PII"], "yellow")
d.node("db_a", 440, 585, 250, 55, ["schema audit", "append-only · no bodies, no URIs"], "yellow")
d.edge("e8", "snap", "db_s", [(180, 500), (180, 585)])
d.edge("e9", "aud", "db_a", [(565, 500), (565, 585)])

d.node("vault", 1130, 80, 240, 70,
       ["Vault KV v2", "connections/<vendor>/<tenantId>", "read + vaultWrite POST (ADR-0011)", "scoped token (S10)"], "orange")
d.node("tok", 1130, 185, 240, 70,
       ["Vendor token endpoint", "auth.pingone.<tld>/<envId>/as/token", "connect check + broker, exact URI", "token POST (one of two POSTs)"], "blue")
d.node("api", 1130, 300, 240, 60, ["Vendor API", "untrusted input · mock in C2"], "blue")
d.node("eng", 1130, 420, 240, 80,
       ["tesseract-engine", "called by verification, not egress", "no Vault address, token or route"], "grey", dashed=True)
d.edge("e10", "egr", "vault", [(1010, 190), (1070, 190), (1070, 115), (1130, 115)], "read / write")
d.edge("e11", "egr", "tok", [(1010, 220), (1130, 220)], "token")

d.node("web", 1130, 585, 240, 55, ["Web console (Connect page)", "write-only secret field"], "grey", dashed=True)
d.edge("e14", "web", "sys", [(1130, 612), (1080, 612), (1080, 460), (1010, 460)], "PUT connection")
d.edge("e12", "egr", "api", [(1010, 250), (1070, 250), (1070, 330), (1130, 330)])

d.text("note", 30, 680, 1340, 30,
       "Proof: ArchUnit and Modulith rules at build time, plus a TRACE-level sentinel sweep of logs, exceptions, responses and tables (S9)")

d.write(sys.argv[1], "tesseract-c2-wormhole-core")
print("ok")
