# Seen

Seen is a privacy-first Progressive Web App for emotional presence and relationship follow-through. It helps a user notice, ask, listen, remember, and repair without partner monitoring, relationship scoring, public sharing, or therapy claims.

The repository now contains the MVP application skeleton described in the business case and project charter:

```text
backend/   Django + Django REST Framework API
frontend/  React + TypeScript + Vite PWA
e2e/       Playwright smoke test
docs/      Privacy and delivery notes
```

## Current MVP Features

- Token-based registration and login.
- User-owned partner profiles.
- Emotional needs.
- Silent burden tracker.
- Daily check-ins with optional follow-up creation.
- Guided Today flow that recommends one next caring action.
- Follow-up completion and snooze controls.
- Presence Mode records.
- Repair moment records.
- Weekly reviews.
- Privacy-safe PWA push subscription support for generic follow-up reminders.
- Data export and account deletion.
- Installable PWA manifest and service worker that avoids API response caching.

## Run Locally

Backend:

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py runserver
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## Tests

Backend:

```bash
cd backend
python3 manage.py test
```

Frontend:

```bash
cd frontend
npm run test
npm run build
```

E2E:

```bash
npx playwright test
```

## Production Deployment

See [docs/production-deployment.md](docs/production-deployment.md) before deploying Seen with real data. The deployment guide includes environment variables, HTTPS/reverse-proxy notes, privacy checks, backup guidance, and current production gaps.

## Product Guardrail

Every feature must support one or more of: Notice, Ask, Listen, Remember, Repair. If a feature does not clearly support those actions, challenge it before implementation.
