from django.db import models
from django.contrib.auth.models import User


class Prescription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prescriptions')
    image = models.FileField(upload_to='prescriptions/%Y/%m/')
    original_name = models.CharField(max_length=255)
    extracted_text = models.TextField(blank=True)
    reviewed_text = models.TextField(blank=True)
    is_confirmed = models.BooleanField(default=False)
    processing_error = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Create your models here.
