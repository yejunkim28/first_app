# first_app

A personal AI assistant web app. Chat with it to get answers, and it can manage your to-do list and schedule directly through the conversation.

- Backend: FastAPI + Anthropic API (Python)
- Frontend: plain HTML/CSS/JS

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your ANTHROPIC_API_KEY
uvicorn main:app --reload --app-dir backend
```

Then open http://localhost:8000
