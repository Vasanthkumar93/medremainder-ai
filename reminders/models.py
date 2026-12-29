from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from medicines.models import Medicine


class Reminder(models.Model):
    FREQUENCY_CHOICES = [('Daily', 'Daily'), ('Weekly', 'Weekly')]
    STATUS_CHOICES = [('Upcoming', 'Upcoming'), ('Taken', 'Taken'), ('Skipped', 'Skipped'), ('Missed', 'Missed')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reminders')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='reminders')
    scheduled_for = models.DateTimeField()
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default='Daily')
    start_date = models.DateField(default=timezone.localdate)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Upcoming')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['scheduled_for']
        constraints = [models.UniqueConstraint(fields=['user', 'medicine', 'scheduled_for'], name='unique_reminder_time')]

    def __str__(self):
        return f"{self.medicine.name} - {self.scheduled_for}"


class ReminderHistory(models.Model):
    reminder = models.ForeignKey(Reminder, on_delete=models.CASCADE, related_name='history')
    status = models.CharField(max_length=10)
    note = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
