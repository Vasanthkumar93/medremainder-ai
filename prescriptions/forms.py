from django import forms
from .models import Prescription


class PrescriptionUploadForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ('image',)

    def clean_image(self):
        image = self.cleaned_data['image']
        allowed = ('image/jpeg', 'image/png', 'image/pjpeg')
        if getattr(image, 'content_type', None) not in allowed:
            raise forms.ValidationError('Only JPG and PNG prescription images are supported.')
        if image.size > 10 * 1024 * 1024:
            raise forms.ValidationError('The image must be 10 MB or smaller.')
        return image
