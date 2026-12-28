# Portfolio Chatbot

I built this chatbot so recruiters and anyone curious about my work can just ask questions about my projects, skills, education, and experience instead of reading through a static resume.

Live demo: https://portfolio-chatbot-0si2.onrender.com/

(Hosted on Render's free tier, so if nobody has used it in a while it might take 30-60 seconds to wake up.)

## How it works

Before answering anything, every message goes through two steps:

1. **Topic check** – A quick structured-output check (using Pydantic) makes sure the question is actually about my professional background. If someone asks something unrelated or tries to mess with the prompt, the bot politely redirects them.
2. **Grounded answer** – If the question is on-topic, the bot answers using only my `profile.json` file. I also included my project notes, limitations, and growth areas in there so it stays honest and doesn't make things up.

Responses stream in real time using FastAPI's `StreamingResponse` (NDJSON), so you see short status updates and the reply as it's being generated. There's also a simple per-IP rate limit (10 requests per 60 seconds) to keep it from getting spammed.

## Tech used

- Python & FastAPI
- Groq API (`openai/gpt-oss-120b`)
- Pydantic
- python-dotenv
- Plain HTML, CSS, and JavaScript for the chat UI
- Deployed on Render

## Files

- `app.py` – FastAPI app, rate limiting, and the `/chat` streaming endpoint
- `chatbot.py` – Topic checker, system prompt, and Groq streaming code
- `models.py` – Pydantic schema for the profile data
- `profile.json` – Structured info about my background, projects, and skills
- `build_profile.py` – Helper script to build `profile.json` (uses `pypdf` and `python-docx`)
- `static/index.html` – The frontend chat page

## Running it locally

```bash
git clone https://github.com/BhushanMalviya02/portfolio-chatbot.git
cd portfolio-chatbot
pip install -r requirements.txt
