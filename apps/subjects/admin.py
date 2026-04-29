from django.contrib import admin

from .models import CurriculumSubjectOffering, Subject, SubjectAssignment


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'school', 'is_core', 'is_custom', 'is_active')
    list_filter = ('school', 'is_core', 'is_custom', 'is_active')
    search_fields = ('name', 'code', 'school__name')


@admin.register(CurriculumSubjectOffering)
class CurriculumSubjectOfferingAdmin(admin.ModelAdmin):
    list_display = ('subject', 'school', 'division', 'grade_level', 'academic_year', 'is_core', 'is_optional', 'is_active')
    list_filter = ('school', 'division', 'grade_level', 'academic_year', 'is_core', 'is_optional', 'is_active')
    search_fields = ('subject__name', 'subject__code', 'grade_level__name', 'school__name')


@admin.register(SubjectAssignment)
class SubjectAssignmentAdmin(admin.ModelAdmin):
    list_display = ('offering', 'teacher', 'class_assigned', 'academic_year', 'term', 'is_active')
    list_filter = ('academic_year', 'term', 'is_active', 'class_assigned__school', 'offering__grade_level')
    search_fields = ('offering__subject__name', 'teacher__first_name', 'teacher__last_name', 'class_assigned__name')
