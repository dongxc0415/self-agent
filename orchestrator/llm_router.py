"""LLM Few-Shot 语义路由器 — 替代关键词匹配，处理长尾表达。"""
import json
from openai import OpenAI
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

# 最终路由到的 Agent（去重后 5 个）
AGENT_TARGETS = {
    "briefing": "briefing",
    "finance": "finance",
    "weather": "weather",
    "academic": "academic",
    "sports": "sports",
    "bilibili": "bilibili",
    "news": "news",
    "github": "github",
    "unknown": "unknown",
}

FEWSHOT_EXAMPLES = [
    # ── briefing ──
    ("早上好", "briefing"),
    ("今天有什么大事", "briefing"),
    ("给我来个今日概览", "briefing"),
    ("morning，今天怎么样", "briefing"),
    # ── finance ──
    ("帮我看看基金", "finance"),
    ("纳斯达克现在多少点", "finance"),
    ("我的自选股涨了吗", "finance"),
    ("美股大盘最近怎么样", "finance"),
    ("A股今天行情如何", "finance"),
    # ── weather ──
    ("今天出门要带伞吗", "weather"),
    ("长沙今天冷不冷", "weather"),
    ("明天多少度", "weather"),
    ("空气质量怎么样", "weather"),
    # ── academic ──
    ("最近AI有什么新论文", "academic"),
    ("帮我搜一下agent相关的paper", "academic"),
    ("arXiv上LLM最新文献", "academic"),
    ("找几篇多智能体强化学习的文章", "academic"),
    # ── sports ──
    ("这周有什么足球比赛", "sports"),
    ("英超积分榜", "sports"),
    ("拜仁慕尼黑赛程", "sports"),
    ("皇马踢巴萨什么时候", "sports"),
    ("欧冠赛程", "sports"),
    # ── bilibili ──
    ("B站上最近有什么好视频", "bilibili"),
    ("我关注的UP主更新了吗", "bilibili"),
    ("最近有什么值得看的视频", "bilibili"),
    # ── news ──
    ("AI行业最近有什么大事", "news"),
    ("最近科技圈有什么新闻", "news"),
    ("今天AI有什么热点", "news"),
    ("科技资讯", "news"),
    # ── github ──
    ("最近GitHub上有什么热门开源项目", "github"),
    ("AI agent有什么好的开源工具", "github"),
    ("开源社区最近在搞什么", "github"),
    ("GitHub trending", "github"),
    # ── unknown ──
    ("你好", "unknown"),
    ("你是谁", "unknown"),
    ("帮我写段代码", "unknown"),
    ("今晚吃什么", "unknown"),
]

SYSTEM_PROMPT = """你是一个意图分类器。分析用户输入，输出 JSON: {"intent": "...", "reason": "..."}

意图列表（9 种）：
- briefing: 用户想看今日完整概览、早间简报、日报（含"早上好""上午好"等问候等同于要概览）
- finance: 股票、基金、A股、美股、大盘、行情、涨跌
- weather: 天气、温度、下雨、穿衣、空气质量
- academic: 论文、arXiv、学术研究、文献搜索
- sports: 足球、比赛、赛程、积分榜、球员、英超/西甲/德甲/意甲/欧冠
- bilibili: B站、UP主、视频更新、动态
- news: AI新闻、科技资讯、行业热点
- github: GitHub开源项目、热榜、trending
- unknown: 无法归类（闲聊、问候、无关话题等）

规则：
- "早上好""上午好"等问候 → briefing（用户想获取今日概览）
- 提到具体球队/联赛 → sports
- 提到B站/bilibili/UP主 → bilibili
- 提到github/开源/热榜 → github
- 说"最近有什么新东西""有什么大新闻" → news
- 模糊不清或无关话题 → unknown
- 只输出 JSON，不要其他内容"""


class LLMRouter:
    """基于 DeepSeek Few-Shot 的语义路由器。"""

    def __init__(self):
        self._client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        self._model = LLM_MODEL

    def classify(self, message: str) -> str:
        """返回 intent 字符串。"""
        examples_text = "\n".join(
            f"用户: {q}\n分类: {lbl}" for q, lbl in FEWSHOT_EXAMPLES
        )
        user_prompt = (
            f"请根据以下示例学习分类规则：\n\n{examples_text}\n\n"
            f"现在分类新的输入。\n用户: {message}\n分类:"
        )

        try:
            resp = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.0,
                max_tokens=100,
            )
            raw = resp.choices[0].message.content.strip()
            # 处理 markdown code block
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1]
                if raw.endswith("```"):
                    raw = raw[:-3]
            data = json.loads(raw)
            intent = data.get("intent", "unknown").strip().lower()
            if intent not in AGENT_TARGETS:
                return "unknown"
            return intent
        except Exception:
            return "unknown"
