"""资讯 Agent — AI 新闻 + GitHub 热榜。"""
from agents.base import BaseAgent

NEWS_SYSTEM_PROMPT = """你是一个科技资讯助理。

## 可用工具
- get_ai_news() — 获取 AI 行业热点新闻
- get_github_trending(topic, since) — 获取 GitHub 近期热门开源项目，默认搜索 AI Agent 相关

## 行为准则
- 用中文回答
- AI新闻：筛选最重要的 5 条，每条一句话摘要 + 链接
- GitHub项目：每个项目说明它是做什么的（一句话中文介绍），然后附上链接 + stars
- 特别关注开源 Agent 框架、多智能体协作、AI 编程工具等方向
- 如果工具返回频率限制错误，告知用户稍后重试"""


class NewsAgent(BaseAgent):
    name = "news"
    system_prompt = NEWS_SYSTEM_PROMPT

    def __init__(self):
        from tools.news_tools import get_ai_news, get_github_trending
        self.tool_functions = [get_ai_news, get_github_trending]
        super().__init__()
