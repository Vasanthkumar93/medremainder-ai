from django.test import TestCase
from django.test import override_settings
from django.contrib.auth.models import User
from django.urls import reverse
from .services import ask_groq


class AIAssistantTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='patient', password='StrongPass123!')
        self.client.login(username='patient', password='StrongPass123!')

    @override_settings(GROQ_API_KEY='')
    def test_missing_api_key_is_graceful(self):
        reply, error = ask_groq([{'role': 'user', 'content': 'How do reminders work?'}])
        self.assertIsNone(reply)
        self.assertIn('unavailable', error)
        response = self.client.get(reverse('ai_assistant:chat'))
        self.assertEqual(response.status_code, 200)

# Create your tests here.
