"""Orchestrator — 意图识别 + 路由 + 并行调度 + 流式汇总。"""
import asyncio
from datetime import datetime
from typing import AsyncIterator

from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from memory.user_prefs import prefs


# ── 意图关键词映射 ──
INTENT_KEYWORDS = {
    "briefing": ["早上好", "上午好", "中午好", "下午好", "晚上好", "早", "概览", "日报", "简报", "今天怎么样", "今日概览", "morning"],
    "finance": ["股票", "基金", "大盘", "A股", "美股", "纳指", "纳斯达克", "标普", "道琼斯", "上证", "沪深", "创业板", "涨跌", "行情", "指数"],
    "weather": ["天气", "温度", "下雨", "刮风", "空气质量", "穿衣", "带伞", "多少度", "冷不冷", "热不热"],
    "academic": ["论文", "arxiv", "agent论文", "LLM论文", "学术", "文献"],
    "sports": ["足球", "比赛", "英超", "西甲", "德甲", "意甲", "欧冠", "赛程", "积分榜", "球员", "曼城", "曼联", "皇马", "巴萨", "拜仁", "比分", "阵型"],
    "bilibili": ["B站", "b站", "bilibili", "UP主", "up主", "视频", "动态", "更新"],
    "news": ["AI新闻", "热点", "行业大事", "科技新闻", "资讯"],
    "github": ["github", "GitHub", "开源", "热榜", "trending", "项目"],
}

AGENT_REGISTRY = {
    "finance": "[金融]",
    "weather": "[天气]",
    "academic": "[学术]",
    "sports_entertainment": "[体娱]",
    "news": "[资讯]",
}


def _greeting_keyword() -> str:
    h = datetime.now().hour
    if 6 <= h < 8:     return "早上好"
    if 8 <= h < 11:    return "上午好"
    if 11 <= h < 12.5: return "中午好"
    if 12.5 <= h < 18: return "下午好"
    return "晚上好"


def _build_briefing_prompts() -> dict:
    """从用户偏好动态构建简报 prompt。"""
    p = prefs.all()
    leagues = "、".join(p["leagues"])
    league_ids = p["league_ids"]
    funds = ", ".join(p["funds"])
    watchlist = ", ".join(p["watchlist"]) if p["watchlist"] else ""
    arxiv = " 和 ".join(p["arxiv_queries"])
    finance_prompt = f"获取美股主要指数行情；然后用 get_funds 查询持仓基金净值（{funds}）"
    if watchlist:
        finance_prompt += f"；再用 get_watchlist 查询自选股行情（{watchlist}）"
    return {
        "weather": f"获取{p['city']}({p['city_adcode']})今天的天气，给出穿衣建议",
        "finance": finance_prompt,
        "academic": f"搜索最近一周 {arxiv} 相关的最新论文，列出最重要的3篇",
        "sports_entertainment": (
            f"用 get_daily_schedule(competition_ids={league_ids}) 获取{leagues}的今日赛程，"
            f"重点标出{p['team']}的比赛；如果没有{leagues}比赛则如实说明；"
            f"然后用 get_following_videos(count=5) 获取关注UP主的最新5条视频，"
            "展示格式：UP主名称 + 视频标题(可点击链接 https://www.bilibili.com/video/{bvid}) + 播放量 + 更新日期"
        ),
        "news": "获取最新的AI行业新闻；然后用 get_github_trending(topic='agent', since='weekly') 搜索近期热门的开源Agent项目，每个项目用一句话中文介绍它是做什么的，附上链接和stars",
    }


class Orchestrator:
    """主控 Agent — 意图识别 + 路由 + 并行调度 + 流式汇总。"""

    def __init__(self):
        self._agents = None

    def _get_agents(self) -> dict:
        if self._agents is None:
            from agents.finance import FinanceAgent
            from agents.weather import WeatherAgent
            from agents.academic import AcademicAgent
            from agents.sports_entertainment import SportsEntertainmentAgent
            from agents.news import NewsAgent
            self._agents = {
                "finance": FinanceAgent(),
                "weather": WeatherAgent(),
                "academic": AcademicAgent(),
                "sports_entertainment": SportsEntertainmentAgent(),
                "news": NewsAgent(),
            }
        return self._agents

    # ── 意图识别 ──

    def classify_intent(self, message: str) -> str:
        msg_lower = message.lower().strip()

        scores = {}
        for intent, keywords in INTENT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw.lower() in msg_lower)
            if score > 0:
                scores[intent] = score

        if not scores:
            return "unknown"

        if "briefing" in scores:
            return "briefing"

        return max(scores, key=scores.get)

    def _get_agent_for_intent(self, intent: str) -> str | None:
        mapping = {
            "finance": "finance",
            "weather": "weather",
            "academic": "academic",
            "sports": "sports_entertainment",
            "bilibili": "sports_entertainment",
            "news": "news",
            "github": "news",
        }
        return mapping.get(intent)

    # ── 主入口 ──

    async def stream(self, message: str) -> AsyncIterator[dict]:
        intent = self.classify_intent(message)

        if intent == "briefing":
            async for evt in self._run_briefing():
                yield evt
        elif intent == "unknown":
            greet = _greeting_keyword()
            yield {
                "type": "token",
                "content": (
                    "🤔 我没理解你想要什么。试试这些：\n\n"
                    f"• **「{greet}」** — 获取今日完整概览\n"
                    "• **「今天天气」** — 天气 + 穿衣建议\n"
                    "• **「基金股票」** — A股/美股/基金行情\n"
                    "• **「AI最新论文」** — arXiv 论文\n"
                    "• **「今天足球赛程」** — 比赛安排\n"
                    "• **「AI行业新闻」** — 热点资讯\n"
                ),
            }
            yield {"type": "done"}
        else:
            agent_key = self._get_agent_for_intent(intent)
            if agent_key:
                async for evt in self._run_single_agent(agent_key, message):
                    yield evt
            else:
                yield {"type": "token", "content": f"意图识别为「{intent}」，但未找到对应 Agent。"}
                yield {"type": "done"}

    # ── 早间简报 — 并行 + 流式进度 ──

    async def _run_briefing(self) -> AsyncIterator[dict]:
        agents = self._get_agents()
        agent_order = ["weather", "finance", "academic", "sports_entertainment", "news"]

        yield {
            "type": "orchestrator_intent",
            "intent": "briefing",
            "agents": agent_order,
        }

        # 先输出标题
        yield {"type": "token", "content": "# 📊 今日概览\n\n"}

        async def run_one(key: str):
            agent = agents[key]
            prompt = _build_briefing_prompts().get(key, "执行任务")
            try:
                return key, await agent.run(prompt)
            except Exception as e:
                return key, f"出错: {e}"

        # 全部并行启动，谁先完成先输出谁
        tasks = [asyncio.create_task(run_one(key)) for key in agent_order]
        pending = set(tasks)
        finished = 0

        while pending:
            done, pending = await asyncio.wait(
                pending, timeout=0.5, return_when=asyncio.FIRST_COMPLETED
            )
            for task in done:
                key, result = await task
                label = AGENT_REGISTRY.get(key, key)
                finished += 1

                # 即时输出：每个 Agent 完成就立刻推送内容
                yield {
                    "type": "agent_done",
                    "agent": key,
                    "label": label,
                    "summary": result[:300],
                }
                yield {
                    "type": "token",
                    "agent": key,
                    "content": f"## {label}\n\n{result}\n\n---\n\n",
                }
            # 每 0.5s 发送心跳，确保 SSE 流不被缓冲
            if pending:
                yield {"type": "ping"}

        yield {"type": "done"}

    # ── 单 Agent 路由 ──

    async def _run_single_agent(self, agent_key: str, message: str) -> AsyncIterator[dict]:
        agents = self._get_agents()
        agent = agents.get(agent_key)
        if not agent:
            yield {"type": "token", "content": f"Agent 未找到: {agent_key}"}
            yield {"type": "done"}
            return

        label = AGENT_REGISTRY.get(agent_key, agent_key)
        yield {"type": "agent_start", "agent": agent_key, "label": label}

        async for evt in agent.run_stream(message):
            yield evt

        yield {"type": "done"}
