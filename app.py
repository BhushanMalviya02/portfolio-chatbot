import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel

from chatbot import chat

app = FastAPI()


class ChatRequest(BaseModel):
    question: str
    history: list[dict] = []


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/chat")
def chat_endpoint(request: ChatRequest):

    def event_stream():
        for event in chat(request.question, request.history):
            yield json.dumps(event) + "\n"

    return StreamingResponse(event_stream(), media_type="application/x-ndjson")