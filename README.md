# Finance Assistant

Telegram bot that records expenses and income from text or voice, answers questions and generates monthly reports in Brazilian Portuguese.

## How it works

text/voice → FastAPI → Whisper transcription → LLM extracts the entry → validation → PostgreSQL → reply.

## Stack

`Python 3.11+` · `FastAPI` · `Telegram Bot API` · `Groq (Qwen + Whisper)` · `Neon PostgreSQL` · `pytest`

## Run

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Fill `.env`, apply `database/schema.sql` in Neon, then run:

```powershell
uvicorn app.main:app --reload
```

The bot needs an always-on host such as Render, Railway or Fly.io.

## Tests

```powershell
pytest
```
