"""
Custom User Model - Django ORM with standard authentication
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom user manager"""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError('Email is required')
        
        email = self.normalize_email(email)
        extra_fields.setdefault('username', email)  # Use email as username
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_super_admin', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'super_admin')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom User model"""
    
    # Role choices
    SUPER_ADMIN = 'super_admin'
    SCHOOL_ADMIN = 'school_admin'
    TEACHER = 'teacher'
    STUDENT = 'student'
    PARENT = 'parent'
    ACCOUNT = 'account'
    
    ROLE_CHOICES = [
        (SUPER_ADMIN, 'Super Admin'),
        (SCHOOL_ADMIN, 'School Admin'),
        (TEACHER, 'Teacher'),
        (STUDENT, 'Student'),
        (PARENT, 'Parent'),
        (ACCOUNT, 'Account'),
    ]
    
    # Override username to make it optional and use email instead
    username = models.CharField(max_length=150, unique=True, blank=True)
    email = models.EmailField(_('email address'), unique=True)
    
    # Custom fields
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=STUDENT)
    school = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True
    )
    
    # Additional profile fields
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    
    # System fields
    is_super_admin = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    
    # Timestamps are inherited from AbstractUser (date_joined, last_login)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # Email is already required as USERNAME_FIELD
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.email
    
    def save(self, *args, **kwargs):
        # Set username to email if not provided
        if not self.username:
            self.username = self.email
        super().save(*args, **kwargs)
    
    def get_full_name(self):
        """Return full name"""
        return f"{self.first_name} {self.last_name}".strip() or self.email
    
    def get_short_name(self):
        """Return short name"""
        return self.first_name or self.email.split('@')[0]
    
    def is_school_admin_role(self):
        """Check if user is school admin"""
        return self.role == self.SCHOOL_ADMIN
    
    def is_teacher_role(self):
        """Check if user is teacher"""
        return self.role == self.TEACHER
    
    def is_student_role(self):
        """Check if user is student"""
        return self.role == self.STUDENT
    
    def is_parent_role(self):
        """Check if user is parent"""
        return self.role == self.PARENT
    
    def get_profile_picture_url(self):
        """Get profile picture URL"""
        if self.profile_picture:
            return self.profile_picture.url
        return ''
    
    def has_access_to_school(self, school):
        """Check if user has access to a specific school"""
        if self.is_super_admin:
            return True
        return self.school_id == school.id if self.school else False
