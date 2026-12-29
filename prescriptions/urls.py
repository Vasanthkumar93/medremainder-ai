from django.urls import path
from . import views

app_name = 'prescriptions'
urlpatterns = [
    path('', views.prescription_list, name='list'),
    path('upload/', views.prescription_upload, name='upload'),
    path('<int:pk>/', views.prescription_detail, name='detail'),
]
