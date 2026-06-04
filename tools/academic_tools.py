"""arXiv 论文搜索工具。"""
import arxiv
from datetime import datetime, timedelta


def search_arxiv_papers(query: str = "agent LLM", days: int = 7, max_results: int = 5) -> dict:
    """搜索 arXiv 近期论文。"""
    try:
        client = arxiv.Client()
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
        )

        results = []
        for paper in client.results(search):
            results.append({
                "title": paper.title,
                "authors": [a.name for a in paper.authors[:3]],
                "published": paper.published.strftime("%Y-%m-%d") if paper.published else "-",
                "summary": paper.summary[:500].replace("\n", " "),
                "pdf_url": paper.pdf_url,
                "arxiv_id": paper.get_short_id(),
            })

        return {"papers": results, "query": query}
    except Exception as e:
        return {"error": f"论文搜索失败: {e}"}
