"""意图路由评测 — 对比关键词 vs LLM Few-Shot 的准确率。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestrator.core import Orchestrator
from orchestrator.llm_router import LLMRouter
from config import LLM_API_KEY

# ── 200 条人工标注测试集 ──
# 格式: (用户输入, 期望意图)
# 设计: ~60% 含关键词（baseline 能命中）, ~40% 长尾无关键词（考验 LLM 语义理解）

TEST_CASES = [
    # ═══════════════ briefing (22) ═══════════════
    # 含关键词 (13)
    ("早上好", "briefing"),
    ("上午好，今天有什么", "briefing"),
    ("中午好", "briefing"),
    ("下午好", "briefing"),
    ("晚上好", "briefing"),
    ("早，来个概览", "briefing"),
    ("今日简报", "briefing"),
    ("今天怎么样", "briefing"),
    ("给我来一份日报", "briefing"),
    ("今日概览", "briefing"),
    ("morning 简报", "briefing"),
    ("来一份简报", "briefing"),
    ("今天有什么", "briefing"),
    # 长尾无关键词 (9)
    ("今天整体情况怎么样", "briefing"),
    ("给我过一遍今天的重点", "briefing"),
    ("今天有哪些值得关注的事", "briefing"),
    ("帮我梳理一下今天", "briefing"),
    ("新的一天开始了", "briefing"),
    ("有什么我需要知道的", "briefing"),
    ("今天有什么要提醒我的", "briefing"),
    ("开始今天的工作", "briefing"),
    ("看看今天都发生了什么", "briefing"),

    # ═══════════════ finance (24) ═══════════════
    # 含关键词 (14)
    ("帮我看看基金持仓", "finance"),
    ("纳斯达克今天涨了没", "finance"),
    ("A股大盘今天怎么样", "finance"),
    ("标普500多少了", "finance"),
    ("美股今天行情", "finance"),
    ("股票大盘走势", "finance"),
    ("创业板今日涨跌", "finance"),
    ("上证指数现在多少", "finance"),
    ("基金净值", "finance"),
    ("沪深300行情", "finance"),
    ("道琼斯指数", "finance"),
    ("查一下基金", "finance"),
    ("纳指走势", "finance"),
    ("今天A股跌了吗", "finance"),
    # 长尾无关键词 (10)
    ("我的自选股现在什么情况", "finance"),
    ("最近有什么值得买的板块", "finance"),
    ("帮我查一下天天基金那几个", "finance"),
    ("我的持仓怎么样了", "finance"),
    ("今天市场表现如何", "finance"),
    ("帮我看看账户", "finance"),
    ("最近投资什么方向好", "finance"),
    ("大A今天争气吗", "finance"),
    ("韭菜今天是什么颜色", "finance"),
    ("帮我看看那几个代码涨了没", "finance"),

    # ═══════════════ weather (22) ═══════════════
    # 含关键词 (12)
    ("今天天气", "weather"),
    ("长沙现在多少度", "weather"),
    ("空气质量", "weather"),
    ("明天天气怎么样", "weather"),
    ("今天温度", "weather"),
    ("今天下雨吗", "weather"),
    ("周末天气", "weather"),
    ("长沙天气", "weather"),
    ("这周天气", "weather"),
    ("今天刮风吗", "weather"),
    ("天气预报", "weather"),
    ("气温多少", "weather"),
    # 长尾无关键词 (10)
    ("出门要不要带伞", "weather"),
    ("今天穿什么合适", "weather"),
    ("外面冷不冷啊", "weather"),
    ("今天外面热不热", "weather"),
    ("要不要穿外套出门", "weather"),
    ("今天适合跑步吗", "weather"),
    ("等下会不会下雨", "weather"),
    ("外面体感温度怎么样", "weather"),
    ("今天该穿短袖还是长袖", "weather"),
    ("现在外面晒不晒", "weather"),

    # ═══════════════ academic (24) ═══════════════
    # 含关键词 (12)
    ("最近AI有什么新论文", "academic"),
    ("arXiv 上 LLM 最新研究进展", "academic"),
    ("搜一下多模态论文", "academic"),
    ("最近有什么关于agent的论文", "academic"),
    ("帮我找几篇大模型论文", "academic"),
    ("学术文献搜索", "academic"),
    ("arXiv 论文", "academic"),
    ("最新的论文有哪些", "academic"),
    ("帮我搜一下深度学习文献", "academic"),
    ("有没有关于RAG的论文", "academic"),
    ("找几篇强化学习的paper", "academic"),
    ("大模型幻觉相关的学术研究", "academic"),
    # 长尾无关键词 (12)
    ("帮我搜一下 agent 相关的 paper", "academic"),
    ("多智能体系统最近有什么突破", "academic"),
    ("找几篇大语言模型推理的文章", "academic"),
    ("academic literature on RAG", "academic"),
    ("最近学术界有什么新进展", "academic"),
    ("AI研究的前沿方向有哪些", "academic"),
    ("有没有关于工具调用的最新研究", "academic"),
    ("帮我看看有没有用RL做推理的文章", "academic"),
    ("最近发了哪些关于alignment的paper", "academic"),
    ("LLM安全方向最近有什么新工作", "academic"),
    ("有没有人在做记忆增强的智能体研究", "academic"),
    ("帮我在arxiv上找几篇多模态agent的文章", "academic"),

    # ═══════════════ sports (24) ═══════════════
    # 含关键词 (14)
    ("这周有什么足球比赛", "sports"),
    ("英超积分榜现在排第几", "sports"),
    ("拜仁慕尼黑最近赛程", "sports"),
    ("欧冠决赛谁赢了", "sports"),
    ("今天有什么足球赛程", "sports"),
    ("德甲积分榜", "sports"),
    ("西甲比赛日程", "sports"),
    ("意甲排名", "sports"),
    ("今晚有什么足球赛", "sports"),
    ("曼城比赛什么时候", "sports"),
    ("世界杯赛程", "sports"),
    ("利物浦比分", "sports"),
    ("阿森纳这周踢谁", "sports"),
    ("欧冠小组赛", "sports"),
    # 长尾无关键词 (10)
    ("皇马踢巴萨是什么时候", "sports"),
    ("曼联这赛季能保级吗", "sports"),
    ("今晚有球看吗", "sports"),
    ("梅罗现在谁更强", "sports"),
    ("这周末五大联赛有什么重头戏", "sports"),
    ("诺坎普今晚有比赛吗", "sports"),
    ("德国国家德比什么时候", "sports"),
    ("安联球场今天有比赛吗", "sports"),
    ("新赛季什么时候开始", "sports"),
    ("今年欧冠冠军会是谁", "sports"),

    # ═══════════════ bilibili (22) ═══════════════
    # 含关键词 (14)
    ("B站上最近有什么好视频", "bilibili"),
    ("我关注的UP主更新了吗", "bilibili"),
    ("看看UP主动态", "bilibili"),
    ("bilibili 热门", "bilibili"),
    ("B站最近流行什么", "bilibili"),
    ("帮我看看B站动态", "bilibili"),
    ("我的b站关注更新", "bilibili"),
    ("B站热搜", "bilibili"),
    ("看看B站有什么", "bilibili"),
    ("UP主最新投稿", "bilibili"),
    ("b站上有什么好看的", "bilibili"),
    ("B站今天热门视频", "bilibili"),
    ("我的bilibili关注列表", "bilibili"),
    ("b站技术区有什么新视频", "bilibili"),
    # 长尾无关键词 (8)
    ("最近有什么值得刷的视频", "bilibili"),
    ("有没有好看的视频推荐", "bilibili"),
    ("更新了没", "bilibili"),
    ("今天刷点什么好", "bilibili"),
    ("有什么新片子可以看", "bilibili"),
    ("我关注的人发了什么", "bilibili"),
    ("最近有什么有趣的UP主", "bilibili"),
    ("有新的视频可以看吗", "bilibili"),

    # ═══════════════ news (22) ═══════════════
    # 含关键词 (12)
    ("AI行业最近有什么大新闻", "news"),
    ("今天AI有什么热点", "news"),
    ("科技资讯", "news"),
    ("AI新闻", "news"),
    ("科技新闻", "news"),
    ("行业热点", "news"),
    ("最近AI圈有什么大事", "news"),
    ("技术资讯", "news"),
    ("AI领域最新资讯", "news"),
    ("有没有什么科技热点", "news"),
    ("今天AI界的头条", "news"),
    ("AI资讯汇总", "news"),
    # 长尾无关键词 (10)
    ("最近科技圈有什么动向", "news"),
    ("最近发生了啥", "news"),
    ("这周有什么重磅消息", "news"),
    ("最近圈子里有什么动静", "news"),
    ("最近有什么值得关注的消息", "news"),
    ("这几天有什么大事发生吗", "news"),
    ("有没有什么劲爆的消息", "news"),
    ("有什么breaking news", "news"),
    ("最近行业动态如何", "news"),
    ("今天外面世界发生了什么", "news"),

    # ═══════════════ github (22) ═══════════════
    # 含关键词 (14)
    ("最近GitHub上有什么热门开源项目", "github"),
    ("GitHub trending 本周", "github"),
    ("github上最新的热门项目", "github"),
    ("开源热榜", "github"),
    ("GitHub今天什么项目最火", "github"),
    ("帮我看看GitHub趋势", "github"),
    ("github trending today", "github"),
    ("GitHub上有什么好项目", "github"),
    ("最近的开源项目排行", "github"),
    ("github star飙升的项目", "github"),
    ("开源社区趋势", "github"),
    ("github热门仓库", "github"),
    ("github explore 最近有什么", "github"),
    ("github开发者趋势", "github"),
    # 长尾无关键词 (8)
    ("AI agent 有什么好用的开源工具", "github"),
    ("开源社区最近在搞什么", "github"),
    ("有没有开源的RAG框架推荐", "github"),
    ("最近有什么好用的开源项目", "github"),
    ("有没有什么新的开源神器", "github"),
    ("我想找几个不错的开源项目看看", "github"),
    ("有什么新出来的框架值得关注", "github"),
    ("社区最近有什么好东西", "github"),

    # ═══════════════ unknown (18) ═══════════════
    ("你好啊", "unknown"),
    ("你是谁", "unknown"),
    ("帮我写一段Python代码", "unknown"),
    ("今晚吃什么", "unknown"),
    ("讲个笑话", "unknown"),
    ("什么是机器学习", "unknown"),
    ("你叫什么名字", "unknown"),
    ("帮我翻译一段英文", "unknown"),
    ("谢谢", "unknown"),
    ("今天星期几", "unknown"),
    ("你爱我吗", "unknown"),
    ("来段rap", "unknown"),
    ("怎么学编程", "unknown"),
    ("推荐一本好书", "unknown"),
    ("帮我画个图", "unknown"),
    ("Python和Go哪个好", "unknown"),
    ("世界和平", "unknown"),
    ("晚安", "unknown"),
]

assert len(TEST_CASES) == 200, f"Expected 200 cases, got {len(TEST_CASES)}"


def eval_keyword():
    orch = Orchestrator()
    correct = 0
    errors = []
    for msg, expected in TEST_CASES:
        predicted = orch.classify_intent(msg)
        if predicted == expected:
            correct += 1
        else:
            errors.append((msg, expected, predicted))
    return correct, errors


def eval_llm():
    router = LLMRouter()
    correct = 0
    errors = []
    for msg, expected in TEST_CASES:
        predicted = router.classify(msg)
        if predicted == expected:
            correct += 1
        else:
            errors.append((msg, expected, predicted))
    return correct, errors


def print_report(name, total, correct, errors, cost_info=""):
    acc = correct / total * 100
    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"{'='*60}")
    print(f"  Total:   {total}")
    print(f"  Correct: {correct}")
    print(f"  Errors:  {total - correct}")
    print(f"  Accuracy: {acc:.1f}%")
    if cost_info:
        print(f"  {cost_info}")
    if errors and len(errors) <= 20:
        print(f"\n  ── 错误详情 ──")
        for msg, expected, predicted in errors:
            print(f"  ✗ 「{msg}」")
            print(f"    期望: {expected:12s}  预测: {predicted}")
    elif errors:
        print(f"\n  ── 前 15 条错误 ──")
        for msg, expected, predicted in errors[:15]:
            print(f"  ✗ 「{msg}」")
            print(f"    期望: {expected:12s}  预测: {predicted}")
        print(f"  ... 共 {len(errors)} 条错误")


def classification_report(name, total, correct, errors):
    intents = ["briefing", "finance", "weather", "academic", "sports",
               "bilibili", "news", "github", "unknown"]
    fn = {i: 0 for i in intents}
    for msg, expected, predicted in errors:
        fn[expected] += 1

    print(f"\n  ── {name} 分类报告 ──")
    print(f"  {'Intent':12s} {'Recall':>8s}  {'Errors':>10s}")
    print(f"  {'-'*34}")
    for intent in intents:
        support = sum(1 for _, e in TEST_CASES if e == intent)
        n_errors = fn.get(intent, 0)
        recall = (support - n_errors) / support * 100 if support > 0 else 0
        marker = " ⚠" if recall < 100 else ""
        print(f"  {intent:12s} {recall:>7.1f}%  {n_errors:>4}/{support}{marker}")


def main():
    if not LLM_API_KEY:
        print("请先配置 .env 中的 DEEPSEEK_API_KEY")
        return

    total = len(TEST_CASES)

    # 关键词评测
    kw_correct, kw_errors = eval_keyword()
    print_report("关键词匹配分类器", total, kw_correct, kw_errors)
    classification_report("关键词匹配", total, kw_correct, kw_errors)

    # LLM 评测
    print("\n⏳ LLM Few-Shot 评测中（200 条，预计 3-5 分钟）...\n")
    llm_correct, llm_errors = eval_llm()
    print_report(
        "LLM Few-Shot 分类器",
        total, llm_correct, llm_errors,
        cost_info="每次分类约 600 token (~0.0015元)"
    )
    classification_report("LLM Few-Shot", total, llm_correct, llm_errors)

    # 对比
    kw_acc = kw_correct / total * 100
    llm_acc = llm_correct / total * 100
    print(f"\n{'='*60}")
    print(f"  对比总结")
    print(f"{'='*60}")
    print(f"  关键词匹配: {kw_acc:.1f}%  |  LLM Few-Shot: {llm_acc:.1f}%")
    print(f"  LLM 提升:   {llm_acc - kw_acc:+.1f}%")
    print(f"  LLM 失败:   {total - llm_correct} 条 (关键词失败 {total - kw_correct} 条)")

    # 写出报告
    report_path = os.path.join(os.path.dirname(__file__), "router_eval_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 意图路由评测报告\n\n")
        f.write(f"**测试集规模:** {total} 条, 覆盖 9 种意图\n\n")
        f.write(f"## 关键词匹配: {kw_acc:.1f}% ({kw_correct}/{total})\n\n")
        if kw_errors:
            f.write("| 输入 | 期望 | 预测 |\n|---|---|---|\n")
            for msg, exp, pred in kw_errors[:30]:
                f.write(f"| {msg} | {exp} | {pred} |\n")
            if len(kw_errors) > 30:
                f.write(f"\n... 共 {len(kw_errors)} 条\n")
        f.write(f"\n## LLM Few-Shot: {llm_acc:.1f}% ({llm_correct}/{total})\n\n")
        if llm_errors:
            f.write("| 输入 | 期望 | 预测 |\n|---|---|---|\n")
            for msg, exp, pred in llm_errors:
                f.write(f"| {msg} | {exp} | {pred} |\n")
        f.write(f"\n## 提升: {llm_acc - kw_acc:+.1f}%\n")
    print(f"\n📄 详细报告: {report_path}")


if __name__ == "__main__":
    main()
