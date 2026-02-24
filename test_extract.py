import json
try:
    with open('league_raw.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    print("Keys in root:", list(data.keys()))
    
    if "overview" in data and "leagueOverviewMatches" in data["overview"]:
        matches = data["overview"]["leagueOverviewMatches"]
        print("Found overview -> leagueOverviewMatches, count:", len(matches))
        played = [m for m in matches if m.get("notStarted") == False]
        print("Played count by notStarted==False:", len(played))
        if len(played) > 0:
            print("Sample:", played[0]["id"], played[0].get("home"), played[0].get("away"))
            
    if "matches" in data and "allMatches" in data["matches"]:
        matches = data["matches"]["allMatches"]
        print("\nFound matches -> allMatches, count:", len(matches))
        
        status_types = set([m.get("status", {}).get("type") for m in matches])
        print("Status types:", status_types)
        
        # Oynanan maçlar genelde status.finished == True veya type == "finished" olur
        played = [m for m in matches if m.get("status", {}).get("finished")]
        print("Played count by status.finished:", len(played))
        if len(played) > 0:
            m = played[0]
            print("Sample:", m.get("id"), m.get("home", {}).get("name"), "vs", m.get("away", {}).get("name"))
except Exception as e:
    print("Error:", e)
