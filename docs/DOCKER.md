# Docker

```bash
cp .env.example .env
docker compose up --build
docker compose exec web python manage.py createsuperuser
```
- Web: http://localhost:8000
- Admin: http://localhost:8000/admin
- API: http://localhost:8000/api/v1/docs/
- Nginx (optional): http://localhost
