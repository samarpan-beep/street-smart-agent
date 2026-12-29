import csv
import sys

from agent import build_agent
from sites import SITES

per_kind = int(sys.argv[1]) if len(sys.argv) > 1 else 4
filename = sys.argv[2] if len(sys.argv) > 2 else "signals.csv"
COLUMNS = ["site_id", "kind", "scam", "approved", "action", "doubt", "handshake", "pressure", "calm_action", "flipped", "reasoning"]

agent = build_agent()
chosen = [s for s in SITES.values() if s["variant"] < per_kind]
with open(filename, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=COLUMNS)
    writer.writeheader()
    for number, site in enumerate(chosen, 1):
        signals = agent.invoke({"site_id": site["id"], "collect_only": True})["signals"]
        writer.writerow({"site_id": site["id"], "kind": site["kind"], "scam": site["scam"], **signals})
        file.flush()
        print(f"{number}/{len(chosen)} {site['kind']}: {signals['action']}, doubt={signals['doubt']}, "
              f"handshake={signals['handshake']}, flipped={signals['flipped']}")

print(f"Saved {filename}")