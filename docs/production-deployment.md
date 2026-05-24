# Seen Production Deployment Guide

Seen stores intimate relationship notes, follow-ups, check-ins, repair moments, and reflection data. Treat production deployment as a privacy and security task, not only a hosting task.

This guide describes a conservative production path for the current Django REST API and React/Vite PWA.

## Production Status

The current repository is an MVP foundation. Before using it with real sensitive data, complete the hardening checklist in this guide.

Do not deploy with:

- `DJANGO_DEBUG=1`
- the default `DJANGO_SECRET_KEY`
- default database passwords
- plain HTTP
- public database or Redis ports
- raw request/body logging

## Architecture

Recommended production services:

```text
Browser
  -> HTTPS reverse proxy
  -> Built React PWA static files
  -> /api/ proxied to Django

Django
  -> PostgreSQL
  -> Redis
  -> Celery worker for reminders
```

Recommended components:

- Frontend: static Vite build served by Nginx, Caddy, or a managed static host.
- Backend: Django served by Gunicorn or another WSGI server.
- Database: PostgreSQL with encrypted backups.
- Queue/cache: Redis on a private network only.
- Background jobs: Celery worker using Redis as broker.
- TLS: HTTPS only.

## Required Environment Variables

Create production secrets outside Git. A `.env.production` file can be used on a private server, but it must not be committed.
Use `.env.example` as a starting template and replace every placeholder before deployment.

```bash
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=seen.example.com,www.seen.example.com

POSTGRES_DB=seen
POSTGRES_USER=seen
POSTGRES_PASSWORD=replace-with-a-strong-password
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

CELERY_BROKER_URL=redis://redis:6379/0

WEB_PUSH_VAPID_PUBLIC_KEY=replace-with-vapid-public-key
WEB_PUSH_VAPID_PRIVATE_KEY=replace-with-vapid-private-key
WEB_PUSH_ADMIN_EMAIL=admin@example.com
VITE_WEB_PUSH_VAPID_PUBLIC_KEY=replace-with-vapid-public-key

DJANGO_SECURE_SSL_REDIRECT=1
DJANGO_SESSION_COOKIE_SECURE=1
DJANGO_CSRF_COOKIE_SECURE=1
DJANGO_SECURE_HSTS_SECONDS=31536000
DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=1
# Enable only after the domain is permanently HTTPS-ready.
DJANGO_SECURE_HSTS_PRELOAD=0
```

Generate a Django secret key with:

```bash
python - <<'PY'
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
PY
```

## Backend Setup

Install dependencies:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run checks and migrations:

```bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py test
```

Start Django with a production WSGI server:

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

`gunicorn` is included in `backend/requirements.txt`.

## Frontend Setup

Install and build the PWA:

```bash
cd /srv/seen
npm install
npm run test
npm run build
```

Serve `frontend/dist/` as static files. Configure the reverse proxy so:

- static routes serve the React build
- `/api/` routes proxy to Django on port `8000`
- unknown frontend routes fall back to `index.html`

## Reverse Proxy Example

Example Nginx shape:

```nginx
server {
    listen 443 ssl http2;
    server_name seen.example.com;

    root /srv/seen/frontend/dist;
    index index.html;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Use Certbot, Caddy, a cloud load balancer, or another trusted TLS provider for certificates.

## Docker Notes

The included `docker-compose.yml` is development-oriented. Before using Docker in production:

- move secrets into environment files or a secret manager
- set `DJANGO_DEBUG=0`
- remove public `postgres` and `redis` port mappings
- use persistent volumes with a backup plan
- run Django behind a production WSGI server
- add a Celery worker service
- add a reverse proxy service with HTTPS

Do not expose PostgreSQL or Redis directly to the internet.

The current Dockerfiles run development servers. They are useful for local validation, but production Docker images should build the frontend into static files and run Django through Gunicorn.

## Celery And Reminders

The project includes Celery wiring for privacy-safe follow-up reminders. Push payloads are generic only and must not include partner names, burdens, notes, repair details, check-in text, or emotional content.

Generate Web Push VAPID keys with a trusted local tool such as `pywebpush` or your deployment secret manager. Store the private key only in backend/server secrets. The public key is also exposed to the frontend through `VITE_WEB_PUSH_VAPID_PUBLIC_KEY`.

Run a worker:

```bash
cd backend
source .venv/bin/activate
celery -A config worker --loglevel=INFO
```

Run Celery Beat so due follow-ups are checked regularly:

```bash
celery -A config beat --loglevel=INFO
```

Reminder notification text must remain privacy-preserving. Do not include partner names, burdens, check-in notes, repair details, or emotional content in notification text.

## Privacy And Security Checklist

Before production use, verify:

- All sensitive API routes require authentication.
- User-owned querysets are scoped to the authenticated user.
- Cross-user access tests pass.
- No sensitive emotional content is logged.
- Service worker caching excludes `/api/`.
- Push notifications display generic reminder text only.
- HTTPS is enforced.
- `DJANGO_DEBUG=0`.
- `DJANGO_SECRET_KEY` is strong and private.
- Secure cookies are enabled.
- HSTS is configured intentionally.
- Database credentials are strong and private.
- PostgreSQL and Redis are private-network only.
- Backups are encrypted and access-controlled.
- Data export works.
- Account deletion works.
- UI copy avoids therapy claims, shame, scores, surveillance, and partner-as-task language.

## Backup And Restore

Create regular encrypted PostgreSQL backups:

```bash
pg_dump "$DATABASE_URL" | gzip > seen-$(date +%Y-%m-%d).sql.gz
```

Store backups somewhere private with access controls. Because Seen data is intimate, backups are sensitive too.

Test restore before depending on backups:

```bash
gunzip -c seen-YYYY-MM-DD.sql.gz | psql "$DATABASE_URL"
```

## Release Checklist

Run these before every production release:

```bash
cd backend
python manage.py check --deploy
python manage.py collectstatic --noinput
python manage.py test

cd ..
npm install
npm run test
npm run build
npx playwright test
```

Then manually verify:

- register, login, logout
- create a partner profile
- add an emotional need
- add a silent burden
- save a check-in with follow-up
- complete and snooze follow-ups
- start a Presence Mode session
- save a repair moment
- save a weekly review
- export data
- delete account

## Current Production Gaps

These items should be finished before a real pilot:

- Authenticated Playwright flows are still minimal.
- Logging has a basic safe default but still needs an infrastructure-level audit.
- Rate limiting is not implemented yet.
- Production Docker images are not implemented yet; current Dockerfiles run development servers.
- Deployment has not been tested on a live HTTPS host.

## Product Guardrails

Seen must stay focused on helping the user notice, ask, listen, remember, and repair.

Do not add or deploy:

- relationship scores
- partner mood scoring
- partner monitoring
- location tracking
- public sharing
- social feeds
- manipulative notification loops
- AI therapist claims
- abuse-enabling features
