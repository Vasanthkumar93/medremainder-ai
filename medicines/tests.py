from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Medicine


class MedicineTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='patient', password='StrongPass123!')
        self.other = User.objects.create_user(username='other', password='StrongPass123!')
        self.client.login(username='patient', password='StrongPass123!')

    def test_create_and_data_isolation(self):
        response = self.client.post(reverse('medicines:create'), {
            'name': 'Aspirin',
            'category': 'Tablet',
            'start_date': '2026-12-29',
            'stock_quantity': 20,
            'low_stock_threshold': 5,
        })
        self.assertEqual(response.status_code, 302)
        medicine = Medicine.objects.get(name='Aspirin')
        self.assertEqual(medicine.user, self.user)
        response = self.client.get(reverse('medicines:detail', args=[medicine.pk]))
        self.assertEqual(response.status_code, 200)
        medicine.user = self.other
        medicine.save()
        response = self.client.get(reverse('medicines:detail', args=[medicine.pk]))
        self.assertEqual(response.status_code, 404)

# Create your tests here.
