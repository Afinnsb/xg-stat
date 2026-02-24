import json

with open("shots_premier.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for m in data:
    if "shots" in m and len(m["shots"]) > 0:
        print(f"Match: {m['home']} vs {m['away']}")
        print(f"First shot type: {type(m['shots'][0])}")
        print(f"First shot keys: {list(m['shots'][0].keys()) if isinstance(m['shots'][0], dict) else 'not dict'}")
        if isinstance(m['shots'][0], dict):
            print(f"Team ID in shot: {m['shots'][0].get('team_id')} vs Team name in shot: {m['shots'][0].get('team')}")
        break
