from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Attendance, Lesson, Period, Student, Subject

User = get_user_model()

class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ('student', 'date', 'present')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

class LessonAttendanceForm(forms.Form):
    def __init__(self, lesson, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lesson = lesson
        students = Student.objects.filter(group=lesson.group).order_by('name')
        for student in students:
            self.fields[f'student_{student.pk}'] = forms.BooleanField(
                label=student.name, required=False, initial=True
            )

class LessonFilterForm(forms.Form):
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(), required=False,
        label='Дисциплина', empty_label='Все дисциплины'
    )
    period = forms.ModelChoiceField(
        queryset=Period.objects.all(), required=False,
        label='Период', empty_label='Все периоды'
    )