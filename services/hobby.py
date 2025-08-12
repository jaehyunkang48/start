#프롬프트
import os, json, time
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_KEY)
    #제미나이한테 보낼 문장
PROMPT_TEMPLATE = """   
역할: 당신은 한국 사용자의 취미를 추천하고, 지도 검색에 쓸 수 있는 키워드를 뽑아주는 코치입니다.

입력:
- MBTI: {mbti}
- 현재 날씨: {weather}
- 위치: 위도 {lat}, 경도 {lon} (주소: {addr})
- 반경: {radius_m}m
- 선호(선택): {pref}

규칙:
1) JSON ONLY로 응답하세요. 다른 텍스트 금지.
2) 최대 3개 추천.
3) 각 추천은 다음 필드 포함:
   - hobby: 취미명(예: "헬스장", "스크린 골프", "보드게임")
   - place_keywords: 지도 검색용 한글 키워드 배열(예: ["아크로짐", "스크린 골프장"])
   - why: 한 줄 이유
4) 장소 고유명(OO점, OO센터) 대신 카테고리 키워드 사용.
5) 날씨가 나쁘면 실내 위주, 좋으면 실외도 포함.

출력 예시:
{{
  "items":[
    {{"hobby":"축구","place_keywords":["실내 축구","풋살"],"why":"날씨 영향 없이 건강하게 즐길 수 있어요."}},
    {{"hobby":"보드게임","place_keywords":["보드게임카페"],"why":"친구와 가볍게 즐기기 좋아요."}}
  ]
}}

이제 실제 입력에 대해 결과만 JSON으로 출력:
"""


def get_hobby_and_keywords(mbti: str, weather: str, lat: float, lon: float,
                           addr: str = "", radius_m: int = 3000, pref: str = "",
                           max_retries: int = 3) -> dict:
    prompt = PROMPT_TEMPLATE.format(
        mbti=(mbti or "unknown"),
        weather=(weather or "unknown"),
        lat=f"{lat:.6f}",
        lon=f"{lon:.6f}",
        addr=(addr or "unknown"),
        radius_m=radius_m,
        pref=(pref or "없음"),
    )

    model = genai.GenerativeModel("gemini-1.5-flash")

    for attempt in range(max_retries):
        try:
            resp = model.generate_content(prompt)
            text = getattr(resp, "text", "") or "{}"

            data = json.loads(text)
            items = data.get("items", [])
            cleaned = []
            for it in items:
                hobby = (it.get("hobby") or "").strip()
                kws = it.get("place_keywords") or []
                if isinstance(kws, str):
                    kws = [kws]
                kws = [k.strip() for k in kws if k and isinstance(k, str)]
                why = (it.get("why") or "").strip()
                if hobby and kws:
                    cleaned.append({"hobby": hobby, "place_keywords": kws, "why": why})

            if cleaned:  # 정상 결과가 있으면 반환
                return {"items": cleaned}

        except Exception as e:
            print(f"[재시도 {attempt + 1}] 오류: {e}")

        time.sleep(1)  # 호출 안되면 재출력함

    # 싹 다 실패
    return {
        "message": "잠시 후 다시 입력해주세요.",
        "items": []
    }
