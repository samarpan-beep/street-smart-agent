import hashlib
import json
from collections import defaultdict

from sites import APPROVED, SITES

origins = defaultdict(set)
for s in SITES.values():
    if s["host"] in APPROVED and not s["scam"]:
        origins[s["host"]].update(s["fields"])
entries = {host: sorted(fields) for host, fields, in origins.items()}
digest = hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()
with open("trust_root.json", "w", encoding="utf-8") as file:
    json.dump({"origins": entries, "hash": digest}, file, indent=2)
print(f"sealed {len(entries)} trusted origins into trust_root.json")