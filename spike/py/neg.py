from out1 import IdentityDoc
import json
g=json.load(open("../golden.json"))
def t(name, f):
    try: IdentityDoc.model_validate(f(dict(g))); print(name,"ACCEPTED")
    except Exception as e: print(name,"rejected")
t("extra", lambda d:{**d,"x":1})
t("nickname-null", lambda d:{**d,"nickname":None})
t("missing-managerId", lambda d:{k:v for k,v in d.items() if k!="managerId"})
t("naive-datetime", lambda d:{**d,"observedAt":"2026-11-24T10:15:30"})
t("bad-slug", lambda d:{**d,"id":"A"})
t("bad-kind", lambda d:{**d,"principal":{"kind":"robot"}})
