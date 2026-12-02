from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', views.user_login, name='login'),
    path('accounts/logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('attendance/add/', views.add_attendance, name='attendance_add'),
    path('attendance/stats/', views.attendance_stats, name='attendance_stats'),
]