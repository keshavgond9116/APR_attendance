from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('scanner/', views.scanner, name='scanner'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('api/mark_attendance/', views.mark_attendance, name='mark_attendance'),
]
