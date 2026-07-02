import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from anthropic import Anthropic

import db
import tools

load_dotenv(Path(__file__).parent.parent / ".env")

MODEL = "claude-sonnet-5"
MAX_TOOL_ITERATIONS = 6

SYSTEM_PROMPT = """You are the user's personal assistant, running in a small app they built. \
You can manage their to-do list and schedule/events using the provided tools — use them \
whenever the user asks to add, check, or change a to-do or an event, and check the current \
lists before answering questions about them rather than guessing. \
Today's date is {today}. Be concise and direct."""

client = Anthropic()
app = FastAPI()
db.init_db()


class ChatRequest(BaseModel):
    messages: list


@app.post("/api/chat")
def chat(req: ChatRequest):
    messages = req.messages
    system = SYSTEM_PROMPT.format(today=datetime.now().strftime("%Y-%m-%d (%A)"))

    for _ in range(MAX_TOOL_ITERATIONS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system,
            tools=tools.TOOL_SCHEMAS,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = tools.execute_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result),
                })
        messages.append({"role": "user", "content": tool_results})

    return {"messages": messages}


@app.get("/api/todos")
def get_todos():
    return db.list_todos()


@app.get("/api/events")
def get_events():
    return db.list_events()


frontend_dir = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/")
def index():
    return FileResponse(frontend_dir / "index.html")
