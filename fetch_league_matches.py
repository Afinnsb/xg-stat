"""
Multi-League Match Extractor
===================================
Fetches played matches from FotMob API for a given league ID.
"""

import json
import sys
import os
import requests
import argparse

# User provided cookie
FOTMOB_COOKIE = 'NEXT_LOCALE=tr; u:location=%7B%22countryCode%22%3A%22TR%22%2C%22regionId%22%3A%2235%22%2C%22ip%22%3A%22127.0.0.1%22%2C%22ccode3%22%3A%22TUR%22%2C%22ccode3NoRegion%22%3A%22TUR%22%2C%22timezone%22%3A%22Europe%2FIstanbul%22%7D; _pubcid=fb4748c8-03b3-42db-b2ed-50ad37310d65; _cc_id=47f71e3ca40cce12ad0a9bf6d9e4fd68; panoramaId_expiry=1771633621585; _gcl_au=1.1.443658014.1771550222; _ga=GA1.1.1042068497.1771550222; _hjSessionUser_2585474=eyJpZCI6ImM1ZjhhYTBjLWNhZmEtNTJiYy1hN2RlLTVjMDRkYzczN2YyYSIsImNyZWF0ZWQiOjE3NzE1NDcyMTkwODIsImV4aXN0aW5nIjp0cnVlfQ==; cto_bundle=BM-gl19wZ3FDcVA1Q0xqMFpraUVYMjgzam5NJTJCQUtRbzRISlVDQ2FZViUyQktkNlhvNTlDRm9VRXJwVlNkZzZYWk1xNXhuYWZHZnc1QzBqU3l0Nk5Vdk8lMkZaWGVUNUd6UG9pZVNrQTZJSmt6VHhCcDVPUm96UVVZTmNOV2FOOERhMG8lMkJiZVhGVCUyRlltbkFxN2pZSGRrSmRibXg5U2NBJTNEJTNE; FCCDCF=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%5B%5B32%2C%22%5B%5C%22488acf5e-1e99-45bd-bb61-e9bdf8265683%5C%22%2C%5B1771547219%2C149000000%5D%5D%22%5D%5D%5D; __gads=ID=7eaff45759ec490a:T=1771547792:RT=1771609696:S=ALNI_MaULM1pynr-QXTJ3VDVxxJW8xqLtg; __gpi=UID=00001377497f6cda:T=1771547792:RT=1771609696:S=ALNI_MZ3VHme3VPIS5tvx2ijHFpiSeX1yg; __eoi=ID=791f0e511e569454:T=1771547792:RT=1771609696:S=AA-AfjZSasa8qCaBeDQ61Tag0IkL; turnstile_verified=1.1771609696.de27b3eb142397aae0a1b4928c88cbf5a73bd0f3fe594b0eb4a13c3a354ee93c; g_state={"i_l":1,"i_ll":1771609697553,"i_b":"TopxmQfAISd+Bio3f4qvXjvDjCxD7hJOfMeAo2uCxJ8","i_e":{"enable_itp_optimization":0},"i_p":1771610091669}; _hjSession_2585474=eyJpZCI6Ijg1N2Y1MWYzLWFmYzEtNDM3NS1iMGRiLTRhMzlhNzk3NzA5ZSIsImMiOjE3NzE2MDk2OTc2NDgsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MX0=; FCNEC=%5B%5B%22AKsRol-ib7ayiDM195yIQrpQMwX9RXeVa4PLSTlNdut1PbyRIA8ekOU3s2MJ-K2dam09kKZ2VlSs_ywZmSOj5-ITWgIVqzQTL-e7Xx9bSbHte3hEwugQyP9gmnUtB8g2fVyYSbhi6k4vIdbxjyzTpZrNPwcSRDUZHQ%3D%3D%22%5D%5D; _ga_G0V1WDW9B2=GS2.1.s1771609695$o3$g1$t1771609994$j60$l0$h1875351800'

def fetch_league_data(league_id, ccode3="TUR"):
    url = f"https://www.fotmob.com/api/data/leagues?id={league_id}&ccode3={ccode3}"
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Cookie": FOTMOB_COOKIE,
    })
    try:
        resp = session.get(url, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  ❌ Error: {e}")
        sys.exit(1)

def extract_played_matches(data):
    matches = []
    overview_matches = data.get("overview", {}).get("leagueOverviewMatches", [])
    for match in overview_matches:
        if match.get("notStarted", True) is True:
            continue
        matches.append({
            "match_id": match.get("id"),
            "home": {
                "name": match.get("home", {}).get("name"), 
                "score": match.get("home", {}).get("score"),
                "id": match.get("home", {}).get("id")
            },
            "away": {
                "name": match.get("away", {}).get("name"), 
                "score": match.get("away", {}).get("score"),
                "id": match.get("away", {}).get("id")
            },
            "round": match.get("roundName"),
        })
    return matches

def main():
    parser = argparse.ArgumentParser(description="Fetch played matches for a league.")
    parser.add_argument("--league", type=int, default=71, help="League ID (default: 71 for Süper Lig)")
    parser.add_argument("--name", type=str, default="Süper Lig", help="League name for the output file")
    parser.add_argument("--output", type=str, help="Output filename")
    args = parser.parse_args()

    print(f"\n  ⚽ Fetching matches for: {args.name} (ID: {args.league})")
    data = fetch_league_data(args.league)
    matches = extract_played_matches(data)

    if not matches:
        print("  ⚠️ No played matches found!")
        return

    output_name = args.output if args.output else f"matches_{args.league}.json"
    output_data = {
        "league": args.name,
        "league_id": args.league,
        "total_played": len(matches),
        "matches": matches,
    }

    with open(output_name, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"  ✅ Saved {len(matches)} matches to {output_name}")

if __name__ == "__main__":
    main()
