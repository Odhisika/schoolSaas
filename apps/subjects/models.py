"""
Subject catalog and curriculum offering models.
"""
from django.core.exceptions import ValidationError
from django.db import models

from apps.classes.models import Class, GradeLevel, SchoolDivision
from apps.teachers.models import Teacher
from apps.tenants.models import Tenant


class Subject(models.Model):
    """Reusable subject catalog for a school."""

    DEFAULT_SUBJECT_DEFINITIONS = {
        'LNL': {'name': 'Language and Literacy', 'is_core': True},
        'NUM': {'name': 'Numeracy', 'is_core': True},
        'KGCA': {'name': 'Creative Arts', 'is_core': True},
        'KGOWOP': {'name': 'Our World Our People', 'is_core': True},
        'ENG': {'name': 'English Language', 'is_core': True},
        'MATH': {'name': 'Mathematics', 'is_core': True},
        'SCI': {'name': 'Science', 'is_core': True},
        'HIST': {'name': 'History', 'is_core': True},
        'CA': {'name': 'Creative Arts', 'is_core': True},
        'OWOP': {'name': 'Our World Our People', 'is_core': True},
        'RME': {'name': 'Religious and Moral Education', 'is_core': True},
        'PE': {'name': 'Physical Education', 'is_core': True},
        'GHL': {'name': 'Ghanaian Language', 'is_core': True},
        'COMP': {'name': 'Computing', 'is_core': True},
        'FR': {'name': 'French', 'is_core': False},
        'SST': {'name': 'Social Studies', 'is_core': True},
        'CAD': {'name': 'Creative Arts and Design', 'is_core': True},
        'CT': {'name': 'Career Technology', 'is_core': True},
        'PHE': {'name': 'Physical and Health Education', 'is_core': True},
        'ARB': {'name': 'Arabic', 'is_core': False},
    }

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100, help_text="e.g., Mathematics, English, Science")
    code = models.CharField(max_length=20, help_text="e.g., MATH, ENG, SCI")
    description = models.TextField(blank=True)
    is_core = models.BooleanField(default=True, help_text="Is this a core subject?")
    is_active = models.BooleanField(default=True)
    is_custom = models.BooleanField(default=False, help_text="Added by the school outside the seeded Ghana defaults.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'subjects'
        verbose_name = 'Subject'
        verbose_name_plural = 'Subjects'
        ordering = ['name']
        unique_together = [['school', 'code']]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.upper().strip()
        super().save(*args, **kwargs)

    @classmethod
    def ensure_subject_catalog_entry(cls, school, code, name=None, is_core=True):
        definition = cls.DEFAULT_SUBJECT_DEFINITIONS.get(code, {})
        subject, _ = cls.objects.get_or_create(
            school=school,
            code=code,
            defaults={
                'name': name or definition.get('name', code),
                'is_core': is_core if name else definition.get('is_core', is_core),
                'is_active': True,
                'is_custom': False,
            },
        )
        return subject

    @classmethod
    def ensure_default_catalog_for_school(cls, school):
        subjects = []
        for code, definition in cls.DEFAULT_SUBJECT_DEFINITIONS.items():
            subjects.append(
                cls.ensure_subject_catalog_entry(
                    school=school,
                    code=code,
                    name=definition['name'],
                    is_core=definition['is_core'],
                )
            )
        return subjects

    @classmethod
    def ensure_defaults_for_school(cls, school):
        cls.ensure_default_catalog_for_school(school)
        CurriculumSubjectOffering.ensure_default_offerings_for_school(school)


class CurriculumSubjectOffering(models.Model):
    """Subject offered to a division/grade in a specific academic year."""

    DEFAULT_OFFERINGS = {
        'kindergarten': {
            'KG1': ['LNL', 'NUM', 'KGCA', 'KGOWOP'],
            'KG2': ['LNL', 'NUM', 'KGCA', 'KGOWOP'],
        },
        'primary': {
            'P1': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P2': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P3': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL'],
            'P4': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
            'P5': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
            'P6': ['ENG', 'MATH', 'SCI', 'HIST', 'CA', 'OWOP', 'RME', 'PE', 'GHL', 'COMP', 'FR'],
        },
        'jhs': {
            'JHS1': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
            'JHS2': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
            'JHS3': ['ENG', 'MATH', 'SCI', 'SST', 'GHL', 'RME', 'CAD', 'CT', 'COMP', 'PHE', 'FR'],
        },
        'shs': {
            'SHS1': ['ENG', 'MATH', 'SCI'],
            'SHS2': ['ENG', 'MATH', 'SCI'],
            'SHS3': ['ENG', 'MATH', 'SCI'],
        },
    }

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='curriculum_offerings')
    division = models.ForeignKey(SchoolDivision, on_delete=models.CASCADE, related_name='curriculum_offerings')
    grade_level = models.ForeignKey(GradeLevel, on_delete=models.CASCADE, related_name='curriculum_offerings')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='curriculum_offerings')
    academic_year = models.CharField(max_length=20)
    is_core = models.BooleanField(default=True)
    is_optional = models.BooleanField(default=False)
    weekly_periods = models.PositiveIntegerField(default=0)
    display_order = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'curriculum_subject_offerings'
        ordering = ['division__sort_order', 'grade_level__numeric_order', 'display_order', 'subject__name']
        unique_together = [['school', 'grade_level', 'subject', 'academic_year']]

    def __str__(self):
        return f"{self.grade_level.name} - {self.subject.name} ({self.academic_year})"

    @classmethod
    def for_class(cls, class_assigned, academic_year):
        if not class_assigned or not class_assigned.grade_level_id:
            return cls.objects.none()
        return cls.objects.filter(
            school=class_assigned.school,
            grade_level=class_assigned.grade_level,
            academic_year=academic_year,
            is_active=True,
        ).select_related('subject', 'division', 'grade_level')

    @classmethod
    def ensure_default_offerings_for_school(cls, school):
        academic_year = school.academic_year or Tenant.get_current_academic_year()
        for grade_level in GradeLevel.objects.filter(school=school, is_active=True).select_related('division'):
            subject_codes = cls.DEFAULT_OFFERINGS.get(grade_level.division.division_type, {}).get(grade_level.level_code, [])
            for order, code in enumerate(subject_codes, start=1):
                subject = Subject.ensure_subject_catalog_entry(school, code)
                cls.objects.get_or_create(
                    school=school,
                    division=grade_level.division,
                    grade_level=grade_level,
                    subject=subject,
                    academic_year=academic_year,
                    defaults={
                        'is_core': subject.is_core,
                        'is_optional': not subject.is_core,
                        'weekly_periods': 0,
                        'display_order': order,
                        'is_active': True,
                    },
                )


class SubjectAssignment(models.Model):
    """Assign a subject or offering to teachers and class streams."""

    offering = models.ForeignKey(
        CurriculumSubjectOffering,
        on_delete=models.CASCADE,
        related_name='teacher_assignments',
    )
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='subject_assignments')
    class_assigned = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='subject_assignments')
    academic_year = models.CharField(max_length=20)
    term = models.CharField(max_length=20, choices=[
        ('first_term', 'First Term'),
        ('second_term', 'Second Term'),
        ('third_term', 'Third Term'),
    ])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'subject_assignments'
        verbose_name = 'Subject Assignment'
        verbose_name_plural = 'Subject Assignments'
        unique_together = [['offering', 'teacher', 'class_assigned', 'academic_year', 'term']]

    def __str__(self):
        return f"{self.offering.subject.name} - {self.teacher.get_full_name()} - {self.class_assigned.name}"

    @property
    def subject(self):
        return self.offering.subject

    def clean(self):
        if self.offering_id and self.class_assigned_id:
            if self.offering.school_id != self.class_assigned.school_id:
                raise ValidationError({'offering': 'Selected offering must belong to the same school as the class.'})
            if self.class_assigned.grade_level_id != self.offering.grade_level_id:
                raise ValidationError({'offering': 'Selected offering must match the class grade level.'})
        if self.teacher_id and self.class_assigned_id and self.teacher.school_id != self.class_assigned.school_id:
            raise ValidationError({'teacher': 'Selected teacher must belong to the same school as the class.'})
