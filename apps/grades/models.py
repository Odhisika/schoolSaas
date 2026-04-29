"""
Grades & Assessment Models
"""
from django.db import models
from apps.tenants.models import Tenant
from apps.students.models import Student
from apps.subjects.models import Subject
from apps.classes.models import Class


class Grade(models.Model):
    """Student Grades"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='grades')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='grades')
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='grades')
    
    academic_year = models.CharField(max_length=20)
    term = models.CharField(max_length=20, choices=[
        ('first_term', 'First Term'),
        ('second_term', 'Second Term'),
        ('third_term', 'Third Term'),
    ])
    
    # Grade components
    class_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable class score component")
    exam_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable exam component")
    assignment_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable assignment component")
    quiz_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable quiz component")
    project_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable project component")
    other_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Configurable other component")
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Out of 100")
    
    grade = models.CharField(max_length=5, blank=True, help_text="A1, B2, C6, etc.")
    position = models.IntegerField(null=True, blank=True, help_text="Position in class for this subject")
    
    remarks = models.TextField(blank=True)
    
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'grades'
        verbose_name = 'Grade'
        verbose_name_plural = 'Grades'
        ordering = ['-academic_year', '-term', 'student']
        unique_together = [['student', 'subject', 'academic_year', 'term']]
        indexes = [
            models.Index(fields=['school', 'academic_year', 'term']),
            models.Index(fields=['class_assigned', 'subject', 'academic_year', 'term']),
        ]
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.subject.name} - {self.term}"
    
    def save(self, *args, **kwargs):
        # Calculate total score using the school's enabled grading components.
        component_total = sum(
            getattr(self, component['field']) or 0
            for component in self.school.get_enabled_grading_components()
        )
        self.total_score = component_total

        # Calculate grade using the school's configured grading thresholds.
        self.grade = self.calculate_grade()

        if kwargs.get('update_fields') is not None:
            kwargs['update_fields'] = set(kwargs['update_fields']) | {'total_score', 'grade'}
        
        super().save(*args, **kwargs)
    
    def calculate_grade(self):
        """Calculate letter grade based on school-configured thresholds."""
        return self.school.get_grade_for_score(self.total_score)
    
    def get_grade_remark(self):
        """Get remark based on grade"""
        grade_remarks = {
            'A1': 'Excellent',
            'B2': 'Very Good',
            'B3': 'Good',
            'C4': 'Credit',
            'C5': 'Credit',
            'C6': 'Credit',
            'D7': 'Pass',
            'E8': 'Pass',
            'F9': 'Fail'
        }
        return grade_remarks.get(self.grade, '')


class TermResult(models.Model):
    """Overall term result for a student"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='term_results')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='term_results')
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='term_results')
    
    academic_year = models.CharField(max_length=20)
    term = models.CharField(max_length=20, choices=[
        ('first_term', 'First Term'),
        ('second_term', 'Second Term'),
        ('third_term', 'Third Term'),
    ])
    
    total_marks = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    average_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    position = models.IntegerField(null=True, blank=True, help_text="Overall position in class")
    
    class_teacher_remark = models.TextField(blank=True)
    headteacher_remark = models.TextField(blank=True)
    
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    conduct_grade = models.CharField(max_length=20, default='Good', choices=[
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('satisfactory', 'Satisfactory'),
        ('needs_improvement', 'Needs Improvement'),
    ])
    
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'term_results'
        verbose_name = 'Term Result'
        verbose_name_plural = 'Term Results'
        ordering = ['-academic_year', '-term', 'position']
        unique_together = [['student', 'academic_year', 'term']]
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.term} {self.academic_year}"
    
    def calculate_average(self):
        """Calculate average score from all subjects"""
        grades = Grade.objects.filter(
            student=self.student,
            academic_year=self.academic_year,
            term=self.term
        )
        
        if grades.exists():
            total = sum(g.total_score for g in grades)
            count = grades.count()
            self.total_marks = total
            self.average_score = total / count if count > 0 else 0
        
        return self.average_score
