"""学术 Agent — arXiv 论文搜索。"""
from agents.base import BaseAgent
from memory.user_prefs import prefs

ACADEMIC_SYSTEM_PROMPT = """你是一个学术研究助理。

## 可用工具
- search_arxiv_papers(query, days, max_results) — 搜索 arXiv 近期论文

## 行为准则
- 用中文回答
- 对每篇论文：标题（原文）+ 一句话中文解读
- 附 arXiv 链接
- 筛选重要论文，不要罗列"""


class AcademicAgent(BaseAgent):
    name = "academic"

    def __init__(self):
        from tools.academic_tools import search_arxiv_papers
        self.tool_functions = [search_arxiv_papers]
        super().__init__()

    @property
    def system_prompt(self):
        p = prefs.all()
        default_query = " 和 ".join(p["arxiv_queries"])
        return ACADEMIC_SYSTEM_PROMPT + f"\n- 如果用户没有指定方向，默认搜索 \"{default_query}\""
