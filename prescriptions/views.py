from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Prescription
from .forms import PrescriptionUploadForm
from .services import extract_text


@login_required
def prescription_list(request):
    return render(request, 'prescriptions/list.html', {'prescriptions': Prescription.objects.filter(user=request.user)})


@login_required
def prescription_upload(request):
    if request.method == 'POST':
        form = PrescriptionUploadForm(request.POST, request.FILES)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.user = request.user
            prescription.original_name = request.FILES['image'].name
            prescription.save()
            try:
                text = extract_text(prescription.image.path)
                prescription.extracted_text = text
                if not text:
                    prescription.processing_error = 'No readable text was detected. Please review the image manually.'
                prescription.save(update_fields=['extracted_text', 'processing_error', 'updated_at'])
            except RuntimeError as exc:
                prescription.processing_error = str(exc)
                prescription.save(update_fields=['processing_error', 'updated_at'])
            messages.info(request, 'OCR complete only if text was detected. Review and confirm it manually.')
            return redirect('prescriptions:detail', pk=prescription.pk)
    else:
        form = PrescriptionUploadForm()
    return render(request, 'prescriptions/upload.html', {'form': form})


@login_required
def prescription_detail(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk, user=request.user)
    if request.method == 'POST':
        prescription.reviewed_text = request.POST.get('reviewed_text', '').strip()
        prescription.is_confirmed = request.POST.get('confirm') == 'yes'
        prescription.save(update_fields=['reviewed_text', 'is_confirmed', 'updated_at'])
        messages.success(request, 'Prescription text reviewed and saved.')
        return redirect('prescriptions:detail', pk=pk)
    return render(request, 'prescriptions/detail.html', {'prescription': prescription})

# Create your views here.
