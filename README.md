# MedReminder AI

MedReminder AI is a Django healthcare SaaS application for medicine records, schedules, stock and expiry tracking, prescription OCR review, caregiver sharing, analytics, reports, and a Groq-powered educational assistant.

## Features

- User registration, login, logout, password reset, profile, and password change
- Isolated demo mode
- Medicine CRUD, search, filtering, stock history, and expiry information
- Daily and weekly reminder records with Taken, Skipped, Missed, Snooze, and history views
- Prescription JPG/PNG upload with EasyOCR extraction and mandatory manual review
- Groq chat integration with medical safety instructions
- Consent-based caregiver invitations
- Real-data analytics plus CSV and PDF exports
- Browser notification permission handling and in-app notification model

## Technology

Python 3.11, Django 5, SQLite/PostgreSQL, Bootstrap 5, Chart.js, EasyOCR, Groq SDK, ReportLab, Gunicorn, and WhiteNoise.

## Windows Setup

```powershell
cd "C:\Users\user\OneDrive\Desktop\major project\medreminder-ai"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Environment

Edit `.env` and set `GROQ_API_KEY` to a valid key only when Groq chat is needed. Set `GROQ_MODEL` to an available Groq model. The application starts and all non-AI features remain usable without a key.

Example:

```text
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Never commit `.env` or expose the key to templates or JavaScript.

## Tests

```powershell
python manage.py test
```

## Render Deployment

1. Push the project to a Git repository.
2. Create a Render PostgreSQL database.
3. Create a Render Web Service from the repository.
4. Set the environment variables `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `GROQ_API_KEY`, `GROQ_MODEL`, and `DATABASE_URL`.
5. Use `./build.sh` as the build command and `gunicorn config.wsgi:application` as the start command.
6. Render can also read `render.yaml` for the provided blueprint.

## Feature Testing

- Registration/login/logout: use `/accounts/register/`.
- Demo: use **Try Demo** on the landing page.
- Medicines: add, edit, delete, search, and manually update stock.
- Reminders: add schedules, mark Taken/Skipped, snooze, and review history.
- Prescriptions: upload a JPG/PNG, then review and confirm extracted text manually.
- AI: open the AI Assistant. It clearly reports when Groq is unavailable.
- Caregivers: invite an existing or future user email, accept/reject from an account with that email, and revoke access.
- Reports: open Analytics and export CSV/PDF.
- Notifications: open Profile > Notification settings. Configure email, browser, and SMS preferences.

## SMS and Background Notifications

SMS is implemented through Twilio. Set these environment variables:

```text
SMS_PROVIDER=twilio
SMS_API_KEY=your_twilio_account_sid
SMS_API_SECRET=your_twilio_auth_token
SMS_SENDER_ID=your_registered_twilio_number
REDIS_URL=redis_connection_url
```

For production, a verified phone number is required. Twilio and approved sender/template rules vary by country. Indian deployment may require DLT registration and approved sender/template IDs from the chosen SMS provider.

Without SMS credentials, SMS delivery is reported as not configured and the application remains usable. Automated tests mock Twilio and send no real SMS.

Run Celery locally when Redis is available:

```powershell
celery -A config worker --loglevel=info
celery -A config beat --loglevel=info
```

On Render, `render.yaml` includes the web service, Celery worker, Celery beat worker, and Redis service.

## Security and Limitations

The app uses Django authentication, CSRF protection, password hashing, ownership checks, upload limits, environment variables, HTTPS settings in production, and PostgreSQL support. Browser notifications are only possible with user permission and cannot be guaranteed while the browser is closed. EasyOCR and AI outputs can be inaccurate. The assistant is educational and must not replace a qualified healthcare professional.
