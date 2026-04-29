"""
Timetable Models for Ghana School System
"""
from django.db import models
from django.utils import timezone
from apps.tenants.models import Tenant
from apps.classes.models import Class, GradeLevel, SchoolDivision
from apps.subjects.models import Subject


class TimeSlot(models.Model):
    """Time slots for the school day"""
    
    DAY_CHOICES = [
        (1, 'Monday'),
        (2, 'Tuesday'),
        (3, 'Wednesday'),
        (4, 'Thursday'),
        (5, 'Friday'),
    ]
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='time_slots')
    day = models.IntegerField(choices=DAY_CHOICES)
    period_number = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_break = models.BooleanField(default=False, help_text="Is this a break/lunch period?")
    break_name = models.CharField(max_length=50, blank=True, help_text="e.g., Morning Break, Lunch")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetable_time_slots'
        ordering = ['day', 'period_number', 'start_time']
        unique_together = [['school', 'day', 'period_number']]
    
    def __str__(self):
        return f"{self.get_day_display()} P{self.period_number}: {self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"


class TimetableEntry(models.Model):
    """A single entry in a class timetable"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='timetable_entries')
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='timetable_entries')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='timetable_entries')
    teacher = models.ForeignKey(
        'teachers.Teacher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='timetable_entries'
    )
    
    day = models.IntegerField(choices=TimeSlot.DAY_CHOICES)
    period_number = models.IntegerField()
    time_slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.CASCADE,
        related_name='timetable_entries',
        null=True,
        blank=True
    )
    
    academic_year = models.CharField(max_length=20, default='2025/2026')
    term = models.CharField(max_length=20, choices=[
        ('first_term', 'First Term'),
        ('second_term', 'Second Term'),
        ('third_term', 'Third Term'),
    ], default='first_term')
    
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetable_entries'
        ordering = ['day', 'period_number']
        unique_together = [
            ['school', 'class_assigned', 'day', 'period_number', 'academic_year', 'term'],
            ['school', 'teacher', 'day', 'period_number', 'academic_year', 'term'],
        ]
    
    def __str__(self):
        return f"{self.class_assigned.name} - {self.get_day_display()} P{self.period_number}: {self.subject.name}"
    
    @property
    def day_name(self):
        return dict(TimeSlot.DAY_CHOICES).get(self.day, '')
    
    @property
    def time_range(self):
        if self.time_slot:
            return f"{self.time_slot.start_time.strftime('%H:%M')} - {self.time_slot.end_time.strftime('%H:%M')}"
        return ""


class TimetableTemplate(models.Model):
    """Template for auto-generating timetables by division/grade"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='timetable_templates')
    name = models.CharField(max_length=100, help_text="e.g., Primary 1-3 Template")
    
    division = models.ForeignKey(
        SchoolDivision,
        on_delete=models.CASCADE,
        related_name='timetable_templates',
        null=True,
        blank=True
    )
    grade_level = models.ForeignKey(
        GradeLevel,
        on_delete=models.CASCADE,
        related_name='timetable_templates',
        null=True,
        blank=True,
        help_text="Leave blank to apply to all grades in division"
    )
    
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False, help_text="Use this as the default template for the division")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetable_templates'
        ordering = ['division__sort_order', 'grade_level__numeric_order']
    
    def __str__(self):
        if self.grade_level:
            return f"{self.name} ({self.grade_level.name})"
        return f"{self.name} ({self.division.name if self.division else 'All'})"


class TimetableTemplateEntry(models.Model):
    """A template entry for auto-generating timetables"""
    
    template = models.ForeignKey(
        TimetableTemplate,
        on_delete=models.CASCADE,
        related_name='entries'
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='template_entries')
    
    day = models.IntegerField(choices=TimeSlot.DAY_CHOICES)
    period_number = models.IntegerField()
    weekly_count = models.IntegerField(default=1, help_text="How many times per week for this subject")
    
    class Meta:
        db_table = 'timetable_template_entries'
        ordering = ['day', 'period_number']
        unique_together = [['template', 'day', 'period_number']]
    
    def __str__(self):
        return f"{self.template.name} - {self.get_day_display()} P{self.period_number}: {self.subject.name}"
