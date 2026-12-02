from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render

from .forms import AttendanceForm, RegisterForm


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


def is_teacher(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(is_teacher)
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = AttendanceForm()
    return render(request, 'journal/add_attendance.html', {'form': form})