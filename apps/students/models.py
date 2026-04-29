"""
Student Models - Complete student management
"""
from django.db import models
from django.db.utils import OperationalError, ProgrammingError
from django.utils import timezone
from apps.tenants.models import Tenant
from apps.accounts.models import User
import random


class Student(models.Model):
    """Student Model"""
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('graduated', 'Graduated'),
        ('withdrawn', 'Withdrawn'),
        ('suspended', 'Suspended'),
        ('transferred', 'Transferred'),
    ]
    
    # Basic Information
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='students')
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='student_profile')
    
    student_id = models.CharField(max_length=50, unique=True, db_index=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    
    # Contact Information
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField()
    region = models.CharField(max_length=50, blank=True)
    
    # Ghana-specific
    ghana_card_number = models.CharField(max_length=20, blank=True, help_text="Ghana Card Number")
    
    # Academic Information
    current_class = models.ForeignKey('classes.Class', on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    admission_date = models.DateField(default=timezone.now)
    admission_number = models.CharField(max_length=50, blank=True)
    previous_school = models.CharField(max_length=200, blank=True)
    
    # Parent/Guardian Information
    parent_name = models.CharField(max_length=200)
    parent_phone = models.CharField(max_length=20)
    parent_email = models.EmailField(blank=True)
    parent_address = models.TextField(blank=True)
    parent_occupation = models.CharField(max_length=100, blank=True)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=200)
    emergency_contact_phone = models.CharField(max_length=20)
    emergency_contact_relationship = models.CharField(max_length=50)
    
    # Medical Information
    blood_group = models.CharField(max_length=5, blank=True)
    allergies = models.TextField(blank=True)
    medical_conditions = models.TextField(blank=True)
    
    # Profile
    photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'students'
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        ordering = ['first_name', 'last_name']
        indexes = [
            models.Index(fields=['school', 'status']),
            models.Index(fields=['school', 'current_class']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.student_id})"
    
    def save(self, *args, **kwargs):
        # Auto-generate student ID if not provided
        if not self.student_id:
            self.student_id = self.generate_student_id()
        
        # Auto-generate admission number if not provided
        if not self.admission_number:
            self.admission_number = self.student_id
        
        super().save(*args, **kwargs)
        self.sync_current_enrollment()
    
    def generate_student_id(self):
        """Generate unique student ID"""
        # Format: SCHOOLCODE/YEAR/NUMBER
        year = timezone.now().year
        
        # Count existing students for this school in this year
        count = Student.objects.filter(
            school=self.school,
            admission_date__year=year
        ).count() + 1
        
        student_id = f"{self.school.code}/{year}/{count:04d}"
        
        # Ensure uniqueness
        while Student.objects.filter(student_id=student_id).exists():
            count += 1
            student_id = f"{self.school.code}/{year}/{count:04d}"
        
        return student_id
    
    def get_full_name(self):
        """Get student's full name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    def get_age(self):
        """Calculate student's age"""
        today = timezone.now().date()
        age = today.year - self.date_of_birth.year
        
        if today.month < self.date_of_birth.month or \
           (today.month == self.date_of_birth.month and today.day < self.date_of_birth.day):
            age -= 1
        
        return age
    
    def get_class_name(self):
        """Get current class name"""
        if self.current_class:
            return self.current_class.name
        return "Not Assigned"
    
    def get_photo_url(self):
        """Get photo URL"""
        if self.photo:
            return self.photo.url
        return ''

    def sync_current_enrollment(self):
        """Keep a lightweight enrollment record in sync with the student's current class."""
        if not self.school_id or not self.current_class_id:
            return

        academic_year = self.school.academic_year or Tenant.get_current_academic_year()
        try:
            StudentEnrollment.objects.update_or_create(
                student=self,
                academic_year=academic_year,
                defaults={
                    'school': self.school,
                    'division': self.current_class.division,
                    'grade_level': self.current_class.grade_level,
                    'class_stream': self.current_class,
                    'status': self.status,
                    'start_date': self.admission_date,
                },
            )
        except (OperationalError, ProgrammingError):
            # Enrollment table may not exist yet during migration rollout.
            pass
    
    def create_user_account(self, password=None):
        """Create a user account for this student"""
        if self.user:
            return self.user
        
        # Generate email if not provided
        if not self.email:
            self.email = f"{self.student_id.replace('/', '_').lower()}@{self.school.code.lower()}.edu.gh"
            self.save()
        
        # Generate password if not provided
        if not password:
            password = f"Student{random.randint(1000, 9999)}"
        
        # Create user
        user = User.objects.create_user(
            email=self.email,
            password=password,
            first_name=self.first_name,
            last_name=self.last_name,
            role=User.STUDENT,
            school=self.school,
            phone=self.phone
        )
        
        self.user = user
        self.save()
        
        return user


class StudentEnrollment(models.Model):
    """Academic year enrollment snapshot for a student."""

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='student_enrollments')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    division = models.ForeignKey(
        'classes.SchoolDivision',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='student_enrollments',
    )
    grade_level = models.ForeignKey(
        'classes.GradeLevel',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='student_enrollments',
    )
    class_stream = models.ForeignKey(
        'classes.Class',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enrollment_records',
    )
    academic_year = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=Student.STATUS_CHOICES, default='active')
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    promoted_from_enrollment = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='promoted_to_enrollments',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'student_enrollments'
        ordering = ['-academic_year', 'student']
        unique_together = [['student', 'academic_year']]
        indexes = [
            models.Index(fields=['school', 'academic_year']),
            models.Index(fields=['division', 'grade_level']),
            models.Index(fields=['class_stream', 'status']),
        ]

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.academic_year}"
