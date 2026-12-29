from celery import shared_task
from .services import process_due_reminders


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=60, max_retries=3)
def process_reminder_notifications(self):
    return process_due_reminders()
