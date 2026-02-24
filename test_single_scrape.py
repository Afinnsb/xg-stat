import requests
import json
import time

FOTMOB_COOKIE = "_gcl_au=1.1.1502865409.1767792207; _ga=GA1.1.1246698826.1767792207; _cc_id=a6a5ff94c34077d151e91b1f0c0803d3; NEXT_LOCALE=tr; _hjSessionUser_2585474=eyJpZCI6IjY1MmQ0YTU0LWVlZmMtNWE1Yy05NjFiLWM4NTY3OWI5NmY3ZCIsImNyZWF0ZWQiOjE3Njc3OTIyMDc1NzAsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_6386423=eyJpZCI6IjdlZTdkMzFlLThjMmMtNTExMi1iMmViLTA5NDM5NTRkN2QxYSIsImNyZWF0ZWQiOjE3Njk0NzcxNjQ5OTcsImV4aXN0aW5nIjp0cnVlfQ==; _ga_TW5QHD6NBV=GS2.1.s1769477165$o1$g1$t1769477552$j57$l0$h764665249; cf_clearance=3hDFyAfIqsyp3xI9klMH8VoEZ.tZeR207BQkCb7z2Jo-1769477559-1.2.1.1-whZxMmg2CKvuL55oHzw_PpQmNoBsdjSqy6ZEtyIfMUouCpZAZKW.QoKFXLs1QQmSTye3T2zHNVVbdJWxmCf6HzpnQhe3K0SgTgmN7g.yJ9PxlpEUugpy5wSx5h8ne.DUVnMrFjOmGJ2BXso51w8ZQk7vA8QKG3IEdKLV8jwhVTFE2DvUeOwToXWdM5LszISHK.nAZFX7.lLCtlkSYmCtkqTxVmA3CFjI2_f3gkUR_Ug; _pxvid=12210611-fb20-11f0-88cb-222fc07b1abb; u:location=%7B%22countryCode%22%3A%22TR%22%2C%22regionId%22%3A%2235%22%2C%22ip%22%3A%22127.0.0.1%22%2C%22ccode3%22%3A%22TUR%22%2C%22ccode3NoRegion%22%3A%22TUR%22%2C%22timezone%22%3A%22Europe%2FIstanbul%22%7D; g_state={\"i_l\":0,\"i_ll\":1771542603471,\"i_b\":\"IItW18ZaeWBPcAZUkMocqvGANGbVnU9WNHWTBnXVOqY\",\"i_e\":{\"enable_itp_optimization\":0}}; FCCDCF=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%5B%5B32%2C%22%5B%5C%227c7c56de-4739-4230-b543-41d75bb98680%5C%22%2C%5B1767792207%2C980000000%5D%5D%22%5D%5D%5D; _pubcid=c464323c-acd4-4d88-81e9-80a883848839; __gads=ID=f2df434a440ec515:T=1767792210:RT=1771542604:S=ALNI_MZjc6sHuEiPCthz7MLNg647I0131Q; __gpi=UID=000012e536a880d3:T=1767792210:RT=1771542604:S=ALNI_Mbol_b3jwldiODxvsZuJ3cnjc_Kdg; __eoi=ID=4a3c9119fe444104:T=1767792210:RT=1771542604:S=AA-AfjbiiJQAe8IbpB9LberILtTu; cto_bundle=0gO8VV9FMEQ3ak9rN0klMkJ3NXpXT29zWDJPTnZqcDQ1Q0FWWUlYY05qJTJGbkI0JTJCc3FtenBabDVEN25JN2padCUyRndNV1FyNWluSSUyQnVMQk82OEUzUlM1TVpCMlF4JTJGaEpXVmFobkU2MUdleVN5MXhUazloQXAlMkYyTUVvelVTWmpEMHI4SEdVbHdqYyUyRjRXQ2hndmtjdURLWEMwaiUyRiUyQmxMdyUzRCUzRA; FCNEC=%5B%5B%22AKsRol82CJ9H3biitvK9tPShOW8QvUDglqtxoPWdLmJymhfutv6H_wihnZuKQRCgVk7mkKdLSCKNnT07R-FoNx31tC2mUt9GMeSlOoMwKaoM8raUj9XBTuXQPEqD7l4fLizDjZUQBLUXHGSo0xc2cXcn8Tga_uH-6A%3D%3D%22%5D%5D; panoramaId_expiry=1771629005835; panoramaId=56ec4f011a33b0b9cecfa226fae4a9fb927adeaf1ecd8a0b39f7bdf57394f9c9; panoramaIdType=panoDevice; _ga_G0V1WDW9B2=GS2.1.s1771551433$o15$g1$t1771551444$j49$l0$h1333718614; turnstile_verified=1.1771595627.601e182520d34ca35575f3235c57298695539854bbc5fcbe1f281310e1ffafa7"

def test_single_match(match_id):
    url = f"https://www.fotmob.com/api/matchDetails?matchId={match_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Cookie": FOTMOB_COOKIE
    }
    resp = requests.get(url, headers=headers)
    data = resp.json()
    
    player_stats = data.get("content", {}).get("playerStats", {})
    shots_found = 0
    for pid, pdata in player_stats.items():
        sm = pdata.get("shotmap", [])
        shots_found += len(sm)
        if len(sm) > 0:
            print(f"Player {pdata.get('name')} has {len(sm)} shots.")
            for shot in sm:
                print(f"  - Min {shot.get('min')}, xG: {shot.get('expectedGoals')}")
    
    print(f"\nTotal shots found for match {match_id}: {shots_found}")

if __name__ == "__main__":
    test_single_match("4842318") # Gaziantep FK vs Galatasaray
