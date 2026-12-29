from django.db import models
from django.contrib.auth.models import User


class CaregiverInvitation(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Accepted', 'Accepted'), ('Rejected', 'Rejected'), ('Revoked', 'Revoked')]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='caregiver_invitations')
    caregiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_caregiver_invitations', null=True, blank=True)
    email = models.EmailField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class CaregiverPermission(models.Model):
    invitation = models.OneToOneField(CaregiverInvitation, on_delete=models.CASCADE, related_name='permission')
    can_view_medicines = models.BooleanField(default=True)
    can_view_reminders = models.BooleanField(default=True)
    can_view_low_stock = models.BooleanField(default=True)

# Create your models here.
