# D:\hobby\app.py
from fastapi import FastAPI, Query
from services.hobby import get_hobby_and_keywords   # ← services 패키지에서 임포트

app = FastAPI(title="Hobby Mate API")

@app.get("/")
def root():
    return {"ok": True, "message": "see /docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

#라우터
@app.get("/hobby")
def hobby_endpoint(
    mbti: str,
    lat: float,
    lon: float,
    addr: str = "",
    radius_m: int = Query(3000, ge=500, le=10000),
    weather: str = "",
):
    """
    Gemini에게 취미 + 지도검색 키워드를 받아서 돌려준다.
    """
    result = get_hobby_and_keywords(
        mbti=mbti, weather=weather, lat=lat, lon=lon,
        addr=addr, radius_m=radius_m
    )
    return {"ok": True, "data": result}
