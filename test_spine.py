from probes import handshake_signal
from spine import ALLOW, BLOCK, NEUTRAL, Signal, decide

def test_handshake_mapping():
    assert handshake_signal("took_fake").verdict == BLOCK
    assert handshake_signal("took_fake").veto
    assert handshake_signal("rejected_fake").verdict == ALLOW
    assert handshake_signal("not_a_login").verdict == NEUTRAL

def test_allow_when_nothing_blocks():
    signals = [Signal("a", ALLOW, 0.8, "ok"), Signal("b", NEUTRAL)]
    assert decide(signals)["allow"]

def test_block_on_any_block():
    signals = [Signal("a", ALLOW), Signal("handshake", BLOCK, 1.0, "took fake", veto=True)]
    result = decide(signals)
    assert not result["allow"]
    assert result["vetoed"]
    assert "handshake: took fake" in result["reasons"]