import hashlib
import json

from spine import ALLOW, BLOCK, NEUTRAL
from trust import load_root, trust_signal

ROOT = {"beacon-bank.test": ["password", "username"]}

def test_trusted_expected_fields_allow():
    assert trust_signal("beacon-bank.test", ["username", "password"], ROOT).verdict == ALLOW

def test_trusted_over_collection_blocks():
    s = trust_signal("beacon-bank.test", ["username", "password", "card"], ROOT)
    assert s.verdict == BLOCK
    assert s.veto

def test_unknown_origin_neutral():
    assert trust_signal("evil.test", ["password"], ROOT).verdict == NEUTRAL

def test_integrity_check(tmp_path):
    entries = {"a.test": ["password"]}
    digest = hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()
    good = tmp_path / "root.json"
    good.write_text(json.dumps({"origins": entries, "hash": digest}))
    assert load_root(str(good)) == entries
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"origins": entries, "hash": "0" * 64}))
    try:
        load_root(str(bad))
        assert False
    except ValueError:
        pass