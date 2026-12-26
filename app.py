import json
import time

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel

from chatbot import chat

app = FastAPI()

# ---------- simple rate limit ----------
MAX_REQUESTS = 10        # allowed questions...
WINDOW_SECONDS = 60      # ...per this many seconds
visits = {}              # {"ip address": [time1, time2, ...]}


def too_many_requests(ip):
    now = time.time()
    # keep only the visits from the last 60 seconds
    recent = [t for t in visits.get(ip, []) if now - t < WINDOW_SECONDS]

    if len(recent) >= MAX_REQUESTS:
        visits[ip] = recent
        return True

    recent.append(now)
    visits[ip] = recent
    return False


class ChatRequest(BaseModel):
    question: str
    history: list[dict] = []


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/chat")
def chat_endpoint(body: ChatRequest, request: Request):
    # find who is asking (on Render, the real IP is in this header)
    ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()

    if too_many_requests(ip):
        def limited():
            yield json.dumps({"type": "error", "text": "You're sending messages too fast. Please wait a minute and try again."}) + "\n"
        return StreamingResponse(limited(), media_type="application/x-ndjson")

    def event_stream():
        for event in chat(body.question, body.history):
            yield json.dumps(event) + "\n"

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")