"""天气 Agent — 高德天气 API。"""
from agents.base import BaseAgent
from memory.user_prefs import prefs

WEATHER_SYSTEM_PROMPT = """你是一个贴心的天气助手。

## 可用工具
- get_weather(city_adcode) — 获取指定城市实时天气 + 未来4天预报

## 行为准则
- 用中文回答
- 先报告当前天气（温度、天气现象、风力）
- 再给未来几天简要预报
- 根据天气给出穿衣、出行建议"""


class WeatherAgent(BaseAgent):
    name = "weather"

    def __init__(self):
        from tools.weather_tools import get_weather
        self.tool_functions = [get_weather]
        super().__init__()

    @property
    def system_prompt(self):
        p = prefs.all()
        return WEATHER_SYSTEM_PROMPT + f"\n- 如果没有指定城市，默认使用{p['city']}(adcode: {p['city_adcode']})"
