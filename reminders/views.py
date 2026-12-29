from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import IntegrityError
from datetime import timedelta
from medicines.models import StockHistory
from .models import Reminder, ReminderHistory
from .forms import ReminderForm


@login_required
def reminder_list(request):
    reminders = Reminder.objects.filter(user=request.user)
    view = request.GET.get('view', 'today')
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    if view == 'upcoming':
        reminders = reminders.filter(scheduled_for__gte=now, status='Upcoming')
    elif view == 'history':
        reminders = reminders.exclude(status='Upcoming')
    else:
        reminders = reminders.filter(scheduled_for__gte=today_start, scheduled_for__lt=today_start + timedelta(days=1))
    return render(request, 'reminders/list.html', {'reminders': reminders, 'view': view})


@login_required
def reminder_create(request):
    if request.method == 'POST':
        form = ReminderForm(request.POST)
        form.fields['medicine'].queryset = form.fields['medicine'].queryset.filter(user=request.user)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            try:
                reminder.save()
            except IntegrityError:
                form.add_error(None, 'A reminder already exists for this medicine and time.')
            else:
                messages.success(request, 'Reminder created.')
                return redirect('reminders:list')
    else:
        form = ReminderForm()
        form.fields['medicine'].queryset = form.fields['medicine'].queryset.filter(user=request.user)
    return render(request, 'reminders/form.html', {'form': form, 'title': 'Add Reminder'})


@login_required
def reminder_edit(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ReminderForm(request.POST, instance=reminder)
        form.fields['medicine'].queryset = form.fields['medicine'].queryset.filter(user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Reminder updated.')
            return redirect('reminders:list')
    else:
        form = ReminderForm(instance=reminder)
        form.fields['medicine'].queryset = form.fields['medicine'].queryset.filter(user=request.user)
    return render(request, 'reminders/form.html', {'form': form, 'title': 'Edit Reminder'})


@login_required
def reminder_delete(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, user=request.user)
    if request.method == 'POST':
        reminder.delete()
        messages.success(request, 'Reminder deleted.')
        return redirect('reminders:list')
    return render(request, 'reminders/delete.html', {'reminder': reminder})


@login_required
def reminder_status(request, pk, status):
    reminder = get_object_or_404(Reminder, pk=pk, user=request.user)
    if request.method != 'POST':
        return redirect('reminders:list')
    if status not in ('Taken', 'Skipped', 'Missed', 'Snooze'):
        return redirect('reminders:list')
    if status == 'Snooze':
        reminder.scheduled_for = timezone.now() + timedelta(minutes=15)
        reminder.status = 'Upcoming'
        reminder.save(update_fields=['status', 'scheduled_for', 'updated_at'])
        ReminderHistory.objects.create(reminder=reminder, status='Snoozed', recorded_by=request.user)
        messages.success(request, 'Reminder snoozed for 15 minutes.')
        return redirect('reminders:list')
    reminder.status = status
    reminder.save(update_fields=['status', 'updated_at'])
    ReminderHistory.objects.create(reminder=reminder, status=status, recorded_by=request.user)
    if status == 'Taken' and request.POST.get('decrease_stock') == 'yes':
        medicine = reminder.medicine
        if medicine.stock_quantity > 0:
            previous = medicine.stock_quantity
            medicine.stock_quantity -= 1
            medicine.save(update_fields=['stock_quantity', 'updated_at'])
            StockHistory.objects.create(medicine=medicine, previous_quantity=previous, new_quantity=medicine.stock_quantity,
                                        change_reason='Taken via reminder confirmation', recorded_by=request.user)
            messages.success(request, 'Reminder marked taken and stock decreased by 1.')
        else:
            messages.warning(request, 'Reminder marked taken, but stock was already at zero.')
    elif status == 'Taken':
        messages.success(request, 'Reminder marked taken. Stock was not changed.')
    else:
        messages.success(request, f'Reminder marked {status.lower()}.')
    if status in ('Taken', 'Skipped') and request.POST.get('snooze') == '15':
        reminder.status = 'Upcoming'
        reminder.scheduled_for = timezone.now() + timedelta(minutes=15)
        reminder.save(update_fields=['status', 'scheduled_for', 'updated_at'])
    return redirect('reminders:list')

# Create your views here.
