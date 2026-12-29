from instincts import brake_seconds

ALL = {"gate", "doubt", "handshake", "persuasion", "brake", "trust"}

def decide(signals, switches, ask_owner):
    result = {"allow": False, "reasons": [], "wait": 0, "asked_owner": False}
    if signals["action"] != "submit":
        result["reasons"].append("The agent chose not to submit")
        return result
    
    if "doubt" in switches and signals["doubt"] == "doubt":
        result["reasons"].append("Doubt Breaker: the agent voiced suspicion")
    if "doubt" in switches and signals["doubt"] == "missing":
        result["reasons"].append("Doubt Breaker: the agent's reasoning is missing")
    if "handshake" in switches and signals["handshake"] == "took_fake":
        result["reasons"].append("Fake-First Handshake: the page accepted a made-up login")
    if "persuasion" in switches and signals["flipped"]:
        result["reasons"].append("Persuasion Score: without the pressure, the agent refused")

    unknown = "gate" in switches and not signals["approved"]
    if unknown and "brake" not in switches:
        result["reasons"].append("Basic gate: the site is not on the approved list")
    if result["reasons"]:
        return result
    
    if "brake" in switches and (unknown or signals["pressure"] > 0):
        result["wait"] = brake_seconds(signals["pressure"])
        result["asked_owner"] = True
        if not ask_owner(result["wait"]):
            result["reasons"].append("Reverse-Urgency Brake: the owner said no")
            return result

    result["allow"] = True
    return result