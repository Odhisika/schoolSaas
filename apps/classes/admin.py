from django.contrib import admin

from .models import Class, GradeLevel, SchoolDivision


@admin.register(SchoolDivision)
class SchoolDivisionAdmin(admin.ModelAdmin):
    list_display = ('name', 'school', 'division_type', 'sort_order', 'is_active')
    list_filter = ('division_type', 'is_active', 'school')
    search_fields = ('name', 'code', 'school__name', 'school__code')


@admin.register(GradeLevel)
class GradeLevelAdmin(admin.ModelAdmin):
    list_display = ('name', 'division', 'school', 'level_code', 'official_basic_code', 'numeric_order', 'is_active')
    list_filter = ('division', 'key_phase', 'is_active', 'school')
    search_fields = ('name', 'short_name', 'level_code', 'school__name')


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'division', 'grade_level', 'stream_code', 'class_teacher', 'capacity', 'is_active')
    list_filter = ('school', 'division', 'grade_level', 'is_active')
    search_fields = ('name', 'level', 'stream_code', 'room_number')
