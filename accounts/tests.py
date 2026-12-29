from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class AuthenticationTests(TestCase):
    def test_registration_creates_user_and_profile(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'patient',
            'email': 'patient@example.com',
            'full_name': 'Test Patient',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='patient')
        self.assertEqual(user.profile.full_name, 'Test Patient')

    def test_login_and_logout(self):
        User.objects.create_user(username='patient', password='StrongPass123!')
        self.assertTrue(self.client.login(username='patient', password='StrongPass123!'))
        self.client.logout()
        self.assertFalse('_auth_user_id' in self.client.session)

# Create your tests here.
