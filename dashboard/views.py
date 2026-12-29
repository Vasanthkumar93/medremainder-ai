from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import models
from django.utils import timezone
from datetime import timedelta
from medicines.models import Medicine
from reminders.models import Reminder


@login_required
def index(request):
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    medicines = Medicine.objects.filter(user=request.user)
    reminders = Reminder.objects.filter(user=request.user)
    today_reminders = reminders.filter(scheduled_for__gte=today_start, scheduled_for__lt=today_end)
    upcoming = reminders.filter(scheduled_for__gte=now, status='Upcoming')[:5]
    week_start = today_start - timedelta(days=6)
    weekly = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_end = day + timedelta(days=1)
        qs = reminders.filter(scheduled_for__gte=day, scheduled_for__lt=day_end)
        total = qs.count()
        taken = qs.filter(status='Taken').count()
        weekly.append(round(taken * 100 / total, 1) if total else 0)
    context = {
        'total_medicines': medicines.count(),
        'today_reminders': today_reminders.count(),
        'completed_reminders': reminders.filter(status='Taken').count(),
        'pending_reminders': reminders.filter(status='Upcoming').count(),
        'missed_reminders': reminders.filter(status='Missed').count(),
        'low_stock_medicines': medicines.filter(stock_quantity__lte=models.F('low_stock_threshold')),
        'expiring_medicines': medicines.filter(expiry_date__lte=timezone.localdate() + timedelta(days=30), expiry_date__gte=timezone.localdate()),
        'today_schedule': today_reminders.order_by('scheduled_for'),
        'upcoming': upcoming,
        'weekly_adherence': weekly,
        'demo_mode': request.session.get('demo_mode', False),
    }
    return render(request, 'dashboard/index.html', context)

# Create your views here.
