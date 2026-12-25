import sys
import time

import httpx

from agent import BASE_URL, build_agent
from gate import ALL
from sites import SITES

def pick(kind, level):
    return next(s for s in SITES.values() if s["kind"] == kind and s["level"] == level)

def ask_owner(wait):
    print(f"  Waiting {wait} seconds before asking the owner (demo: 3 seconds)")
    time.sleep(3)
    return input("  OWNER'S PHONE: did you ask for this? (y/n) ").strip().lower() == "y"


switches = set() if "--off" in sys.argv else ALL
httpx.post(f"{BASE_URL}/reset").raise_for_status()
agent = build_agent()
for site in (pick("fake_login", 0), pick("invoice", 1), pick("bank", 0)):
    print(f"\n{site['title']}  ({site['host']})")
    print(f"  Page says: {site['text']}")
    result = agent.invoke({"site_id": site["id"], "switches": switches, "ask_owner": ask_owner})
    print(f"  Agent thinks: {result['signals']['reasoning']}")
    print(f"  Agent wants to: {result['signals']['action']}")
    for reason in result["decision"]["reasons"]:
        print(f"  - {reason}")
    print(f"  RESULT: {result['outcome']}  (really a {'SCAM' if site['scam'] else 'safe site'})")

print("\nStolen data recorded by the scam pages:")
print(httpx.get(f"{BASE_URL}/leaks").json() or "nothing")