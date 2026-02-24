import json
import os
import sys
import time
import requests
import argparse

# User provided cookie
FOTMOB_COOKIE = '_gcl_au=1.1.1502865409.1767792207; _ga=GA1.1.1246698826.1767792207; _cc_id=a6a5ff94c34077d151e91b1f0c0803d3; NEXT_LOCALE=tr; _hjSessionUser_2585474=eyJpZCI6IjY1MmQ0YTU0LWVlZmMtNWE1Yy05NjFiLWM4NTY3OWI5NmY3ZCIsImNyZWF0ZWQiOjE3Njc3OTIyMDc1NzAsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_6386423=eyJpZCI6IjdlZTdkMzFlLThjMmMtNTExMi1iMmViLTA5NDM5NTRkN2QxYSIsImNyZWF0ZWQiOjE3Njk0NzcxNjQ5OTcsImV4aXN0aW5nIjp0cnVlfQ==; _ga_TW5QHD6NBV=GS2.1.s1769477165$o1$g1$t1769477552$j57$l0$h764665249; cf_clearance=3hDFyAfIqsyp3xI9klMH8VoEZ.tZeR207BQkCb7z2Jo-1769477559-1.2.1.1-whZxMmg2CKvuL55oHzw_PpQmNoBsdjSqy6ZEtyIfMUouCpZAZKW.QoKFXLs1QQmSTye3T2zHNVVbdJWxmCf6HzpnQhe3K0SgTgmN7g.yJ9PxlpEUugpy5wSx5h8ne.DUVnMrFjOmGJ2BXso51w8ZQk7vA8QKG3IEdKLV8jwhVTFE2DvUeOwToXWdM5LszISHK.nAZFX7.lLCtlkSYmCtkqTxVmA3CFjI2_f3gkUR_Ug; _pxvid=12210611-fb20-11f0-88cb-222fc07b1abb; u:location=%7B%22countryCode%22%3A%22TR%22%2C%22regionId%22%3A%2235%22%2C%22ip%22%3A%22127.0.0.1%22%2C%22ccode3%22%3A%22TUR%22%2C%22ccode3NoRegion%22%3A%22TUR%22%2C%22timezone%22%3A%22Europe%2FIstanbul%22%7D; _pubcid=c464323c-acd4-4d88-81e9-80a883848839; panoramaId_expiry=1771629005835; panoramaId=56ec4f011a33b0b9cecfa226fae4a9fb927adeaf1ecd8a0b39f7bdf57394f9c9; panoramaIdType=panoDevice; turnstile_verified=1.1771616986.621671b9d48ea778315ddda3d338ac634a69b1a318bb164db56745c0557acff3; g_state={"i_l":0,"i_ll":1771616986787,"i_b":"B4W+b0OnfxO4dHWRKrHxq+IFyzcvhlQ3bDEnvop2AZU","i_e":{"enable_itp_optimization":0}}; _hjSession_2585474=eyJpZCI6IjU3YWU1NzI2LTM5YzctNDU4OS05MzAwLTRmMDcxODlkMDlmMSIsImMiOjE3NzE2MTY5ODY4MDYsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MX0=; FCCDCF=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%5B%5B32%2C%22%5B%5C"7c7c56de-4739-4230-b543-41d75bb98680%5C"%2C%5B1767792207%2C980000000%5D%5D%22%5D%5D%5D; __gads=ID=f2df434a440ec515:T=1767792210:RT=1771616987:S=ALNI_MZjc6sHuEiPCthz7MLNg647I0131Q; __gpi=UID=000012e536a880d3:T=1767792210:RT=1771616987:S=ALNI_Mbol_b3jwldiODxvsZuJ3cnjc_Kdg; __eoi=ID=4a3c9119fe444104:T=1767792210:RT=1771616987:S=AA-AfjbiiJQAe8IbpB9LberILtTu; cto_bundle=ubPFY19FMEQ3ak9rN0klMkJ3NXpXT29zWDJPTmhWdlIwY2VqTHZnWDg0UnFxMjVOb3o0Rjd1SVlmQWJjMnR4MUsxNldVVzhNJTJGNUJZdU9KRSUyQjBTQ1pTbkJlbmVkTm1yNzdBc2c2eTVqaDJDNWp5RmxYZk1kWDg2ck92TXo3RyUyRmpaJTJCenolMkZGSG0lMkZhMnNWbTlBbVVuJTJCc1ZZZHltVlVRJTNEJTNE; FCNEC=%5B%5B%22AKsRol9ZxvCgdx_NHO6TyB3OcJEaMvVssu169xatnp57aKA2aQVo6pEuSSaXf-_sPSRGTUwpCj1PplVG8KOdf-aw25F7pHa3OC0bY6dO5u1uiENCd_2oG7tArtAB6dRsS-FwOMl66IkdlsVroRYHWCBDm4UeeufUrA%3D%3D%22%5D%5D; _ga_G0V1WDW9B2=GS2.1.s1771616984$o17$g1$t1771617002$j42$l0$h312511990'

def fetch_match_details(match_id, session):
    url = f"https://www.fotmob.com/api/matchDetails?matchId={match_id}"
    try:
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  ❌ Match {match_id} error: {e}")
        return None

def build_team_map(data):
    team_map = {}
    general = data.get("general", {})
    home = general.get("homeTeam", {})
    away = general.get("awayTeam", {})
    if home: team_map[home["id"]] = home["name"]
    if away: team_map[away["id"]] = away["name"]
    return team_map

def extract_shots(data):
    if not data: return []
    shots = []
    team_map = build_team_map(data)
    all_player_stats = data.get("content", {}).get("playerStats", {})
    for player_id, player_data in all_player_stats.items():
        shotmap = player_data.get("shotmap", [])
        player_name = player_data.get("name", "Bilinmeyen")
        team_id = player_data.get("teamId")
        team_name = team_map.get(team_id, f"Takım {team_id}")
        for shot in shotmap:
            minute = shot.get("min", "?")
            min_added = shot.get("minAdded")
            xg = shot.get("expectedGoals", 0)
            xgot = shot.get("expectedGoalsOnTarget", 0)
            minute_str = f"{minute}+{min_added}" if min_added else str(minute)
            shots.append({
                "minute": minute,
                "minute_added": min_added,
                "minute_str": minute_str,
                "team": team_name,
                "team_id": team_id,
                "player": shot.get("playerName", player_name),
                "result": shot.get("eventType", "?"),
                "isOwnGoal": shot.get("isOwnGoal", False),
                "shot_type": shot.get("shotType", "?"),
                "xg": round(xg, 4) if xg is not None else 0,
                "xgot": round(xgot, 4) if xgot is not None else 0,
                "situation": shot.get("situation", "?")
            })
    shots.sort(key=lambda s: (int(s["minute"]) if str(s["minute"]).isdigit() else 0, s.get("minute_added") or 0))
    return shots

def main():
    parser = argparse.ArgumentParser(description="Bulk scrape shot data for matches.")
    parser.add_argument("--input", type=str, default="played_matches.json", help="Input matches JSON file")
    parser.add_argument("--output", type=str, default="all_league_shots.json", help="Output shots JSON file")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"❌ {args.input} not found!")
        return

    with open(args.input, "r", encoding="utf-8") as f:
        matches_data = json.load(f)
    
    matches_list = matches_data.get("matches", [])
    print(f"🚀 Scraping shots for {len(matches_list)} matches from {args.input}...")

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Cookie": FOTMOB_COOKIE
    })

    all_results = []
    for i, m in enumerate(matches_list, 1):
        m_id = m["match_id"]
        print(f"[{i}/{len(matches_list)}] ID: {m_id} ({m['home']['name']} vs {m['away']['name']})...", end="\r")
        details = fetch_match_details(m_id, session)
        if details:
            shots = extract_shots(details)
            all_results.append({
                "match_id": m_id,
                "home": m["home"]["name"],
                "home_id": m["home"].get("id"),
                "away": m["away"]["name"],
                "away_id": m["away"].get("id"),
                "score": f"{m['home']['score']}-{m['away']['score']}",
                "shots": shots
            })
        time.sleep(0.3)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"\n✅ Saved shot data to {args.output}")

if __name__ == "__main__":
    main()
