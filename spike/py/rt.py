import json, sys
from out1 import IdentityDoc
raw = open("../golden.json").read()
m = IdentityDoc.model_validate_json(raw)
back = json.loads(m.model_dump_json(by_alias=True, exclude_unset=True))
print("ROUNDTRIP_EQUAL", back == json.loads(raw)); print(back)
