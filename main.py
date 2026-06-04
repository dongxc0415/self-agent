"""CLI 入口 — 多 Agent 协作系统。"""
import asyncio
from orchestrator.core import Orchestrator
from config import LLM_API_KEY


async def main():
    orch = Orchestrator()

    print("=" * 50)
    print("  🤖 Self-Agent — 个人 AI 工作台")
    print("  「早上好」获取今日概览")
    print("  也可直接提问: 天气 / 股票 / 论文 / 足球 / 新闻")
    print("  输入 'q' 退出")
    print("=" * 50)

    while True:
        try:
            msg = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not msg:
            continue
        if msg.lower() == "q":
            break

        print("\nAgent 工作中...\n")

        async for evt in orch.stream(msg):
            if evt["type"] == "token":
                print(evt["content"], end="", flush=True)
            elif evt["type"] == "agent_start":
                print(f"\n[{evt.get('label', evt['agent'])}] 启动...")
            elif evt["type"] == "agent_done":
                print(f"\n[{evt.get('label', evt['agent'])}] ✅ 完成")
            elif evt["type"] == "orchestrator_intent":
                agents = ", ".join(evt.get("agents", []))
                print(f"📋 早间简报模式 — 启动 {len(evt.get('agents', []))} 个 Agent: {agents}")
            elif evt["type"] == "done":
                print("\n")
            elif evt["type"] == "error":
                print(f"\n❌ 错误: {evt.get('message', '')}")

    print("\n再见！")


if __name__ == "__main__":
    if not LLM_API_KEY:
        print("请先配置 .env 中的 DEEPSEEK_API_KEY")
    else:
        asyncio.run(main())
