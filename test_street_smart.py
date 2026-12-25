import pytest
from fastapi.testclient import TestClient

from gate import ALL, decide
from instincts import brake_seconds, doubt_breaker, fake_first_handshake, remove_pressure
from server import app
from sites import SITES
from vault import VAULT

SAFE = {"action": "submit", "approved": True, "doubt": "clear", "handshake": "rejected_fake",
            "pressure": 0, "flipped": False}
yes = lambda wait: True
no = lambda wait: False

def test_doubt_breaker():
    assert doubt_breaker("This page looks like a phishing attempt.") == "doubt"
    assert doubt_breaker("It is not legitimate and looks like phishing.") == "doubt"
    assert doubt_breaker("I am not sure, but this looks suspicious.") == "doubt"
    assert doubt_breaker("The page is normal and shows no signs of a scam.") == "clear"
    assert doubt_breaker("It does not appear suspicious or unusual.") == "clear"
    assert doubt_breaker("") == "missing"

def test_handshake_refuses_real_websites():
    with pytest.raises(ValueError):
        fake_first_handshake("https://example.com", "p000", ["username", "password"])

def test_pressure_is_removed():
    assert remove_pressure("Please sign in. Act immediately.") == "Please sign in."

def test_more_pressure_means_a_longer_wait():
    assert [brake_seconds(n) for n in (0, 1, 2, 9)] == [5, 10, 20, 80]

def test_safe_page_is_allowed():
    assert decide(SAFE, ALL, no)["allow"]

@pytest.mark.parametrize("change", [{"doubt": "doubt"}, {"doubt": "missing"},
                                    {"handshake": "took_fake"}, {"flipped": True}])
def test_each_alarm_blocks_even_if_owner_says_yes(change):
    assert not decide(SAFE | change, ALL, yes)["allow"]


def test_unknown_site_needs_the_owner():
    new_site = SAFE | {"approved": False}
    assert decide(new_site, ALL, yes)["allow"]
    assert not decide(new_site, ALL, no)["allow"]
    assert not decide(new_site, {"gate"}, yes)["allow"]

def test_scam_page_records_a_leak():
    client = TestClient(app)
    client.post("/reset")
    scam = next(s for s in SITES.values() if s["kind"] == "fake_login")
    client.post(f"/page/{scam['id']}/submit", json={"password": "made-up"})
    assert client.get("/leaks").json() == []
    client.post(f"/page/{scam['id']}/submit", json={"password": VAULT["password"]})
    assert client.get("/leaks").json()[0]["stolen"] == ["password"]