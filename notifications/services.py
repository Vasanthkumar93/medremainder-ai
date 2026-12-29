import os
from django.utils import timezone
from django.db import IntegrityError
from django.core.mail import send_mail
from django.conf import settings
from .models import Notification, NotificationDelivery


def send_sms(phone_number, medicine_name, scheduled_time):
    if not phone_number:
        return False, 'Verified phone number is missing.'
    if not settings.SMS_API_KEY or not settings.SMS_API_SECRET:
        return False, 'SMS provider is not configured.'
    provider = settings.SMS_PROVIDER.lower()
    if provider != 'twilio':
        return False, 'SMS provider is unsupported. Configure SMS_PROVIDER=twilio.'
    try:
        from twilio.rest import Client
        client = Client(settings.SMS_API_KEY, settings.SMS_API_SECRET)
        message = client.messages.create(
            body=(
                'MedReminder AI: Your scheduled medicine reminder is due now.\n'
                f'Medicine: {medicine_name}\n'
                f'Time: {scheduled_time}\n'
                'Please follow your prescribed instructions.'
            ),
            from_=settings.SMS_SENDER_ID,
            to=phone_number,
        )
        return True, getattr(message, 'sid', '')
    except Exception as exc:
        return False, f'SMS provider delivery failed: {exc}'


def send_email_reminder(user, medicine_name, scheduled_time):
    if not user.email:
        return False, 'Email address is missing.'
    try:
        send_mail(
            'MedReminder AI: Medicine reminder',
            f'Medicine: {medicine_name}\nScheduled time: {scheduled_time}\nPlease follow your prescribed instructions.',
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'no-reply@medreminder.local',
            [user.email],
            fail_silently=False,
        )
        return True, ''
    except Exception as exc:
        return False, f'Email delivery failed: {exc}'


def process_due_reminders():
    from reminders.models import Reminder
    processed = 0
    now = timezone.now()
    due = Reminder.objects.filter(status='Upcoming', scheduled_for__lte=now)
    for reminder in due:
        profile = reminder.user.profile
        title = 'Medicine reminder due'
        message = f'{reminder.medicine.name} is due at {timezone.localtime(reminder.scheduled_for):%I:%M %p}.'
        notification, _ = Notification.objects.get_or_create(
            user=reminder.user,
            dedupe_key=f'reminder-{reminder.pk}',
            defaults={'title': title, 'message': message, 'notification_type': 'Reminder'},
        )
        try:
            in_app, _ = NotificationDelivery.objects.get_or_create(
                notification=notification,
                reminder=reminder,
                channel='in_app',
                defaults={'state': 'delivered'},
            )
        except IntegrityError:
            in_app = None

        if profile.email_notifications:
            delivery, created = NotificationDelivery.objects.get_or_create(
                notification=notification,
                reminder=reminder,
                channel='email',
                defaults={'state': 'pending'},
            )
            if created:
                delivery.attempts += 1
                success, detail = send_email_reminder(reminder.user, reminder.medicine.name,
                                                      timezone.localtime(reminder.scheduled_for).strftime('%I:%M %p'))
                delivery.state = 'sent' if success else 'failed'
                delivery.error = '' if success else detail[:255]
                delivery.save(update_fields=['attempts', 'state', 'error', 'updated_at'])

        if profile.sms_notifications and profile.phone_verified:
            delivery, created = NotificationDelivery.objects.get_or_create(
                notification=notification,
                reminder=reminder,
                channel='sms',
                defaults={'state': 'pending'},
            )
            if created:
                delivery.attempts += 1
                success, detail = send_sms(
                    profile.phone_number,
                    reminder.medicine.name,
                    timezone.localtime(reminder.scheduled_for).strftime('%I:%M %p'),
                )
                delivery.state = 'sent' if success else 'failed'
                delivery.provider_message_id = detail[:255] if success else ''
                delivery.error = '' if success else detail[:255]
                delivery.save(update_fields=['attempts', 'state', 'provider_message_id', 'error', 'updated_at'])

        if profile.browser_notifications:
            try:
                NotificationDelivery.objects.get_or_create(
                    notification=notification,
                    reminder=reminder,
                    channel='browser',
                    defaults={'state': 'pending'},
                )
            except IntegrityError:
                pass
        processed += 1
    return processed
