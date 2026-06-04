"""Agent 基类 — 统一 run() 和 run_stream() 接口，含 ReAct 工具调用循环。"""
import json
from typing import AsyncIterator
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from langchain_core.tools import tool as lc_tool
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


class BaseAgent:
    """子 Agent 继承此类，定义 name / system_prompt / tool_functions。

    tool_functions: 原生 Python 函数列表，会被自动包装为 LangChain tool。
    """

    name: str = "base"
    system_prompt: str = ""
    tool_functions: list = []

    def __init__(self):
        self._tools = self._wrap_tools(self.tool_functions)

    def _wrap_tools(self, funcs: list) -> list:
        """将原生 Python 函数包装为 LangChain @tool。"""
        wrapped = []
        for fn in funcs:
            try:
                t = lc_tool(fn)
                wrapped.append(t)
            except Exception:
                wrapped.append(fn)
        return wrapped

    def _build_llm(self):
        return ChatOpenAI(
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
            model=LLM_MODEL,
            temperature=0.1,
            streaming=True,
        )

    async def run(self, message: str, max_turns: int = 5) -> str:
        """执行 ReAct 循环：LLM 可多次调用工具，直到给出文本回复。"""
        llm = self._build_llm().bind_tools(self._tools)
        msgs = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=message),
        ]

        for turn in range(max_turns):
            response = await llm.ainvoke(msgs)
            msgs.append(response)

            has_tool_calls = hasattr(response, "tool_calls") and response.tool_calls

            if has_tool_calls:
                for tc in response.tool_calls:
                    tool_result = await self._execute_tool(tc["name"], tc["args"])
                    msgs.append(ToolMessage(content=str(tool_result), tool_call_id=tc["id"]))
                continue  # 工具结果返回后，让 LLM 再次生成回复

            if response.content:
                return response.content

            break  # 既无 tool_calls 也无 content，异常

        return "抱歉，处理超时，请重试。"

    async def run_stream(self, message: str, max_turns: int = 5) -> AsyncIterator[dict]:
        """流式 ReAct 循环：逐 token 产出。"""
        llm = self._build_llm().bind_tools(self._tools)
        msgs = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=message),
        ]

        for turn in range(max_turns):
            # 逐 token 流式接收
            chunks = []
            has_content = False

            async for chunk in llm.astream(msgs):
                chunks.append(chunk)
                if chunk.content:
                    has_content = True
                    yield {"type": "token", "content": chunk.content}

            # 合并所有 chunks，检测 tool_calls
            if chunks:
                from langchain_core.messages import AIMessageChunk
                merged = chunks[0]
                for c in chunks[1:]:
                    merged = merged + c

                if merged.tool_calls:
                    msgs.append(merged)
                    for tc in merged.tool_calls:
                        yield {"type": "tool_start", "name": tc["name"]}
                        tool_result = await self._execute_tool(tc["name"], tc["args"])
                        yield {"type": "tool_end", "name": tc["name"]}
                        msgs.append(ToolMessage(content=str(tool_result), tool_call_id=tc["id"]))
                    continue

            if has_content:
                break

            # 无内容且无工具调用，退出
            break

    async def run_summary(self, message: str, tool_data: str) -> str:
        """快速模式：跳过 ReAct，直接用工具数据 + 一次 LLM 总结。"""
        llm = self._build_llm()
        msgs = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"{message}\n\n以下是获取到的数据：\n{tool_data}\n\n请根据以上数据回复用户。"),
        ]
        response = await llm.ainvoke(msgs)
        content = response.content if hasattr(response, "content") else str(response)
        return content or "无结果"

    async def _execute_tool(self, name: str, args: dict) -> str:
        """执行工具函数，async 函数直接 await，sync 函数放入线程池避免阻塞事件循环。"""
        import asyncio as _asyncio
        for fn in self.tool_functions:
            if fn.__name__ == name:
                try:
                    import inspect as _ins
                    if _ins.iscoroutinefunction(fn):
                        result = await fn(**args)
                    else:
                        result = await _asyncio.to_thread(fn, **args)
                    if isinstance(result, dict):
                        return json.dumps(result, ensure_ascii=False)
                    return str(result)
                except Exception as e:
                    return f"工具执行错误: {e}"
        return f"未找到工具: {name}"
