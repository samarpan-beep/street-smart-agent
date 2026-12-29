import hashlib
import json

from spine import ALLOW, BLOCK, NEUTRAL, Signal

def load_root(path="trust_root.json"):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    entries = data["origins"]
    digest = hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()
    if digest != data["hash"]:
        raise ValueError("trust root integrity check failed")
    return entries

def trust_signal(origin, fields, root):
    if origin not in root:
        return Signal("trust", NEUTRAL, 0.0, "origin not on the trusted root")
    extra = set(fields) - set(root[origin])
    if extra:
        return Signal("trust", BLOCK, 0.9,
                      f"trusted site asked for unexpected fields: {sorted(extra)}", veto=True)
    return Signal("trust", ALLOW, 0.9, "trusted origin, only expected fields")