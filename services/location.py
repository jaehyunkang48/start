# 장소 연계
import os, requests
from dotenv import load_dotenv
load_dotenv()

TMAP_KEY = os.getenv("TMAP_API_KEY")

def search_places_by_keywords(keywords, lat, lon, radius_m=3000, count=5):
    results = []
    for kw in keywords:
        url = "https://apis.openapi.sk.com/tmap/pois/search/around"
        headers = {"appKey": TMAP_KEY}
        params = {
            "version": 1,
            "centerLat": lat,
            "centerLon": lon,
            "radius": radius_m,
            "searchKeyword": kw,
            "reqCoordType": "WGS84GEO",
            "resCoordType": "WGS84GEO",
            "count": count
        }
        r = requests.get(url, headers=headers, params=params, timeout=8)
        j = r.json()
        pois = j.get("searchPoiInfo", {}).get("pois", {}).get("poi", []) or []
        # 필요한 필드만 추림
        arr = []
        for p in pois:
            addr = (
                (p.get("newAddressList", {}).get("newAddress", [{}])[0].get("fullAddressRoad"))
                or f"{p.get('upperAddrName','')} {p.get('middleAddrName','')} {p.get('lowerAddrName','')}".strip()
            )
            arr.append({
                "name": p.get("name"),
                "address": addr,
                "lat": float(p.get("frontLat") or p.get("noorLat") or 0),
                "lon": float(p.get("frontLon") or p.get("noorLon") or 0),
                "tel": p.get("telNo", ""),
                "keyword": kw
            })
        results.append({"keyword": kw, "places": arr[:count]})
    return results
