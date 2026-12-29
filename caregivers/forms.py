from django import forms
from .models import CaregiverInvitation


class CaregiverInviteForm(forms.ModelForm):
    class Meta:
        model = CaregiverInvitation
        fields = ('email',)
