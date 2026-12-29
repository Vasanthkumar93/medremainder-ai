from django.urls import path
from . import views

app_name = 'medicines'
urlpatterns = [
    path('', views.medicine_list, name='list'),
    path('add/', views.medicine_create, name='create'),
    path('<int:pk>/', views.medicine_detail, name='detail'),
    path('<int:pk>/edit/', views.medicine_edit, name='edit'),
    path('<int:pk>/delete/', views.medicine_delete, name='delete'),
]
