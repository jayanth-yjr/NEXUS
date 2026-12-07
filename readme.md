# NEXUS

NEXUS generates research-backed learning roadmaps with a two-agent CrewAI workflow. The Django app supports individual accounts, private roadmap history, and background generation jobs.

## Local setup

Requirements: Python 3.11+, Redis, and a Groq API key.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp example.env .env
```

Set `GROQ_API_KEY` in `.env`, then start Redis and run database migrations:

```bash
python manage.py migrate
```

In separate terminals, start the web app and the Celery worker:

```bash
python manage.py runserver
celery -A nexus_web worker --loglevel=info
```

Open <http://127.0.0.1:8000/> and create an account. Each account can view only its own roadmap requests. Generation is asynchronous; Redis must be available when submitting requests.

## Configuration

`example.env` lists supported environment variables. For production, set a unique `DJANGO_SECRET_KEY`, `DEBUG=false`, and an appropriate `ALLOWED_HOSTS`. Set `DATABASE_URL` to a managed PostgreSQL database and `CELERY_BROKER_URL` to a protected Redis instance. Do not commit `.env` or API keys.

## Checks

```bash
python manage.py check
python manage.py test
```

The original command-line entry point remains available:

```bash
python nexus.py
```
