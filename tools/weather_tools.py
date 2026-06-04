"""高德天气 API 工具。"""
import requests
from config import AMAP_API_KEY
from memory.user_prefs import prefs


def get_weather(city_adcode: str | None = None) -> dict:
    """获取实时天气 + 未来预报。"""
    adcode = city_adcode or prefs.get("city_adcode")
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {"key": AMAP_API_KEY, "city": adcode, "extensions": "all"}

    resp = requests.get(url, params=params, timeout=10)
    data = resp.json()

    if data.get("status") != "1":
        return {"error": data.get("info", "天气查询失败")}

    forecasts = data.get("forecasts", [{}])[0]
    lives = data.get("lives", [{}])[0]

    return {
        "city": forecasts.get("city", "") or lives.get("city", ""),
        "current": {
            "weather": lives.get("weather", ""),
            "temperature": lives.get("temperature", ""),
            "winddirection": lives.get("winddirection", ""),
            "windpower": lives.get("windpower", ""),
            "humidity": lives.get("humidity", ""),
            "reporttime": lives.get("reporttime", ""),
        },
        "forecasts": [
            {
                "date": f.get("date", ""),
                "week": f.get("week", ""),
                "dayweather": f.get("dayweather", ""),
                "nightweather": f.get("nightweather", ""),
                "daytemp": f.get("daytemp", ""),
                "nighttemp": f.get("nighttemp", ""),
                "daywind": f.get("daywind", ""),
                "nightwind": f.get("nightwind", ""),
            }
            for f in forecasts.get("casts", [])
        ],
    }
