from django.urls import path
from . import views

app_name = 'reminders'
urlpatterns = [
    path('', views.reminder_list, name='list'),
    path('add/', views.reminder_create, name='create'),
    path('<int:pk>/edit/', views.reminder_edit, name='edit'),
    path('<int:pk>/delete/', views.reminder_delete, name='delete'),
    path('<int:pk>/status/<str:status>/', views.reminder_status, name='status'),
]
