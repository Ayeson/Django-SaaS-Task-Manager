# Email Confirmation System

A Django-based email service that sends confirmation emails automatically after the main email is delivered.

## Features

- **Email Management**: Create, draft, and send emails
- **Automatic Confirmations**: Confirmation emails sent automatically after main email is delivered
- **Status Tracking**: Track email status (draft, pending, sent, confirmed, failed)
- **Celery Integration**: Async email sending with background tasks
- **Admin Dashboard**: Full admin interface for managing emails
- **RESTful API**: Complete API for email operations

## Architecture

### Models

**Email Model** (`apps/emails/models.py`):
- `sender`: ForeignKey to User
- `recipient_email`: Email address of recipient
- `recipient_name`: Name of recipient
- `subject`: Email subject
- `body`: Email body/content
- `status`: Current status (draft, pending, sent, confirmed, failed)
- `created_at`, `sent_at`, `confirmed_at`: Timestamps
- `error_message`: Error details if failed
- `is_confirmation`: Boolean flag for confirmation emails
- `parent_email`: Reference to original email

### Celery Tasks

**`send_email_task(email_id)`**:
- Sends the main email
- Marks it as sent
- Queues confirmation email task

**`send_confirmation_email_task(parent_email_id)`**:
- Creates a confirmation email
- Sends it to the recipient
- Marks confirmation as confirmed

## API Endpoints

### Base URL: `/api/v1/emails/`

#### List Emails
```
GET /api/v1/emails/
```
Query parameters:
- `status`: Filter by status (draft, sent, confirmed, etc.)
- `recipient_email`: Filter by recipient
- `search`: Search in subject, recipient_email, recipient_name
- `ordering`: Order by created_at, sent_at, status

Response:
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "sender": 1,
      "sender_name": "John Doe",
      "sender_email": "john@example.com",
      "recipient_email": "user@example.com",
      "recipient_name": "Jane Smith",
      "subject": "Welcome Email",
      "body": "Welcome to our platform...",
      "status": "confirmed",
      "created_at": "2024-01-15T10:30:00Z",
      "sent_at": "2024-01-15T10:30:05Z",
      "confirmed_at": "2024-01-15T10:30:15Z",
      "error_message": null,
      "is_confirmation": false,
      "parent_email": null,
      "confirmation_count": 1
    }
  ]
}
```

#### Create Email
```
POST /api/v1/emails/
Content-Type: application/json
Authorization: Bearer {token}

{
  "recipient_email": "user@example.com",
  "recipient_name": "Jane Smith",
  "subject": "Welcome Email",
  "body": "Welcome to our platform!"
}
```

Response:
```json
{
  "id": 1,
  "status": "draft",
  "created_at": "2024-01-15T10:30:00Z",
  ...
}
```

#### Get Email Details
```
GET /api/v1/emails/{id}/
Authorization: Bearer {token}
```

#### Update Email (Draft only)
```
PUT /api/v1/emails/{id}/
PATCH /api/v1/emails/{id}/
Authorization: Bearer {token}

{
  "subject": "Updated Subject",
  "body": "Updated body..."
}
```

#### Delete Email
```
DELETE /api/v1/emails/{id}/
Authorization: Bearer {token}
```

#### Send Email
```
POST /api/v1/emails/{id}/send/
Authorization: Bearer {token}
```

Response:
```json
{
  "message": "Email queued for sending",
  "email_id": 1,
  "status": "pending"
}
```

The system will:
1. Immediately mark email as "pending"
2. Queue the send task to Celery
3. Send the main email
4. Create and send confirmation email
5. Update statuses to "sent" and "confirmed"

#### Get Confirmation Emails
```
GET /api/v1/emails/{id}/confirmations/
Authorization: Bearer {token}
```

Returns list of all confirmation emails sent for this email.

#### Get Stats
```
GET /api/v1/emails/stats/
Authorization: Bearer {token}
```

Response:
```json
{
  "total": 50,
  "draft": 5,
  "pending": 2,
  "sent": 30,
  "confirmed": 30,
  "failed": 1
}
```

## Installation & Setup

1. **Migrations are already applied** (done in container)
   ```bash
   docker compose exec web python manage.py migrate emails
   ```

2. **Access Admin Dashboard**
   - URL: http://localhost:8000/admin/
   - Section: Emails → Emails
   - View all emails, status, timestamps, error messages

3. **API Usage**
   - Get authentication token from `/api/v1/accounts/login/`
   - Use Bearer token in Authorization header

## Workflow Example

### Manual Testing via API

```bash
# 1. Get auth token
curl -X POST http://localhost:8000/api/v1/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"youruser","password":"yourpass"}'

# Response includes access token
# {"access":"eyJ0eXAiOiJKV1QiLC...","refresh":"eyJ0eXAiOiJKV1QiLC..."}

# 2. Create email draft
curl -X POST http://localhost:8000/api/v1/emails/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLC..." \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_email": "john@example.com",
    "recipient_name": "John Doe",
    "subject": "Your Account Has Been Created",
    "body": "Welcome! Your account is ready to use."
  }'

# Response includes email ID
# {"id":42,"status":"draft",...}

# 3. Send email (triggers confirmation flow)
curl -X POST http://localhost:8000/api/v1/emails/42/send/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLC..." \
  -H "Content-Type: application/json"

# Response: {"message":"Email queued for sending","email_id":42,"status":"pending"}

# 4. Check status (wait a moment for async tasks)
sleep 2
curl -X GET http://localhost:8000/api/v1/emails/42/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLC..."

# Status should be "sent" or "confirmed"

# 5. View confirmation emails
curl -X GET http://localhost:8000/api/v1/emails/42/confirmations/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLC..."

# 6. Get stats
curl -X GET http://localhost:8000/api/v1/emails/stats/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLC..."
```

## Email Configuration

Emails are configured in Django settings (`config/settings.py`):

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="noreply@example.com")
```

### Setting Up Real Email (Production)

Add to `.env`:
```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=noreply@yourcompany.com
```

For Gmail: Use [App Passwords](https://myaccount.google.com/apppasswords)

## Database Schema

```sql
-- Email table
CREATE TABLE emails_email (
  id BIGINT PRIMARY KEY,
  sender_id BIGINT NOT NULL REFERENCES auth_user(id),
  recipient_email VARCHAR(254) NOT NULL,
  recipient_name VARCHAR(255),
  subject VARCHAR(255) NOT NULL,
  body TEXT NOT NULL,
  status VARCHAR(20) NOT NULL,
  created_at TIMESTAMP NOT NULL,
  sent_at TIMESTAMP,
  confirmed_at TIMESTAMP,
  error_message TEXT,
  is_confirmation BOOLEAN DEFAULT FALSE,
  parent_email_id BIGINT REFERENCES emails_email(id)
);

-- Indexes
CREATE INDEX idx_sender_created ON emails_email(sender_id, created_at DESC);
CREATE INDEX idx_status_created ON emails_email(status, created_at DESC);
CREATE INDEX idx_recipient ON emails_email(recipient_email);
```

## Troubleshooting

### Emails not sending?
1. Check Celery is running: `docker compose ps celery`
2. Check Celery logs: `docker compose logs celery`
3. Verify email config in `.env` and settings
4. Check EMAIL_BACKEND is not console

### Confirmation emails not created?
1. Check parent email status is "sent"
2. Check Celery logs for errors
3. Verify recipient_email is valid

### Admin page not showing emails?
1. Check app is installed: `apps.emails` in INSTALLED_APPS
2. Run migrations: `python manage.py migrate emails`
3. Restart web container

## Files Created

```
apps/emails/
├── __init__.py           # Package init
├── models.py             # Email model
├── serializers.py        # DRF serializers
├── views.py              # ViewSets and API endpoints
├── tasks.py              # Celery tasks
├── admin.py              # Django admin configuration
├── apps.py               # App configuration
├── urls.py               # URL routing
└── migrations/
    └── 0001_initial.py   # Initial database migration
```

## Next Steps

- Add email templates (HTML emails)
- Add scheduled email sending
- Add email retry logic
- Add webhooks for email events
- Add email analytics (opens, clicks)
- Add bulk email sending
- Integrate with email service (SendGrid, AWS SES, etc.)
