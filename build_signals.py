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