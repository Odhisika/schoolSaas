"""
Tenant (School) Models - Django ORM with SQLite/PostgreSQL
"""
from django.db import models
from django.db.utils import OperationalError, ProgrammingError
from django.utils import timezone
from datetime import timedelta
import random
import string


class Tenant(models.Model):
    """School/Tenant Model"""

    GRADING_COMPONENT_FIELDS = [
        ('class_score', 'Class Score', 'class_score_enabled', 'class_score_weight'),
        ('exam_score', 'Exam Score', 'exam_score_enabled', 'exam_score_weight'),
        ('assignment_score', 'Assignments', 'assignment_score_enabled', 'assignment_score_weight'),
        ('quiz_score', 'Quizzes', 'quiz_score_enabled', 'quiz_score_weight'),
        ('project_score', 'Projects', 'project_score_enabled', 'project_score_weight'),
        ('other_score', 'Other', 'other_score_enabled', 'other_score_weight'),
    ]
    
    SCHOOL_TYPE_CHOICES = [
        ('primary', 'Primary School'),
        ('jhs', 'Junior High School'),
        ('shs', 'Senior High School'),
        ('combined', 'Combined School'),
    ]
    
    STATUS_CHOICES = [
        ('trial', 'Trial'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('expired', 'Expired'),
    ]
    
    SUBSCRIPTION_CHOICES = [
        ('trial', 'Free Trial'),
        ('basic', 'Basic Plan'),
        ('premium', 'Premium Plan'),
        ('enterprise', 'Enterprise Plan'),
    ]
    
    # Basic Information
    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    school_type = models.CharField(max_length=20, choices=SCHOOL_TYPE_CHOICES, default='combined')
    
    # Contact Information
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    region = models.CharField(max_length=50, blank=True)
    
    # Branding
    logo = models.ImageField(upload_to='school_logos/', blank=True, null=True)
    motto = models.CharField(max_length=200, blank=True)
    mission_statement = models.TextField(blank=True)
    vision_statement = models.TextField(blank=True)
    primary_color = models.CharField(max_length=7, default='#3B82F6')
    secondary_color = models.CharField(max_length=7, default='#10B981')
    
    # Subscription
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='trial')
    subscription_plan = models.CharField(max_length=20, choices=SUBSCRIPTION_CHOICES, default='trial')
    subscription_start = models.DateTimeField(default=timezone.now)
    subscription_end = models.DateTimeField()
    
    # Limits
    max_students = models.IntegerField(default=50)
    max_teachers = models.IntegerField(default=10)
    
    # Settings (stored as JSON)
    academic_year = models.CharField(max_length=20, blank=True)
    current_term = models.CharField(max_length=20, default='first_term')
    grading_system = models.CharField(max_length=20, default='primary_jhs')
    class_score_enabled = models.BooleanField(default=True)
    class_score_weight = models.PositiveIntegerField(default=40)
    exam_score_enabled = models.BooleanField(default=True)
    exam_score_weight = models.PositiveIntegerField(default=60)
    assignment_score_enabled = models.BooleanField(default=False)
    assignment_score_weight = models.PositiveIntegerField(default=10)
    quiz_score_enabled = models.BooleanField(default=False)
    quiz_score_weight = models.PositiveIntegerField(default=10)
    project_score_enabled = models.BooleanField(default=False)
    project_score_weight = models.PositiveIntegerField(default=10)
    other_score_enabled = models.BooleanField(default=False)
    other_score_weight = models.PositiveIntegerField(default=10)
    pass_mark = models.PositiveIntegerField(default=40)
    grade_a1_min = models.PositiveIntegerField(default=80)
    grade_b2_min = models.PositiveIntegerField(default=70)
    grade_b3_min = models.PositiveIntegerField(default=65)
    grade_c4_min = models.PositiveIntegerField(default=60)
    grade_c5_min = models.PositiveIntegerField(default=55)
    grade_c6_min = models.PositiveIntegerField(default=50)
    grade_d7_min = models.PositiveIntegerField(default=45)
    grade_e8_min = models.PositiveIntegerField(default=40)
    allow_sms = models.BooleanField(default=True)
    allow_mobile_money = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'schools'
        verbose_name = 'School'
        verbose_name_plural = 'Schools'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def save(self, *args, **kwargs):
        is_new = self._state.adding

        if not self.code:
            self.code = self.generate_school_code()
        
        if not self.subscription_end:
            self.subscription_end = timezone.now() + timedelta(days=14)
        
        if not self.academic_year:
            self.academic_year = self.get_current_academic_year()
        
        super().save(*args, **kwargs)

        if is_new:
            try:
                from apps.classes.models import SchoolDivision

                SchoolDivision.ensure_defaults_for_school(self)
            except (OperationalError, ProgrammingError):
                # The academic structure tables may not exist yet during migration rollout.
                pass

            try:
                from apps.subjects.models import Subject

                Subject.ensure_defaults_for_school(self)
            except (OperationalError, ProgrammingError):
                # The subject tables may not exist yet during migration rollout.
                pass
    
    @staticmethod
    def generate_school_code():
        """Generate unique school code"""
        while True:
            code = 'SCH' + ''.join(random.choices(string.digits, k=6))
            if not Tenant.objects.filter(code=code).exists():
                return code
    
    @staticmethod
    def get_current_academic_year():
        """Get current academic year based on Ghana school calendar"""
        now = timezone.now()
        if now.month >= 9:  # September onwards
            return f"{now.year}/{now.year + 1}"
        else:
            return f"{now.year - 1}/{now.year}"
    
    def is_active(self):
        """Check if subscription is active"""
        if self.status not in ['active', 'trial']:
            return False
        return self.subscription_end > timezone.now()

    def get_effective_status(self):
        """Return the live subscription state, factoring in the end date."""
        if self.subscription_end and self.subscription_end <= timezone.now():
            return 'expired'
        return self.status

    def get_effective_status_display(self):
        """Return the display label for the live subscription state."""
        effective_status = self.get_effective_status()
        status_labels = dict(self.STATUS_CHOICES)
        return status_labels.get(effective_status, effective_status.replace('_', ' ').title())
    
    def is_trial(self):
        """Check if on trial"""
        return self.subscription_plan == 'trial' or self.status == 'trial'
    
    def days_remaining(self):
        """Get days remaining in subscription"""
        if self.subscription_end:
            delta = self.subscription_end - timezone.now()
            return max(0, delta.days)
        return 0
    
    def can_add_students(self, count=1):
        """Check if can add more students"""
        if self.max_students == -1:  # Unlimited
            return True
        
        from apps.students.models import Student
        current_count = Student.objects.filter(school=self, status='active').count()
        return (current_count + count) <= self.max_students
    
    def can_add_teachers(self, count=1):
        """Check if can add more teachers"""
        if self.max_teachers == -1:  # Unlimited
            return True
        
        from apps.teachers.models import Teacher
        current_count = Teacher.objects.filter(school=self, is_active=True).count()
        return (current_count + count) <= self.max_teachers
    
    def get_student_count(self):
        """Get total number of active students"""
        from apps.students.models import Student
        return Student.objects.filter(school=self, status='active').count()
    
    def get_teacher_count(self):
        """Get total number of active teachers"""
        from apps.teachers.models import Teacher
        return Teacher.objects.filter(school=self, is_active=True).count()
    
    def has_feature(self, feature_name):
        """Check if tenant has access to a feature"""
        from django.conf import settings
        plan = settings.SUBSCRIPTION_PLANS.get(self.subscription_plan, {})
        features = plan.get('features', [])
        
        if 'all_features' in features:
            return True
        
        return feature_name in features
    
    def get_logo_url(self):
        """Get logo URL"""
        if self.logo:
            return self.logo.url
        return ''

    def get_grading_components(self, enabled_only=False):
        components = []
        for field_name, label, enabled_field, weight_field in self.GRADING_COMPONENT_FIELDS:
            component = {
                'field': field_name,
                'label': label,
                'enabled': getattr(self, enabled_field),
                'weight': getattr(self, weight_field),
            }
            if enabled_only and not component['enabled']:
                continue
            components.append(component)
        return components

    def get_enabled_grading_components(self):
        return self.get_grading_components(enabled_only=True)

    def get_grading_component_summary(self):
        enabled_components = self.get_enabled_grading_components()
        if not enabled_components:
            return 'No grading components configured'
        return ' + '.join(
            f"{component['label']} ({component['weight']}%)"
            for component in enabled_components
        )

    def get_grading_scale(self):
        return [
            ('A1', self.grade_a1_min),
            ('B2', self.grade_b2_min),
            ('B3', self.grade_b3_min),
            ('C4', self.grade_c4_min),
            ('C5', self.grade_c5_min),
            ('C6', self.grade_c6_min),
            ('D7', self.grade_d7_min),
            ('E8', self.grade_e8_min),
        ]

    def get_grade_for_score(self, score):
        numeric_score = float(score or 0)
        for label, minimum in self.get_grading_scale():
            if numeric_score >= minimum:
                return label
        return 'F9'

    def is_passing_score(self, score):
        return float(score or 0) >= self.pass_mark

    def get_grading_scale_display(self):
        parts = []
        thresholds = self.get_grading_scale()
        for index, (label, minimum) in enumerate(thresholds):
            maximum = 100 if index == 0 else thresholds[index - 1][1] - 1
            parts.append(f'{label} ({minimum}-{maximum})')
        parts.append(f'F9 (0-{self.grade_e8_min - 1})')
        return ', '.join(parts)
    
    def activate(self):
        """Activate school subscription"""
        self.status = 'active'
        self.save()
    
    def suspend(self):
        """Suspend school subscription"""
        self.status = 'suspended'
        self.save()
    
    def extend_subscription(self, days):
        """Extend subscription by number of days"""
        self.subscription_end = self.subscription_end + timedelta(days=days)
        self.save()

    def renew_subscription(self, days, plan_name=None):
        """Renew or extend a subscription from the current end date or from now if expired."""
        base_date = self.subscription_end if self.subscription_end and self.subscription_end > timezone.now() else timezone.now()
        self.subscription_start = timezone.now()
        self.subscription_end = base_date + timedelta(days=days)

        if plan_name:
            self.upgrade_plan(plan_name)
        else:
            self.status = 'trial' if self.subscription_plan == 'trial' else 'active'
            self.save()

        if self.subscription_plan != 'trial' and self.status != 'active':
            self.status = 'active'
            self.save(update_fields=['status'])

        return self.subscription_end
    
    def upgrade_plan(self, plan_name):
        """Upgrade to a different subscription plan"""
        from django.conf import settings
        plan = settings.SUBSCRIPTION_PLANS.get(plan_name)
        
        if plan:
            self.subscription_plan = plan_name
            self.max_students = plan['max_students']
            self.max_teachers = plan['max_teachers']
            self.save()
            return True
        return False
