# 意图路由评测报告

**测试集规模:** 200 条, 覆盖 9 种意图

## 关键词匹配: 69.5% (139/200)

| 输入 | 期望 | 预测 |
|---|---|---|
| 今天有什么 | briefing | unknown |
| 今天整体情况怎么样 | briefing | unknown |
| 给我过一遍今天的重点 | briefing | unknown |
| 今天有哪些值得关注的事 | briefing | unknown |
| 帮我梳理一下今天 | briefing | unknown |
| 新的一天开始了 | briefing | unknown |
| 有什么我需要知道的 | briefing | unknown |
| 今天有什么要提醒我的 | briefing | unknown |
| 开始今天的工作 | briefing | unknown |
| 看看今天都发生了什么 | briefing | unknown |
| A股大盘今天怎么样 | finance | briefing |
| 我的自选股现在什么情况 | finance | unknown |
| 最近有什么值得买的板块 | finance | unknown |
| 我的持仓怎么样了 | finance | unknown |
| 今天市场表现如何 | finance | unknown |
| 帮我看看账户 | finance | unknown |
| 最近投资什么方向好 | finance | unknown |
| 大A今天争气吗 | finance | unknown |
| 韭菜今天是什么颜色 | finance | unknown |
| 帮我看看那几个代码涨了没 | finance | unknown |
| 气温多少 | weather | unknown |
| 今天穿什么合适 | weather | unknown |
| 要不要穿外套出门 | weather | unknown |
| 今天适合跑步吗 | weather | unknown |
| 今天该穿短袖还是长袖 | weather | unknown |
| 现在外面晒不晒 | weather | unknown |
| 找几篇强化学习的paper | academic | unknown |
| 帮我搜一下 agent 相关的 paper | academic | unknown |
| 多智能体系统最近有什么突破 | academic | unknown |
| 找几篇大语言模型推理的文章 | academic | unknown |

... 共 61 条

## LLM Few-Shot: 98.0% (196/200)

| 输入 | 期望 | 预测 |
|---|---|---|
| 帮我看看账户 | finance | unknown |
| 有什么新片子可以看 | bilibili | unknown |
| 这几天有什么大事发生吗 | news | briefing |
| 今天外面世界发生了什么 | news | briefing |

## 提升: +28.5%
