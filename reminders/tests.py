from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from medicines.models import Medicine
from .models import Reminder


class ReminderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='patient', password='StrongPass123!')
        self.client.login(username='patient', password='StrongPass123!')
        self.medicine = Medicine.objects.create(user=self.user, name='Test Medicine', stock_quantity=10)

    def test_status_update_and_stock_change(self):
        reminder = Reminder.objects.create(user=self.user, medicine=self.medicine,
                                           scheduled_for=timezone.now())
        response = self.client.post(reverse('reminders:status', args=[reminder.pk, 'Taken']),
                                    {'decrease_stock': 'yes'})
        self.assertEqual(response.status_code, 302)
        reminder.refresh_from_db()
        self.medicine.refresh_from_db()
        self.assertEqual(reminder.status, 'Taken')
        self.assertEqual(self.medicine.stock_quantity, 9)

# Create your tests here.
