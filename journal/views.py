from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from .decorators import teacher_required
from .forms import AttendanceForm, RegisterForm
from .models import Student


def index(request):
    return render(
        request,
        'journal/index.html',
        {'welcome': 'Добро пожаловать в систему!'},
    )


def about(request):
    return render(request, 'journal/about.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'journal/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'journal/login.html', {'form': form})


def user_logout(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


@login_required
def profile(request):
    if request.user.is_teacher():
        return redirect('home')

    student = (
        request.user.student_profile
        if request.user.is_student()
        else None
    )
    return render(
        request,
        'journal/profile.html',
        {'student': student},
    )


@teacher_required
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = AttendanceForm()
    return render(request, 'journal/add_attendance.html', {'form': form})


@teacher_required
def attendance_stats(request):
    stats = (
        Student.objects.select_related('group')
        .annotate(
            total=Count('attendance'),
            attended=Count('attendance', filter=Q(attendance__present=True)),
            absences=Count('attendance', filter=Q(attendance__present=False)),
        )
        .order_by('-absences', 'name', 'pk')
    )

    for student in stats:
        student.attendance_percent = (
            student.attended * 100 / student.total
            if student.total
            else None
        )

    return render(request, 'journal/stats.html', {'stats': stats})