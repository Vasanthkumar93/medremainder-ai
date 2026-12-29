from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    TYPE_CHOICES = [('Reminder', 'Reminder'), ('Stock', 'Stock'), ('Expiry', 'Expiry'), ('Caregiver', 'Caregiver'), ('System', 'System')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=150)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='System')
    is_read = models.BooleanField(default=False)
    dedupe_key = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'is_read'])]


class NotificationDelivery(models.Model):
    CHANNEL_CHOICES = [('sms', 'SMS'), ('email', 'Email'), ('browser', 'Browser'), ('in_app', 'In-app')]
    STATE_CHOICES = [('pending', 'Pending'), ('sent', 'Sent'), ('delivered', 'Delivered'), ('failed', 'Failed')]
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='deliveries')
    reminder = models.ForeignKey('reminders.Reminder', on_delete=models.SET_NULL, null=True, blank=True)
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    state = models.CharField(max_length=12, choices=STATE_CHOICES, default='pending')
    provider_message_id = models.CharField(max_length=255, blank=True)
    error = models.CharField(max_length=255, blank=True)
    attempts = models.PositiveIntegerField(default=0)
    next_retry = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['reminder', 'channel'], name='unique_reminder_channel')
        ]

# Create your models here.
