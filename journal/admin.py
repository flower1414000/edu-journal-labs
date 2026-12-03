from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from simple_history.admin import SimpleHistoryAdmin

from .models import (
    Attendance, AttendanceStatus, Group, Lesson, LessonType,
    Period, Student, Subject, Teacher, User,
)


class StudentInline(admin.TabularInline):
    model = Student
    extra = 1


@admin.action(
    description='Отметить выбранные как присутствовавшие',
    permissions=['change'],
)
def mark_as_present(modeladmin, request, queryset):
    count = queryset.update(present=True)
    modeladmin.message_user(request, f'Обновлено записей: {count}')


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'year_priem')
    list_display_links = ('id', 'name')
    list_filter = ('status', 'year_priem')
    search_fields = ('name', 'id_group')
    inlines = [StudentInline]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'group', 'starosta', 'expelled')
    list_display_links = ('id', 'name')
    list_filter = ('group', 'starosta', 'expelled')
    search_fields = ('name', 'last_name', 'first_name', 'group__name')
    autocomplete_fields = ('group', 'user_profile')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'date', 'lesson', 'present', 'status')
    list_display_links = ('id', 'student')
    list_filter = ('present', 'student__group', 'date', 'status')
    search_fields = ('student__name',)
    ordering = ('-date', '-id')
    autocomplete_fields = ('student', 'lesson', 'status')
    fields = ('student', 'date', 'present', 'lesson', 'status', 'changed_by')
    actions = (mark_as_present,)

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ('student', 'date')
        return ()


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user_profile', 'position', 'status')
    list_display_links = ('id', 'name')
    list_filter = ('status', 'position')
    search_fields = ('name', 'user_profile__username')
    autocomplete_fields = ('user_profile', 'subjects')


@admin.register(Period)
class PeriodAdmin(SimpleHistoryAdmin):
    list_display = ('name', 'date_start', 'date_end', 'term')
    search_fields = ('name',)


@admin.register(Subject)
class SubjectAdmin(SimpleHistoryAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(LessonType)
class LessonTypeAdmin(SimpleHistoryAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(AttendanceStatus)
class AttendanceStatusAdmin(SimpleHistoryAdmin):
    list_display = ('name', 'short_name')
    search_fields = ('name', 'short_name')


@admin.register(Lesson)
class LessonAdmin(SimpleHistoryAdmin):
    list_display = ('date', 'subject', 'group', 'teacher', 'lesson_type', 'status')
    list_filter = ('date', 'status', 'subject', 'group')
    search_fields = ('group__name', 'subject__name', 'teacher__name')
    list_select_related = ('group', 'subject', 'teacher', 'lesson_type', 'period')
    autocomplete_fields = ('group', 'subject', 'teacher', 'lesson_type', 'period', 'changed_by')

    def save_model(self, request, obj, form, change):
        obj.changed_by = request.user
        super().save_model(request, obj, form, change)


admin.site.register(User, UserAdmin)
admin.site.site_header = 'Электронный журнал — Администрирование'
admin.site.index_title = 'Административная панель'
admin.site.site_title = 'ЭЖ Админ'