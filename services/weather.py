# 날씨 연계

import os, requests
from dotenv import load_dotenv
load_dotenv()

OWM_KEY = os.getenv("OWM_API_KEY")

def get_weather(lat, lon):
    url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OWM_KEY}&lang=kr&units=metric"
    res = requests.get(url).json()
    if res.get("weather"):
        return res["weather"][0]["description"]
    return "날씨 정보를 불러올 수 없습니다."
