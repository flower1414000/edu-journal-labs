from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', views.user_login, name='login'),
    path('accounts/logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('attendance/add/', views.add_attendance, name='attendance_add'),
    path('attendance/list/', views.attendance_list, name='attendance_list'),
    path('attendance/stats/', views.attendance_stats, name='attendance_stats'),
    path('teacher/group-stats/', views.group_stats, name='group_stats'),
    path('teacher/students-absences/', views.students_absences, name='students_absences'),
    path('teacher/groups/', views.teacher_groups, name='teacher_groups'),
    path('teacher/groups/<int:group_id>/students/', views.teacher_group_students, name='teacher_group_students'),
    path('teacher/lessons/', views.teacher_lessons, name='teacher_lessons'),
    path('teacher/lessons/<int:lesson_id>/attendance/', views.teacher_lesson_attendance, name='teacher_lesson_attendance'),
    path('teacher/lessons/<int:lesson_id>/mark/', views.lesson_mark_attendance, name='lesson_mark_attendance'),
    path('teacher/lessons/<int:lesson_id>/export/', views.lesson_export_csv, name='lesson_export_csv'),
    path('teacher/report/', views.absence_report, name='absence_report'),
    path('student/attendance/', views.student_attendance, name='student_attendance'),
    path('api/women/', views.api_women, name='api_women'),
]