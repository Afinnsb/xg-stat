"""
Maç Şut Verisi Çıkarıcı (xG & xGOT)
=====================================
FotMob API'den maç verisini çeker ve tüm şutları dakika sırasına göre listeler.
Her şut için: Dakika, Takım, Oyuncu, Şut Tipi, Sonuç, xG ve xGOT bilgisi verilir.

Çalıştırıldığında kullanıcıdan FotMob maç ID'sini ister.
"""

import json
import sys
import os

# Takım ID → İsim eşleştirmesi, JSON'dan dinamik olarak okunur
TEAM_MAP = {}


def load_match_data(filepath: str) -> dict:
    """matchDetails.json dosyasını okur."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_match_data(match_id: str) -> dict:
    """FotMob API'den maç verisini çeker."""
    import requests
    
    url = f"https://www.fotmob.com/api/matchDetails?matchId={match_id}"
    
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.fotmob.com/",
        "Origin": "https://www.fotmob.com",
        "Cookie": "_gcl_au=1.1.1502865409.1767792207; _ga=GA1.1.1246698826.1767792207; _cc_id=a6a5ff94c34077d151e91b1f0c0803d3; NEXT_LOCALE=tr; _hjSessionUser_2585474=eyJpZCI6IjY1MmQ0YTU0LWVlZmMtNWE1Yy05NjFiLWM4NTY3OWI5NmY3ZCIsImNyZWF0ZWQiOjE3Njc3OTIyMDc1NzAsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_6386423=eyJpZCI6IjdlZTdkMzFlLThjMmMtNTExMi1iMmViLTA5NDM5NTRkN2QxYSIsImNyZWF0ZWQiOjE3Njk0NzcxNjQ5OTcsImV4aXN0aW5nIjp0cnVlfQ==; _ga_TW5QHD6NBV=GS2.1.s1769477165$o1$g1$t1769477552$j57$l0$h764665249; cf_clearance=3hDFyAfIqsyp3xI9klMH8VoEZ.tZeR207BQkCb7z2Jo-1769477559-1.2.1.1-whZxMmg2CKvuL55oHzw_PpQmNoBsdjSqy6ZEtyIfMUouCpZAZKW.QoKFXLs1QQmSTye3T2zHNVVbdJWxmCf6HzpnQhe3K0SgTgmN7g.yJ9PxlpEUugpy5wSx5h8ne.DUVnMrFjOmGJ2BXso51w8ZQk7vA8QKG3IEdKLV8jwhVTFE2DvUeOwToXWdM5LszISHK.nAZFX7.lLCtlkSYmCtkqTxVmA3CFjI2_f3gkUR_Ug; _pxvid=12210611-fb20-11f0-88cb-222fc07b1abb; u:location=%7B%22countryCode%22%3A%22TR%22%2C%22regionId%22%3A%2235%22%2C%22ip%22%3A%22127.0.0.1%22%2C%22ccode3%22%3A%22TUR%22%2C%22ccode3NoRegion%22%3A%22TUR%22%2C%22timezone%22%3A%22Europe%2FIstanbul%22%7D; g_state={\"i_l\":0,\"i_ll\":1771542603471,\"i_b\":\"IItW18ZaeWBPcAZUkMocqvGANGbVnU9WNHWTBnXVOqY\",\"i_e\":{\"enable_itp_optimization\":0}}; FCCDCF=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%5B%5B32%2C%22%5B%5C%227c7c56de-4739-4230-b543-41d75bb98680%5C%22%2C%5B1767792207%2C980000000%5D%5D%22%5D%5D%5D; _pubcid=c464323c-acd4-4d88-81e9-80a883848839; __gads=ID=f2df434a440ec515:T=1767792210:RT=1771542604:S=ALNI_MZjc6sHuEiPCthz7MLNg647I0131Q; __gpi=UID=000012e536a880d3:T=1767792210:RT=1771542604:S=ALNI_Mbol_b3jwldiODxvsZuJ3cnjc_Kdg; __eoi=ID=4a3c9119fe444104:T=1767792210:RT=1771542604:S=AA-AfjbiiJQAe8IbpB9LberILtTu; cto_bundle=0gO8VV9FMEQ3ak9rN0klMkJ3NXpXT29zWDJPTnZqcDQ1Q0FWWUlYY05qJTJGbkI0JTJCc3FtenBabDVEN25JN2padCUyRndNV1FyNWluSSUyQnVMQk82OEUzUlM1TVpCMlF4JTJGaEpXVmFobkU2MUdleVN5MXhUazloQXAlMkYyTUVvelVTWmpEMHI4SEdVbHdqYyUyRjRXQ2hndmtjdURLWEMwaiUyRiUyQmxMdyUzRCUzRA; FCNEC=%5B%5B%22AKsRol82CJ9H3biitvK9tPShOW8QvUDglqtxoPWdLmJymhfutv6H_wihnZuKQRCgVk7mkKdLSCKNnT07R-FoNx31tC2mUt9GMeSlOoMwKaoM8raUj9XBTuXQPEqD7l4fLizDjZUQBLUXHGSo0xc2cXcn8Tga_uH-6A%3D%3D%22%5D%5D; panoramaId_expiry=1771629005835; panoramaId=56ec4f011a33b0b9cecfa226fae4a9fb927adeaf1ecd8a0b39f7bdf57394f9c9; panoramaIdType=panoDevice; _hjSession_2585474=eyJpZCI6ImFkNWM2MWViLWEzNjMtNDRmMy05MWI2LTNjOTQ0Y2UwNTAzZSIsImMiOjE3NzE1NDU4NzQ0OTgsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MH0=; _ga_G0V1WDW9B2=GS2.1.s1771545875$o14$g1$t1771545880$j55$l0$h75125344; turnstile_verified=1.1771545908.cf12ab6194f3b17f60feb9899caf2fa25ad439a8193daf05069432cea1d8496a",
    })
    
    try:
        resp = session.get(url, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"  ❌ HTTP Hatası: {e}")
    except Exception as e:
        print(f"  ❌ Bağlantı hatası: {e}")
    
    sys.exit(1)


def build_team_map(data: dict) -> dict:
    """JSON'dan takım ID → isim eşleştirmesini oluşturur."""
    team_map = {}
    general = data.get("general", {})
    home = general.get("homeTeam", {})
    away = general.get("awayTeam", {})
    if home:
        team_map[home["id"]] = home["name"]
    if away:
        team_map[away["id"]] = away["name"]
    return team_map


def extract_all_shots(data: dict) -> list:
    """
    Tüm oyuncuların shotmap verilerinden şutları çıkarır.
    Her şut için düzenli bir sözlük döndürür.
    """
    shots = []
    player_stats = data.get("content", {}).get("matchFacts", {}).get("playerOfTheMatch", {})
    
    # Tüm oyuncu istatistiklerinden shotmap verilerini topla
    all_player_stats = data.get("content", {}).get("playerStats", {})
    
    for player_id, player_data in all_player_stats.items():
        shotmap = player_data.get("shotmap", [])
        player_name = player_data.get("name", "Bilinmeyen")
        team_id = player_data.get("teamId")
        team_name = TEAM_MAP.get(team_id, f"Takım {team_id}")
        
        for shot in shotmap:
            minute = shot.get("min", "?")
            min_added = shot.get("minAdded")
            event_type = shot.get("eventType", "?")
            shot_type = shot.get("shotType", "?")
            xg = shot.get("expectedGoals", 0)
            xgot = shot.get("expectedGoalsOnTarget", 0)
            situation = shot.get("situation", "?")
            is_on_target = shot.get("isOnTarget", False)
            is_blocked = shot.get("isBlocked", False)
            is_from_inside_box = shot.get("isFromInsideBox", False)
            
            # Dakika gösterimi
            if min_added:
                minute_str = f"{minute}+{min_added}"
            else:
                minute_str = str(minute)
            
            # Sonuç Türkçe karşılıkları
            result_map = {
                "Goal": "⚽ GOL",
                "AttemptSaved": "🧤 Kurtarış",
                "Miss": "❌ Iskalama",
                "BlockedShot": "🚫 Blok",
            }
            result = result_map.get(event_type, event_type)
            
            # Şut tipi Türkçe karşılıkları
            shot_type_map = {
                "RightFoot": "Sağ Ayak",
                "LeftFoot": "Sol Ayak",
                "Header": "Kafa",
            }
            shot_type_tr = shot_type_map.get(shot_type, shot_type)
            
            # Durumu Türkçe karşılıkları
            situation_map = {
                "RegularPlay": "Açık Oyun",
                "FromCorner": "Korner",
                "SetPiece": "Duran Top",
                "FreeKick": "Serbest Vuruş",
                "FastBreak": "Kontra Atak",
                "ThrowInSetPiece": "Taç Atışı",
                "Penalty": "Penaltı",
                "DirectFreekick": "Direkt Serbest Vuruş",
            }
            situation_tr = situation_map.get(situation, situation)
            
            shots.append({
                "minute": minute,
                "minute_added": min_added,
                "minute_str": minute_str,
                "team": team_name,
                "team_id": team_id,
                "player": shot.get("playerName", player_name),
                "result": result,
                "event_type": event_type,
                "shot_type": shot_type_tr,
                "xg": round(xg, 4),
                "xgot": round(xgot, 4),
                "situation": situation_tr,
                "is_on_target": is_on_target,
                "is_blocked": is_blocked,
                "is_from_inside_box": is_from_inside_box,
                "period": shot.get("period", "?"),
            })
    
    # Dakikaya göre sırala
    shots.sort(key=lambda s: (s["minute"], s.get("minute_added") or 0))
    return shots


def print_shots_table(shots: list, match_info: dict):
    """Şutları güzel bir tablo formatında yazdırır."""
    home = match_info.get("general", {}).get("homeTeam", {}).get("name", "Ev Sahibi")
    away = match_info.get("general", {}).get("awayTeam", {}).get("name", "Deplasman")
    score = match_info.get("header", {}).get("status", {}).get("scoreStr", "? - ?")
    match_name = match_info.get("general", {}).get("matchName", "")
    league = match_info.get("general", {}).get("leagueName", "")
    
    print("=" * 110)
    print(f"  ⚽ {home} {score} {away}")
    print(f"  🏆 {league}")
    print("=" * 110)
    print()
    print(f"  {'Dk':<8} {'Takım':<22} {'Oyuncu':<25} {'Sonuç':<16} {'Şut Tipi':<12} {'xG':<8} {'xGOT':<8} {'Durum'}")
    print("  " + "-" * 106)
    
    total_home_xg = 0
    total_away_xg = 0
    total_home_xgot = 0
    total_away_xgot = 0
    home_id = match_info.get("general", {}).get("homeTeam", {}).get("id")
    
    for shot in shots:
        is_home = shot["team_id"] == home_id
        if is_home:
            total_home_xg += shot["xg"]
            total_home_xgot += shot["xgot"]
        else:
            total_away_xg += shot["xg"]
            total_away_xgot += shot["xgot"]
        
        print(f"  {shot['minute_str']:<8} {shot['team']:<22} {shot['player']:<25} {shot['result']:<16} {shot['shot_type']:<12} {shot['xg']:<8.4f} {shot['xgot']:<8.4f} {shot['situation']}")
    
    print("  " + "-" * 106)
    print(f"\n  📊 Toplam xG:    {home} {total_home_xg:.2f} - {total_away_xg:.2f} {away}")
    print(f"  📊 Toplam xGOT:  {home} {total_home_xgot:.2f} - {total_away_xgot:.2f} {away}")
    print(f"  📊 Toplam Şut:   {home} {sum(1 for s in shots if s['team_id'] == home_id)} - {sum(1 for s in shots if s['team_id'] != home_id)} {away}")
    print()


def save_shots_json(shots: list, match_info: dict, output_path: str):
    """Şut verilerini JSON formatında kaydeder."""
    home = match_info.get("general", {}).get("homeTeam", {})
    away = match_info.get("general", {}).get("awayTeam", {})
    home_id = home.get("id")
    
    output = {
        "match": {
            "home": home.get("name", "?"),
            "away": away.get("name", "?"),
            "score": match_info.get("header", {}).get("status", {}).get("scoreStr", "?"),
            "league": match_info.get("general", {}).get("leagueName", ""),
            "date": match_info.get("general", {}).get("matchTimeUTC", ""),
        },
        "summary": {
            "home_xg": round(sum(s["xg"] for s in shots if s["team_id"] == home_id), 4),
            "away_xg": round(sum(s["xg"] for s in shots if s["team_id"] != home_id), 4),
            "home_xgot": round(sum(s["xgot"] for s in shots if s["team_id"] == home_id), 4),
            "away_xgot": round(sum(s["xgot"] for s in shots if s["team_id"] != home_id), 4),
            "home_shots": sum(1 for s in shots if s["team_id"] == home_id),
            "away_shots": sum(1 for s in shots if s["team_id"] != home_id),
        },
        "shots": [
            {
                "minute": s["minute_str"],
                "team": s["team"],
                "player": s["player"],
                "result": s["event_type"],
                "shot_type": s["shot_type"],
                "xg": s["xg"],
                "xgot": s["xgot"],
                "situation": s["situation"],
                "on_target": s["is_on_target"],
                "blocked": s["is_blocked"],
                "inside_box": s["is_from_inside_box"],
                "period": s["period"],
            }
            for s in shots
        ],
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ Şut verileri kaydedildi: {output_path}")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    print()
    print("=" * 60)
    print("  ⚽ Maç Şut Verisi Çıkarıcı (xG & xGOT)")
    print("  📡 Kaynak: FotMob API")
    print("=" * 60)
    print()
    
    # Kullanıcıdan maç ID'sini iste
    match_id = input("  🔢 FotMob Maç ID'sini girin: ").strip()
    
    if not match_id:
        print("  ❌ Maç ID'si boş olamaz!")
        sys.exit(1)
    
    if not match_id.isdigit():
        print("  ❌ Maç ID'si sadece rakamlardan oluşmalıdır!")
        sys.exit(1)
    
    # API'den veri çek
    print(f"\n  🔄 FotMob API'den maç verisi çekiliyor (ID: {match_id})...")
    data = fetch_match_data(match_id)
    
    # Ham veriyi matchDetails.json olarak kaydet
    details_path = os.path.join(script_dir, "matchDetails.json")
    with open(details_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  ✅ Ham veri kaydedildi: matchDetails.json")
    
    # Takım haritasını oluştur
    global TEAM_MAP
    TEAM_MAP = build_team_map(data)
    
    # Şutları çıkar
    shots = extract_all_shots(data)
    
    if not shots:
        print("  ⚠️ Hiç şut verisi bulunamadı!")
        sys.exit(0)
    
    # Tabloyu yazdır
    print()
    print_shots_table(shots, data)
    
    # JSON olarak kaydet
    output_path = os.path.join(script_dir, "shots_output.json")
    save_shots_json(shots, data, output_path)


if __name__ == "__main__":
    main()
