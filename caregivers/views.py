from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import CaregiverInvitation, CaregiverPermission
from .forms import CaregiverInviteForm
from notifications.models import Notification


@login_required
def caregiver_list(request):
    sent = CaregiverInvitation.objects.filter(owner=request.user)
    received = CaregiverInvitation.objects.filter(email__iexact=request.user.email, status='Pending')
    return render(request, 'caregivers/list.html', {'sent': sent, 'received': received})


@login_required
def invite(request):
    if request.method == 'POST':
        form = CaregiverInviteForm(request.POST)
        if form.is_valid():
            invitation = form.save(commit=False)
            invitation.owner = request.user
            invitation.save()
            CaregiverPermission.objects.create(invitation=invitation)
            caregiver = User.objects.filter(email__iexact=invitation.email).first()
            if caregiver:
                Notification.objects.create(user=caregiver, title='Caregiver invitation',
                                            message=f'{request.user.username} invited you to share medication information.',
                                            notification_type='Caregiver')
            messages.success(request, 'Caregiver invitation created.')
            return redirect('caregivers:list')
    else:
        form = CaregiverInviteForm()
    return render(request, 'caregivers/invite.html', {'form': form})


@login_required
def accept(request, pk):
    invitation = get_object_or_404(CaregiverInvitation, pk=pk, email__iexact=request.user.email)
    if request.method == 'POST':
        invitation.caregiver = request.user
        invitation.status = 'Accepted'
        invitation.save(update_fields=['caregiver', 'status', 'updated_at'])
        Notification.objects.create(user=invitation.owner, title='Caregiver accepted',
                                    message=f'{request.user.username} accepted your caregiver invitation.',
                                    notification_type='Caregiver')
        messages.success(request, 'Invitation accepted.')
    return redirect('caregivers:list')


@login_required
def reject(request, pk):
    invitation = get_object_or_404(CaregiverInvitation, pk=pk, email__iexact=request.user.email)
    if request.method == 'POST':
        invitation.status = 'Rejected'
        invitation.save(update_fields=['status', 'updated_at'])
        messages.info(request, 'Invitation rejected.')
    return redirect('caregivers:list')


@login_required
def revoke(request, pk):
    invitation = get_object_or_404(CaregiverInvitation, pk=pk, owner=request.user)
    if request.method == 'POST':
        invitation.status = 'Revoked'
        invitation.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Caregiver access revoked.')
    return redirect('caregivers:list')

# Create your views here.
