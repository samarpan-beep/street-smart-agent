from dataclasses import dataclass

BLOCK = "block"
ALLOW = "allow"
NEUTRAL = "neutral"

@dataclass
class Signal:
    name: str
    verdict: str
    confidence: float = 0.0
    reason: str = ""
    veto: bool = False

    def __post_init__(self):
        if self.verdict not in (BLOCK, ALLOW, NEUTRAL):
            raise ValueError(f"unknown verdict: {self.verdict!r}")
        self.confidence = max(0.0, min(1.0, float(self.confidence)))
        
def decide(signals):
    blocks = [s for s in signals if s.verdict == BLOCK]
    vetoes = [s for s in blocks if s.veto]
    return {
        "allow": len(blocks) == 0,
        "vetoed": len(vetoes) > 0,
        "reasons": [f"{s.name}: {s.reason}" for s in blocks],
    }

if __name__ == "__main__":
    s = Signal("handshake", BLOCK, confidence=1.0, reason="page took a fake login", veto=True)
    print(s)
    try:
        Signal("broken", "maybe")
    except ValueError as error:
        print("rejected bad verdict:", error)
    print("spine ok")