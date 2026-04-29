"""
Attendance Models
"""
from django.db import models
from django.utils import timezone
from apps.tenants.models import Tenant
from apps.students.models import Student
from apps.classes.models import Class
from apps.teachers.models import Teacher


class Attendance(models.Model):
    """Daily Attendance Record"""
    
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='attendance_records')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    class_attended = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='attendance_records')
    
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    
    marked_by = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, related_name='attendance_marked')
    remarks = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'attendance'
        verbose_name = 'Attendance'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-date']
        unique_together = [['student', 'date']]
        indexes = [
            models.Index(fields=['school', 'date']),
            models.Index(fields=['class_attended', 'date']),
        ]
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.date} - {self.status}"


class AttendanceSummary(models.Model):
    """Monthly attendance summary for reporting"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='attendance_summaries')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_summaries')
    
    month = models.IntegerField()
    year = models.IntegerField()
    
    total_days = models.IntegerField(default=0)
    present_days = models.IntegerField(default=0)
    absent_days = models.IntegerField(default=0)
    late_days = models.IntegerField(default=0)
    excused_days = models.IntegerField(default=0)
    
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'attendance_summary'
        verbose_name = 'Attendance Summary'
        verbose_name_plural = 'Attendance Summaries'
        unique_together = [['student', 'month', 'year']]
    
    def calculate_percentage(self):
        """Calculate attendance percentage"""
        if self.total_days > 0:
            self.attendance_percentage = (self.present_days / self.total_days) * 100
        else:
            self.attendance_percentage = 0
        return self.attendance_percentage
