"""
Teacher and Staff Models
"""
from django.db import models
from django.utils import timezone
from apps.tenants.models import Tenant
from apps.accounts.models import User


class Teacher(models.Model):
    """Teacher Model"""
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='teachers')
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='teacher_profile')
    
    staff_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female')])
    
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    
    # Ghana-specific
    ghana_card_number = models.CharField(max_length=20, blank=True)
    ges_number = models.CharField(max_length=50, blank=True, help_text="Ghana Education Service Number")
    
    # Professional Information
    qualifications = models.TextField(help_text="e.g., BSc Education, Diploma in Teaching")
    specialization = models.CharField(max_length=200, help_text="e.g., Mathematics, Science")
    date_joined = models.DateField(default=timezone.now)
    
    # Division assignment
    division = models.ForeignKey(
        'classes.SchoolDivision',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teachers',
        help_text="The division this teacher belongs to (KG, Primary, JHS, SHS)",
    )
    
    # Banking (for payroll)
    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=50, blank=True)
    
    photo = models.ImageField(upload_to='teacher_photos/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'teachers'
        verbose_name = 'Teacher'
        verbose_name_plural = 'Teachers'
        ordering = ['first_name', 'last_name']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.staff_id})"
    
    def save(self, *args, **kwargs):
        if not self.staff_id:
            self.staff_id = self.generate_staff_id()
        super().save(*args, **kwargs)
    
    def generate_staff_id(self):
        """Generate unique staff ID"""
        year = timezone.now().year
        count = Teacher.objects.filter(school=self.school).count() + 1
        staff_id = f"{self.school.code}/TCH/{year}/{count:03d}"
        
        while Teacher.objects.filter(staff_id=staff_id).exists():
            count += 1
            staff_id = f"{self.school.code}/TCH/{year}/{count:03d}"
        
        return staff_id
    
    def get_full_name(self):
        """Get teacher's full name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    def get_classes(self):
        """Get classes this teacher is assigned to"""
        return self.class_teacher_of.filter(is_active=True)
    
    @classmethod
    def get_classes_for_user(cls, user, school):
        """Get classes filtered by teacher's division if user is a teacher"""
        from apps.classes.models import Class
        
        classes = Class.objects.filter(school=school, is_active=True).select_related('division', 'grade_level')
        
        if hasattr(user, 'is_teacher_role') and user.is_teacher_role():
            try:
                teacher = cls.objects.get(user=user, school=school)
                if teacher.division:
                    classes = classes.filter(division=teacher.division)
            except cls.DoesNotExist:
                classes = Class.objects.none()
        
        return classes
    
    def get_photo_url(self):
        """Get photo URL"""
        if self.photo:
            return self.photo.url
        return ''


class Staff(models.Model):
    """Non-Teaching Staff Model (Accountants, Admin Staff, etc.)"""
    
    STAFF_TYPES = [
        ('account', 'Account Staff'),
        ('admin', 'Admin Staff'),
        ('librarian', 'Librarian'),
        ('counselor', 'Counselor'),
        ('nurse', 'School Nurse'),
        ('security', 'Security'),
        ('maintenance', 'Maintenance'),
        ('other', 'Other'),
    ]
    
    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='staff_members')
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_profile')
    
    staff_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female')])
    
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    
    # Staff type and role
    staff_type = models.CharField(max_length=20, choices=STAFF_TYPES, default='other')
    position_title = models.CharField(max_length=200, help_text="e.g., Chief Accountant, Admin Officer")
    
    # Ghana-specific
    ghana_card_number = models.CharField(max_length=20, blank=True)
    
    # Professional Information
    qualifications = models.TextField(blank=True, help_text="Educational qualifications")
    date_joined = models.DateField(default=timezone.now)
    
    # Banking (for payroll)
    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=50, blank=True)
    
    photo = models.ImageField(upload_to='staff_photos/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'staff_members'
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'
        ordering = ['first_name', 'last_name']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.staff_id})"
    
    def save(self, *args, **kwargs):
        if not self.staff_id:
            self.staff_id = self.generate_staff_id()
        super().save(*args, **kwargs)
        
        # Update user role if user exists
        if self.user:
            if self.staff_type == 'account':
                self.user.role = 'account'
                self.user.save(update_fields=['role'])
    
    def generate_staff_id(self):
        """Generate unique staff ID"""
        year = timezone.now().year
        count = Staff.objects.filter(school=self.school).count() + 1
        staff_id = f"{self.school.code}/STF/{year}/{count:03d}"
        
        while Staff.objects.filter(staff_id=staff_id).exists():
            count += 1
            staff_id = f"{self.school.code}/STF/{year}/{count:03d}"
        
        return staff_id
    
    def get_full_name(self):
        """Get staff's full name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    def get_photo_url(self):
        """Get photo URL"""
        if self.photo:
            return self.photo.url
        return ''
    
    def is_account_staff(self):
        """Check if staff is account type"""
        return self.staff_type == 'account'
