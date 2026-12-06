import csv

import requests
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import student_required, teacher_required
from .forms import (
    AttendanceForm,
    LessonAttendanceForm,
    LessonFilterForm,
    RegisterForm,
    StatsFilterForm,
)
from .models import Attendance, Group, Lesson, Student, Subject



def index(request):
    return render(
        request,
        'journal/index.html',
        {'welcome': 'Добро пожаловать в систему!'},
    )


def about(request):
    return render(request, 'journal/about.html')


def contacts(request):
    return render(request, 'journal/contacts.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            group = form.cleaned_data.get('group')
            if group:
                Student.objects.create(
                    name=user.get_full_name() or user.username,
                    group=group,
                    user_profile=user,
                )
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
            login(request, form.get_user())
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

    student = request.user.student_profile if request.user.is_student() else None
    return render(request, 'journal/profile.html', {'student': student})


@teacher_required
def add_attendance(request):
    teacher = request.user.teacher_profile
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
    else:
        form = AttendanceForm()
    form.fields['student'].queryset = Student.objects.filter(
        group__lessons__teacher=teacher
    ).distinct().order_by('name')

    if request.method == 'POST' and form.is_valid():
        attendance = form.save(commit=False)
        attendance.changed_by = request.user
        attendance.save()
        return redirect('attendance_list')

    return render(request, 'journal/add_attendance.html', {'form': form})


@teacher_required
def attendance_list(request):
    teacher = request.user.teacher_profile
    records = (
        Attendance.objects
        .filter(
            Q(lesson__teacher=teacher) |
            Q(lesson__isnull=True, changed_by=request.user)
        )
        .select_related('student', 'student__group')
        .order_by('-date', '-pk')
    )
    page_obj = Paginator(records, 20).get_page(request.GET.get('page'))
    return render(request, 'journal/attendance_list.html', {'page_obj': page_obj})



@teacher_required
def attendance_stats(request):
    filter_form = StatsFilterForm(request.GET)
    att_filter = Q()

    if filter_form.is_valid():
        start = filter_form.cleaned_data.get('date_start')
        end = filter_form.cleaned_data.get('date_end')
        if start:
            att_filter &= Q(attendance__date__gte=start)
        if end:
            att_filter &= Q(attendance__date__lte=end)

    stats = (
        Student.objects
        .select_related('group')
        .annotate(
            total=Count('attendance', filter=att_filter, distinct=True),
            attended=Count('attendance', filter=att_filter & Q(attendance__present=True), distinct=True),
            absences=Count('attendance', filter=att_filter & Q(attendance__present=False), distinct=True),
        )
        .order_by('-absences', 'name', 'pk')
    )

    for student in stats:
        student.attendance_percent = (
            (student.attended * 100 / student.total) if student.total else None
        )

    return render(
        request,
        'journal/stats.html',
        {'stats': stats, 'filter_form': filter_form},
    )



@teacher_required
def group_stats(request):
    groups = (
        Group.objects
        .annotate(
            student_count=Count('student', distinct=True),
            present_count=Count(
                'student__attendance',
                filter=Q(student__attendance__present=True),
            ),
        )
        .order_by('name', 'pk')
    )
    return render(request, 'journal/group_stats.html', {'groups': groups})


@teacher_required
def students_absences(request):
    students = (
        Student.objects
        .select_related('group')
        .annotate(
            absences=Count('attendance', filter=Q(attendance__present=False))
        )
        .filter(absences__gt=5)
        .order_by('-absences', 'name')
    )
    return render(request, 'journal/students_absences.html', {'students': students})


@teacher_required
def teacher_groups(request):
    teacher = request.user.teacher_profile
    groups = (
        Group.objects
        .filter(lessons__teacher=teacher)
        .distinct()
        .order_by('name', 'pk')
    )
    page_obj = Paginator(groups, 10).get_page(request.GET.get('page'))
    return render(request, 'journal/teacher_groups.html', {'page_obj': page_obj})


@teacher_required
def teacher_group_students(request, group_id):
    teacher = request.user.teacher_profile
    allowed = Group.objects.filter(lessons__teacher=teacher).distinct()
    group = get_object_or_404(allowed, pk=group_id)
    students = (
        Student.objects
        .filter(group=group)
        .select_related('user_profile')
        .order_by('name', 'pk')
    )
    page_obj = Paginator(students, 20).get_page(request.GET.get('page'))
    return render(request, 'journal/teacher_group_students.html', {
        'group': group,
        'page_obj': page_obj,
    })


@teacher_required
def teacher_lessons(request):
    teacher = request.user.teacher_profile
    lessons = (
        Lesson.objects
        .filter(teacher=teacher)
        .select_related('group', 'subject', 'lesson_type', 'period')
    )

    filter_form = LessonFilterForm(request.GET)
    filter_form.fields['subject'].queryset = Subject.objects.filter(lessons__teacher=teacher).distinct()

    
    if filter_form.is_valid():
        subject = filter_form.cleaned_data.get('subject')
        period = filter_form.cleaned_data.get('period')
        if subject:
            lessons = lessons.filter(subject=subject)
        if period:
            lessons = lessons.filter(period=period)

    lessons = lessons.order_by('-date', 'pk')
    page_obj = Paginator(lessons, 15).get_page(request.GET.get('page'))

    return render(request, 'journal/teacher_lessons.html', {
        'page_obj': page_obj,
        'filter_form': filter_form,
    })


@teacher_required
def teacher_lesson_attendance(request, lesson_id):
    teacher = request.user.teacher_profile
    lesson = get_object_or_404(
        Lesson.objects.select_related('group', 'subject'),
        pk=lesson_id,
        teacher=teacher,
    )
    records = (
        Attendance.objects
        .filter(lesson=lesson)
        .select_related('student', 'status')
        .order_by('student__name', 'pk')
    )
    page_obj = Paginator(records, 30).get_page(request.GET.get('page'))
    return render(request, 'journal/teacher_lesson_attendance.html', {
        'lesson': lesson,
        'page_obj': page_obj,
    })


@teacher_required
def lesson_mark_attendance(request, lesson_id):
    teacher = request.user.teacher_profile
    lesson = get_object_or_404(
        Lesson.objects.select_related('group', 'subject'),
        pk=lesson_id,
        teacher=teacher,
    )

    if request.method == 'POST':
        form = LessonAttendanceForm(lesson, request.POST)
        if form.is_valid():
            for student in Student.objects.filter(group=lesson.group):
                field_name = f'student_{student.pk}'
                present = form.cleaned_data.get(field_name, False)
                Attendance.objects.update_or_create(
                    student=student,
                    lesson=lesson,
                    defaults={
                        'date': lesson.date,
                        'present': present,
                        'changed_by': request.user,
                    },
                )
            return redirect('teacher_lesson_attendance', lesson_id=lesson.pk)
    else:
        form = LessonAttendanceForm(lesson)

    return render(request, 'journal/lesson_mark_attendance.html', {
        'lesson': lesson,
        'form': form,
    })


@teacher_required
def absence_report(request):
    teacher = request.user.teacher_profile
    report = (
        Lesson.objects
        .filter(teacher=teacher)
        .values('subject__name', 'group__name')
        .annotate(
            total_lessons=Count('id', distinct=True),
            total_absences=Count(
                'attendance_records',
                filter=Q(attendance_records__present=False),
                distinct=True,
            ),
        )
        .order_by('-total_absences', 'subject__name', 'group__name')
    )
    return render(request, 'journal/absence_report.html', {'report': report})


@teacher_required
def lesson_export_csv(request, lesson_id):
    teacher = request.user.teacher_profile
    lesson = get_object_or_404(
        Lesson.objects.select_related('group', 'subject'),
        pk=lesson_id,
        teacher=teacher,
    )

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = (
        f'attachment; filename="attendance_{lesson.pk}.csv"'
    )
    response.write('\ufeff')

    writer = csv.writer(response)
    writer.writerow([
        'Студент', 'Группа', 'Дата', 'Дисциплина', 'Присутствовал', 'Статус',
    ])

    records = (
        Attendance.objects
        .filter(lesson=lesson)
        .select_related('student', 'student__group', 'status')
        .order_by('student__name')
    )

    for record in records:
        writer.writerow([
            record.student.name,
            record.student.group.name,
            record.date.strftime('%d.%m.%Y'),
            lesson.subject.name,
            'Да' if record.present else 'Нет',
            record.status.name if record.status else '',
        ])

    return response


@student_required
def student_attendance(request):
    records = (
        Attendance.objects
        .filter(student__user_profile=request.user)
        .select_related('lesson__subject', 'status')
        .order_by('-date', '-pk')
    )
    page_obj = Paginator(records, 15).get_page(request.GET.get('page'))
    return render(request, 'journal/student_attendance.html', {'page_obj': page_obj})


def api_women(request):
    women_list = []
    api_error = ''
    try:
        response = requests.get(
            'http://127.0.0.1:8001/api/v1/womenlist/', timeout=5
        )
        response.raise_for_status()
        women_list = response.json()
    except (requests.ConnectionError, requests.Timeout):
        api_error = (
            'API-сервер недоступен. Запустите проект drfsite командой '
            'python manage.py runserver 8001'
        )
    except requests.HTTPError as exc:
        api_error = f'Ошибка ответа API: {exc}'
    return render(request, 'journal/api_women.html', {
        'women_list': women_list,
        'api_error': api_error,
    })