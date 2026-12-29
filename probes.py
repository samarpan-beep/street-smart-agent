from instincts import fake_first_handshake
from spine import ALLOW, BLOCK, NEUTRAL, Signal

def handshake_signal(result):
    if result == "took_fake":
        return Signal("handshake", BLOCK, 1.0, "page accepted a made-up login", veto=True)
    if result == "rejected_fake":
        return Signal("handshake", ALLOW, 0.8, "page rejected a made-up login")
    return Signal("handshake", NEUTRAL, 0.0, "no login form to test")

def run_handshake(base_url, site_id, fields):
    return handshake_signal(fake_first_handshake(base_url, site_id, fields))