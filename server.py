"""FastAPI 后端 — 多 Agent 协作 + SSE 流式输出。"""
import json
import traceback
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
from orchestrator.core import Orchestrator

app = FastAPI(title="Self-Agent")

_orchestrator = Orchestrator()


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html", encoding="utf-8") as f:
        return f.read()


@app.post("/api/chat/stream")
async def api_chat_stream(req: ChatRequest):
    """SSE 流式对话 — Orchestrator 调度 5 个 Agent。"""

    async def event_stream():
        try:
            async for evt in _orchestrator.stream(req.message):
                yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
        except Exception as e:
            traceback.print_exc()
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=7860, reload=True)
