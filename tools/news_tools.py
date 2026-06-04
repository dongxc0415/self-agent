"""资讯工具 — AI 新闻 (feedparser) + GitHub 热榜 (官方 Search API)。"""
import feedparser
import requests
from datetime import datetime, timedelta


# AI 相关 RSS 源
AI_RSS_FEEDS = [
    ("Hacker News", "https://hnrss.org/frontpage?points=50"),
    ("OpenAI Blog", "https://openai.com/blog/rss.xml"),
    ("Google AI Blog", "https://blog.google/technology/ai/rss/"),
    ("MIT Tech Review AI", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
    ("TechCrunch AI", "https://techcrunch.com/tag/artificial-intelligence/feed/"),
]


def get_ai_news(max_per_feed: int = 3) -> dict:
    """获取 AI 行业热点新闻。"""
    results = []
    for feed_name, feed_url in AI_RSS_FEEDS:
        try:
            d = feedparser.parse(feed_url)
            entries = d.entries[:max_per_feed]
            for entry in entries:
                results.append({
                    "source": feed_name,
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                })
        except Exception:
            continue

    return {"articles": results, "total": len(results)}


def get_github_trending(topic: str = "agent AI framework", since: str = "") -> dict:
    """获取 GitHub 上热门的开源 Agent/AI 项目。
    topic: 搜索关键词，如 'agent AI framework', 'multi agent', 'LLM tool'
    """
    try:
        url = "https://api.github.com/search/repositories"
        params = {"q": topic, "sort": "stars", "order": "desc", "per_page": 10}

        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Self-Agent/1.0",
        }
        resp = requests.get(url, params=params, headers=headers, timeout=15)

        if resp.status_code == 403:
            return {
                "repos": [],
                "error": "GitHub API 频率限制，请稍后重试",
                "topic": topic,
                "since": since,
            }

        if resp.status_code != 200:
            return {"error": f"GitHub API {resp.status_code}", "repos": []}

        data = resp.json()
        repos = []
        for item in data.get("items", [])[:10]:
            repos.append({
                "owner": item["owner"]["login"],
                "name": item["name"],
                "url": item["html_url"],
                "stars": item["stargazers_count"],
                "description": (item.get("description") or "")[:300],
                "language": item.get("language", ""),
                "topics": item.get("topics", []),
            })

        return {"repos": repos, "topic": topic, "since": since}

    except Exception as e:
        return {"error": f"GitHub数据获取失败: {e}", "repos": []}
