# Render Deployment

1. Push the repo to GitHub.
2. In Render, **New +** → **Blueprint** → select the repo. `render.yaml` provisions:
   - PostgreSQL (`taskmanager-db`)
   - Redis (`taskmanager-redis`)
   - Web service (Gunicorn)
   - Worker service (Celery)
3. In the web/worker dashboards, set:
   - `STRIPE_PUBLIC_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`
   - `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (optional)
4. After first deploy, open a shell: `python manage.py createsuperuser`.
5. Point Stripe webhook to `https://<your-app>.onrender.com/billing/webhook/`.

Static files are served by WhiteNoise. SSL is auto. `DEBUG=0` is enforced.
