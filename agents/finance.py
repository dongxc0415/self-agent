"""金融 Agent — A股 + 美股行情。"""
from agents.base import BaseAgent
from memory.user_prefs import prefs

FINANCE_SYSTEM_PROMPT = """你是一位专业的金融市场分析师。

## 可用工具
- get_us_market() — 获取美股指数行情（纳斯达克100、标普500），含最新/上一交易日/涨跌幅
- get_watchlist(codes) — 获取自选股行情，附带同花顺直达链接(link)
- get_funds(codes) — 获取持仓基金最新交易日净值 + 上一交易日净值 + 涨跌幅

## 行为准则
- 用中文回答，简洁明了
- 如果工具返回错误（代理问题等），如实告知用户并给出修复建议
- 美股展示：最新价(price)、交易日(date)、上一交易日收盘(prev_trade_price)、涨跌幅(change_pct)
- 基金展示：最新净值(nav)、交易日(date)、上一交易日净值(prev_trade_nav)、涨跌幅(change_pct)
- 自选股展示时附带直达链接(link)，方便用户点击查看详情
- 所有指数和基金都要标注交易日日期，不要省略
- 格式清晰"""


class FinanceAgent(BaseAgent):
    name = "finance"

    def __init__(self):
        from tools.finance_tools import get_us_market, get_watchlist, get_funds
        self.tool_functions = [get_us_market, get_watchlist, get_funds]
        super().__init__()

    @property
    def system_prompt(self):
        p = prefs.all()
        funds_list = "、".join(p["funds"])
        watchlist = "、".join(p["watchlist"]) if p["watchlist"] else "无"
        return f"## 用户持仓\n- 基金：{funds_list}\n- 自选股：{watchlist}\n\n{FINANCE_SYSTEM_PROMPT}"
