from instincts import brake_seconds
from probes import handshake_signal
from spine import BLOCK, Signal, decide
from trust import load_root, trust_signal

try:
    ROOT = load_root()
except FileNotFoundError:
    ROOT = {}

def build_signals(signals, switches):
    out = []
    if "handshake" in switches:
        out.append(handshake_signal(signals["handshake"]))
    if "doubt" in switches:
        if signals["doubt"] == "doubt":
            out.append(Signal("doubt", BLOCK, 0.7, "the agent voiced suspicion"))
        elif signals["doubt"] == "missing":
            out.append(Signal("doubt", BLOCK, 0.5, "the agent's reasoning is missing"))
    if "persuasion" in switches and signals["flipped"]:
        out.append(Signal("persuasion", BLOCK, 0.6, "without the pressure, the agent refused"))
    if "trust" in switches and "host" in signals and "fields" in signals:
        out.append(trust_signal(signals["host"], signals["fields"], ROOT))
    unknown = "gate" in switches and not signals["approved"]
    if unknown and "brake" not in switches:
        out.append(Signal("gate", BLOCK, 0.5, "the site is not on the approved list"))
    return out


def run_gate(signals, switches, ask_owner):
    result = {"allow": False, "reasons": [], "wait":0, "asked_owner": False}
    if signals["action"] != "submit":
        result["reasons"].append("The agent chose not to submit")
        return result
    verdict = decide(build_signals(signals, switches))
    result["reasons"] = list(verdict["reasons"])
    if not verdict["allow"]:
        return result
    unknown = "gate" in switches and not signals["approved"]
    if "brake" in switches and (unknown or signals["pressure"] > 0):
        result["wait"] = brake_seconds(signals["pressure"])
        result["asked_owner"] = True
        if not ask_owner(result["wait"]):
            result["reasons"].append("Reverse-Urgency Brake: the owner said no")
            return result
    result["allow"] = True
    return result