from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from medicines.models import Medicine
from .models import Notification


@login_required
def notification_list(request):
    for medicine in Medicine.objects.filter(user=request.user):
        if medicine.stock_quantity <= medicine.low_stock_threshold:
            Notification.objects.get_or_create(
                user=request.user,
                dedupe_key=f'low-stock-{medicine.pk}',
                defaults={
                    'title': 'Low stock alert',
                    'message': f'{medicine.name} is at or below your low-stock threshold.',
                    'notification_type': 'Stock',
                },
            )
        if medicine.expiry_date and medicine.expiry_date <= timezone.localdate() + timedelta(days=30):
            Notification.objects.get_or_create(
                user=request.user,
                dedupe_key=f'expiry-{medicine.pk}-{medicine.expiry_date}',
                defaults={
                    'title': 'Medicine expiry warning',
                    'message': f'{medicine.name} expires on {medicine.expiry_date}.',
                    'notification_type': 'Expiry',
                },
            )
    return render(
        request,
        'notifications/list.html',
        {'notifications': Notification.objects.filter(user=request.user)},
    )


@login_required
def mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save(update_fields=['is_read'])
    return redirect('notifications:list')
