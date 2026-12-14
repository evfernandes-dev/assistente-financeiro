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

## Optional offline comparison

The [dataset](evaluation/expenses.csv) contains 96 training and 48 held-out
synthetic Portuguese messages across eight expense categories. Download
[Qwen2.5-1.5B Instruct Q4_K_M][model] and run from the project root on
Python 3.12 (CPU, C++ compiler required for the source build).

```sh
pip install scikit-learn==1.7.2 llama-cpp-python==0.3.19
python -m evaluation.compare path/to/model.gguf
```

| Classifier | Correct | Macro F1 |
| --- | ---: | ---: |
| TF-IDF + logistic regression | 33/48 | 0.701 |
| Zero-shot Qwen, numeric choices | 12/48 | 0.190 |
| Zero-shot Qwen, category names | 38/48 | 0.785 |

Four-fold cross-validation selected `C=0.1`. The classifier labeled a ride to
college as education. The exploratory name prompt, tested after seeing the
numeric results, labeled condo fees as Other. These scores describe only
this synthetic split.

[model]: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf

[MIT license](LICENSE)
