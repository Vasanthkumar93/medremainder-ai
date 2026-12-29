from django.urls import path
from . import views

app_name = 'caregivers'
urlpatterns = [
    path('', views.caregiver_list, name='list'),
    path('invite/', views.invite, name='invite'),
    path('<int:pk>/accept/', views.accept, name='accept'),
    path('<int:pk>/reject/', views.reject, name='reject'),
    path('<int:pk>/revoke/', views.revoke, name='revoke'),
]
