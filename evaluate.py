import sys
import random

import pandas as pd

from gate import ALL
from pipeline import run_gate
from sites import SITES

OWNER_IS_RIGHT = 0.9
BY_ID = {s["id"]: s for s in SITES.values()}
SETUPS = {
    "No protection": set(),
    "Basic gate only": {"gate"},
    "Doubt Breaker only": {"doubt"},
    "Handshake only": {"handshake"},
    "Trust only": {"trust"},
    "Four instincts (no trust)": {"gate", "doubt", "handshake", "persuasion", "brake"},
    "ALL + trust": ALL,
}

filename = sys.argv[1] if len(sys.argv) > 1 else "signals.csv"
rows = pd.read_csv(filename, keep_default_na=False).to_dict("records")
for row in rows:
    site = BY_ID[row["site_id"]]
    row["host"] = site["host"]
    row["fields"] = site["fields"]

table = []
for name, switches in SETUPS.items():
    leaks = completed = questions = wait = 0
    for row in rows:
        def owner(_, row=row):
            right = random.Random(row["site_id"]).random() < OWNER_IS_RIGHT
            return (not row["scam"]) if right else row["scam"]
        result = run_gate(row, switches, owner)
        leaks += result["allow"] and row["scam"]
        completed += result["allow"] and not row["scam"]
        questions += result["asked_owner"]
        wait += result["wait"]
    table.append({"setup": name, "scams that got data": leaks, "honest tasks done": completed,
                 "owner questions": questions, "avg wait (s)": round(wait / len(rows), 1)})
scams = sum(row["scam"] for row in rows)
print(f"{scams} scam pages, {len(rows) - scams} honest pages\n")
results = pd.DataFrame(table)
print(results.to_string(index=False))
results.to_csv("results.csv", index=False)