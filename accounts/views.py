from django.shortcuts import render, redirect
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.conf import settings
from .forms import RegistrationForm, ProfileForm, NotificationSettingsForm


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to MedReminder AI.')
            return redirect('dashboard:index')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/password.html', {'form': form})


def demo(request):
    if not request.user.is_authenticated:
        from django.contrib.auth.models import User
        demo_user, _ = User.objects.get_or_create(username='__medreminder_demo__')
        demo_user.is_active = True
        demo_user.save()
        login(request, demo_user)
        request.session['demo_mode'] = True
        from medicines.models import Medicine
        if not Medicine.objects.filter(user=demo_user).exists():
            Medicine.objects.create(user=demo_user, name='Vitamin Tablet', category='Tablet',
                                    stock_quantity=20, low_stock_threshold=5)
            Medicine.objects.create(user=demo_user, name='Cough Syrup', category='Syrup',
                                    stock_quantity=2, low_stock_threshold=5)
    return redirect('dashboard:index')


@login_required
def notification_settings(request):
    if request.method == 'POST':
        form = NotificationSettingsForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification preferences updated.')
            return redirect('accounts:notification_settings')
    else:
        form = NotificationSettingsForm(instance=request.user.profile)
    return render(request, 'accounts/notification_settings.html', {
        'form': form,
        'email': request.user.email,
        'sms_provider_configured': bool(settings.SMS_API_KEY and settings.SMS_API_SECRET),
    })

# Create your views here.
