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

### Register the webhook

Telegram only delivers messages after you register the public HTTPS address of the app. `secret_token` must be the same value as `TELEGRAM_WEBHOOK_SECRET` (letters, digits, `_` and `-` only):

```bash
curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook" \
  -d "url=https://<your-host>/telegram/webhook" \
  -d "secret_token=<TELEGRAM_WEBHOOK_SECRET>"
```

Telegram sends the secret back in the `X-Telegram-Bot-Api-Secret-Token` header, and the app answers 401 to any request without it. To check the registration, open `https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getWebhookInfo`.

## Tests

```powershell
pytest
```
