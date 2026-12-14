# Finance Assistant

A FastAPI Telegram bot for tracking expenses and income in Brazilian Portuguese.
It uses Groq for voice transcription and intent extraction, validates entries
and stores them in PostgreSQL for queries and monthly reports.

## Local setup

Use Python 3.11 or later. The tests run offline with fake services.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
```

For the bot, copy [.env.example](.env.example) to `.env` and set the Telegram
token, webhook secret, Groq API key and database URL. Apply the
[SQL schema](database/schema.sql) to PostgreSQL, including existing databases.
PostgreSQL saves the Telegram update ID and the ledger change in one transaction.
Retries can still call the model, but each update changes the ledger only once.

```sh
uvicorn app.main:app --reload
```

Register the public HTTPS URL ending in `/telegram/webhook` with Telegram's
`setWebhook`, using the same `secret_token` as `TELEGRAM_WEBHOOK_SECRET`.
Check `GET /health` for service status.

[MIT license](LICENSE)
