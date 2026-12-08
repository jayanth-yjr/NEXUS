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

Open <http://127.0.0.1:8000/> and create an account. Each account can view only its own roadmap requests. Requests collect the topic, experience level, duration, and weekly study time. Research and roadmap-planning agents run asynchronously; failed jobs are retried up to two times.

## Run with Docker Compose

Copy the example environment, replace the placeholder secrets, then launch the web app, worker, PostgreSQL, and Redis:

```bash
cp example.env .env
# Set DJANGO_SECRET_KEY, GROQ_API_KEY, POSTGRES_PASSWORD, and ALLOWED_HOSTS in .env.
docker compose up --build
```

Visit <http://127.0.0.1:8000/>. The web service runs migrations and collects static assets on startup. Persistent database and Redis data use named Docker volumes. The Compose setup is for local HTTP development only and disables secure cookies; do not expose it directly to the public internet. A production deployment needs HTTPS, secure cookies, a secret key, appropriate hosts and CSRF origins, and protected database and Redis services.

## Configuration

`example.env` lists supported environment variables. For production, set a unique `DJANGO_SECRET_KEY`, `DEBUG=false`, and an appropriate `ALLOWED_HOSTS`. Set `CSRF_TRUSTED_ORIGINS` when serving behind a public hostname. Set `DATABASE_URL` to a managed PostgreSQL database and `CELERY_BROKER_URL` to a protected Redis instance. Use URL-safe characters in `POSTGRES_PASSWORD` when using the Compose-generated database URL. Do not commit `.env` or API keys. The unauthenticated `/readyz/` endpoint checks database readiness.

## Checks

```bash
python manage.py check
python manage.py test
```

The original command-line entry point remains available:

```bash
python nexus.py
```

The original CLI reads `GROQ_API_KEY` from the process environment; Django loads `.env` automatically.
