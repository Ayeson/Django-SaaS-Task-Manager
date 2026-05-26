# Django SaaS Task Manager

Production-ready multi-tenant SaaS Task Manager built with Django 5, DRF, Celery, Stripe, and a glassmorphism UI.

## Stack
- Python 3.12, Django 5, Django REST Framework
- PostgreSQL, Redis, Celery + Celery Beat
- JWT auth (SimpleJWT), drf-spectacular (OpenAPI)
- Stripe subscriptions, Jazzmin admin
- Bootstrap 5, glassmorphism dark UI
- Docker / docker-compose, Gunicorn, WhiteNoise
- Render deployment ready (`render.yaml`)

## Quick start (Docker)
```bash
cp .env.example .env
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```
Open http://localhost:8000

## Quick start (local)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements/dev.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

## API docs
- Swagger UI: `/api/docs/`
- Redoc: `/api/redoc/`
- OpenAPI schema: `/api/schema/`

## Deploy to Render
Push to GitHub, then "New +" → "Blueprint" → pick this repo. `render.yaml` provisions web service, Postgres, Redis, and a Celery worker. Set `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `EMAIL_*` in the Render dashboard.

## Apps
- `accounts` — custom user, JWT, roles, email verification, password reset
- `organizations` — multi-tenant orgs, membership, subdomain switching
- `projects` — projects, members, labels, priorities
- `tasks` — tasks, Kanban statuses, comments, attachments, activity
- `billing` — Stripe plans, subscriptions, webhooks, invoices
- `notifications` — in-app + email + WebSocket (Channels)
- `dashboard` — analytics, charts
- `api` — DRF v1 router, schema

## Tests
```bash
pytest
```

See `docs/` for deployment, env, and API guides.
