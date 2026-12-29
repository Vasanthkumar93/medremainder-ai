import csv
from io import BytesIO
from datetime import datetime, timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from reminders.models import Reminder
from medicines.models import Medicine
from reportlab.pdfgen import canvas


def date_range(request):
    end = timezone.localdate()
    period = request.GET.get('period', 'weekly')
    start = end - timedelta(days=7 if period == 'weekly' else 30)
    return start, end, period


@login_required
def analytics(request):
    start, end, period = date_range(request)
    start_dt = timezone.make_aware(datetime.combine(start, datetime.min.time()))
    end_dt = timezone.make_aware(datetime.combine(end + timedelta(days=1), datetime.min.time()))
    reminders = Reminder.objects.filter(user=request.user, scheduled_for__gte=start_dt, scheduled_for__lt=end_dt)
    context = {
        'period': period,
        'taken': reminders.filter(status='Taken').count(),
        'skipped': reminders.filter(status='Skipped').count(),
        'missed': reminders.filter(status='Missed').count(),
        'total': reminders.count(),
        'medicines': Medicine.objects.filter(user=request.user),
    }
    return render(request, 'analytics/index.html', context)


@login_required
def export_csv(request):
    start, end, period = date_range(request)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="medreminder-report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Medicine', 'Scheduled For', 'Status'])
    for reminder in Reminder.objects.filter(user=request.user, scheduled_for__date__range=(start, end)):
        writer.writerow([reminder.medicine.name, timezone.localtime(reminder.scheduled_for), reminder.status])
    return response


@login_required
def export_pdf(request):
    start, end, period = date_range(request)
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.setTitle('MedReminder AI Report')
    pdf.drawString(72, 800, 'MedReminder AI Medication Report')
    pdf.drawString(72, 780, f'Period: {start} to {end}')
    y = 750
    reminders = Reminder.objects.filter(user=request.user, scheduled_for__date__range=(start, end)).order_by('scheduled_for')
    for reminder in reminders[:50]:
        pdf.drawString(72, y, f"{reminder.medicine.name} | {timezone.localtime(reminder.scheduled_for)} | {reminder.status}")
        y -= 18
        if y < 50:
            pdf.showPage()
            y = 800
    pdf.save()
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="medreminder-report.pdf"'
    return response

# Create your views here.
