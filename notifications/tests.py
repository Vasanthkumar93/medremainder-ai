from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch
from medicines.models import Medicine
from reminders.models import Reminder
from .models import NotificationDelivery
from .services import process_due_reminders


class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='patient',
            email='patient@example.com',
            password='StrongPass123!',
        )
        self.user.profile.sms_notifications = True
        self.user.profile.phone_verified = True
        self.user.profile.phone_number = '+919999999999'
        self.user.profile.email_notifications = False
        self.user.profile.save()
        medicine = Medicine.objects.create(user=self.user, name='Vitamin Tablet')
        self.reminder = Reminder.objects.create(
            user=self.user,
            medicine=medicine,
            scheduled_for=timezone.now() - timedelta(minutes=1),
        )

    @override_settings(SMS_PROVIDER='twilio', SMS_API_KEY='key', SMS_API_SECRET='secret', SMS_SENDER_ID='+10000000000')
    @patch('twilio.rest.Client')
    def test_sms_duplicate_prevention_and_mocked_delivery(self, mock_client):
        mock_client.return_value.messages.create.return_value.sid = 'SM_TEST'
        self.assertGreater(process_due_reminders(), 0)
        delivery = NotificationDelivery.objects.get(channel='sms', reminder=self.reminder)
        self.assertEqual(delivery.state, 'sent')
        self.assertEqual(delivery.attempts, 1)
        self.assertEqual(process_due_reminders(), 1)
        self.assertEqual(NotificationDelivery.objects.filter(channel='sms', reminder=self.reminder).count(), 1)

# Create your tests here.
