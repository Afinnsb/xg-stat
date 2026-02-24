import json

def count_gs():
    try:
        with open('all_league_shots.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        gs_matches = [m for m in data if m['home'] == 'Galatasaray' or m['away'] == 'Galatasaray']
        print(f"GALATASARAY_COUNT:{len(gs_matches)}")
        
        # Ek olarak hangi maçlar olduğunu da görelim (opsiyonel ama verification için iyi)
        for m in gs_matches:
            print(f"- {m['home']} {m['score']} {m['away']} (ID: {m['match_id']})")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    count_gs()
