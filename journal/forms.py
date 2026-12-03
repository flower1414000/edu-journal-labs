from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Attendance, Group, Period, Student, Subject

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)
    group = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=False,
        label='Группа',
        empty_label='— без группы —',
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ('student', 'date', 'present')
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        date = cleaned_data.get('date')

        if student and date:
            exists = Attendance.objects.filter(
                student=student,
                date=date,
                lesson__isnull=True,
            ).exists()
            if exists:
                raise ValidationError(
                    'Отметка для этого студента на эту дату уже существует.'
                )
        return cleaned_data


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
        queryset=Subject.objects.all(),
        required=False,
        label='Дисциплина',
        empty_label='Все дисциплины',
    )
    period = forms.ModelChoiceField(
        queryset=Period.objects.all(),
        required=False,
        label='Период',
        empty_label='Все периоды',
    )


class StatsFilterForm(forms.Form):
    date_start = forms.DateField(
        label='С даты', required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    date_end = forms.DateField(
        label='По дату', required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('date_start')
        end = cleaned_data.get('date_end')
        if start and end and start > end:
            raise forms.ValidationError('Дата начала не может быть позже даты окончания.')
        return cleaned_data