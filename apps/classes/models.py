"""
Academic structure and class models for Ghanaian schools.
"""
from django.db import models

from apps.tenants.models import Tenant


class SchoolDivision(models.Model):
    """Top-level academic division inside a school."""

    DIVISION_TYPE_CHOICES = [
        ('creche', 'Creche'),
        ('kindergarten', 'Kindergarten'),
        ('primary', 'Primary'),
        ('jhs', 'Junior High School'),
        ('shs', 'Senior High School'),
        ('custom', 'Custom'),
    ]

    DEFAULT_DIVISION_CONFIG = {
        'combined': [
            {
                'division_type': 'kindergarten',
                'name': 'Kindergarten',
                'code': 'KG',
                'sort_order': 20,
                'is_official_basic_education': True,
            },
            {
                'division_type': 'primary',
                'name': 'Primary',
                'code': 'PRIMARY',
                'sort_order': 30,
                'is_official_basic_education': True,
            },
            {
                'division_type': 'jhs',
                'name': 'JHS',
                'code': 'JHS',
                'sort_order': 40,
                'is_official_basic_education': True,
            },
        ],
        'primary': [
            {
                'division_type': 'primary',
                'name': 'Primary',
                'code': 'PRIMARY',
                'sort_order': 30,
                'is_official_basic_education': True,
            },
        ],
        'jhs': [
            {
                'division_type': 'jhs',
                'name': 'JHS',
                'code': 'JHS',
                'sort_order': 40,
                'is_official_basic_education': True,
            },
        ],
        'shs': [
            {
                'division_type': 'shs',
                'name': 'SHS',
                'code': 'SHS',
                'sort_order': 50,
                'is_official_basic_education': False,
            },
        ],
    }

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='divisions')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    division_type = models.CharField(max_length=20, choices=DIVISION_TYPE_CHOICES, default='custom')
    sort_order = models.PositiveIntegerField(default=0)
    is_official_basic_education = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'school_divisions'
        ordering = ['sort_order', 'name']
        unique_together = [['school', 'name'], ['school', 'code']]

    def __str__(self):
        return f"{self.name} ({self.school.name})"

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.upper()
        super().save(*args, **kwargs)

    @classmethod
    def get_default_division_payloads(cls, school_type):
        return cls.DEFAULT_DIVISION_CONFIG.get(school_type, cls.DEFAULT_DIVISION_CONFIG['combined'])

    @classmethod
    def ensure_defaults_for_school(cls, school):
        created_or_existing = []
        for payload in cls.get_default_division_payloads(school.school_type):
            division, _ = cls.objects.get_or_create(
                school=school,
                code=payload['code'],
                defaults=payload,
            )
            created_or_existing.append(division)

        for division in created_or_existing:
            GradeLevel.ensure_defaults_for_division(division)

        return created_or_existing


class GradeLevel(models.Model):
    """Parent grade or year inside a school division."""

    KEY_PHASE_CHOICES = [
        ('foundation', 'Foundation'),
        ('lower_primary', 'Lower Primary'),
        ('upper_primary', 'Upper Primary'),
        ('jhs', 'Junior High School'),
        ('shs', 'Senior High School'),
        ('custom', 'Custom'),
    ]

    DEFAULT_GRADE_CONFIG = {
        'creche': [
            {'name': 'Creche 1', 'short_name': 'Cr1', 'level_code': 'CRECHE1', 'numeric_order': 1, 'key_phase': 'custom'},
            {'name': 'Creche 2', 'short_name': 'Cr2', 'level_code': 'CRECHE2', 'numeric_order': 2, 'key_phase': 'custom'},
        ],
        'kindergarten': [
            {'name': 'KG 1', 'short_name': 'KG1', 'level_code': 'KG1', 'numeric_order': 1, 'key_phase': 'foundation'},
            {'name': 'KG 2', 'short_name': 'KG2', 'level_code': 'KG2', 'numeric_order': 2, 'key_phase': 'foundation'},
        ],
        'primary': [
            {'name': 'Primary 1', 'short_name': 'P1', 'level_code': 'P1', 'official_basic_code': 'B1', 'numeric_order': 1, 'key_phase': 'lower_primary'},
            {'name': 'Primary 2', 'short_name': 'P2', 'level_code': 'P2', 'official_basic_code': 'B2', 'numeric_order': 2, 'key_phase': 'lower_primary'},
            {'name': 'Primary 3', 'short_name': 'P3', 'level_code': 'P3', 'official_basic_code': 'B3', 'numeric_order': 3, 'key_phase': 'lower_primary'},
            {'name': 'Primary 4', 'short_name': 'P4', 'level_code': 'P4', 'official_basic_code': 'B4', 'numeric_order': 4, 'key_phase': 'upper_primary'},
            {'name': 'Primary 5', 'short_name': 'P5', 'level_code': 'P5', 'official_basic_code': 'B5', 'numeric_order': 5, 'key_phase': 'upper_primary'},
            {'name': 'Primary 6', 'short_name': 'P6', 'level_code': 'P6', 'official_basic_code': 'B6', 'numeric_order': 6, 'key_phase': 'upper_primary'},
        ],
        'jhs': [
            {'name': 'JHS 1', 'short_name': 'JHS1', 'level_code': 'JHS1', 'numeric_order': 1, 'key_phase': 'jhs'},
            {'name': 'JHS 2', 'short_name': 'JHS2', 'level_code': 'JHS2', 'numeric_order': 2, 'key_phase': 'jhs'},
            {'name': 'JHS 3', 'short_name': 'JHS3', 'level_code': 'JHS3', 'numeric_order': 3, 'key_phase': 'jhs'},
        ],
        'shs': [
            {'name': 'SHS 1', 'short_name': 'SHS1', 'level_code': 'SHS1', 'numeric_order': 1, 'key_phase': 'shs'},
            {'name': 'SHS 2', 'short_name': 'SHS2', 'level_code': 'SHS2', 'numeric_order': 2, 'key_phase': 'shs'},
            {'name': 'SHS 3', 'short_name': 'SHS3', 'level_code': 'SHS3', 'numeric_order': 3, 'key_phase': 'shs'},
        ],
        'custom': [],
    }

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='grade_levels')
    division = models.ForeignKey(SchoolDivision, on_delete=models.CASCADE, related_name='grade_levels')
    name = models.CharField(max_length=100)
    short_name = models.CharField(max_length=20)
    level_code = models.CharField(max_length=20, help_text="Legacy code, e.g. KG1, P1, JHS1")
    official_basic_code = models.CharField(max_length=10, blank=True)
    numeric_order = models.PositiveIntegerField(default=0)
    key_phase = models.CharField(max_length=20, choices=KEY_PHASE_CHOICES, default='custom')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'grade_levels'
        ordering = ['division__sort_order', 'numeric_order', 'name']
        unique_together = [['school', 'level_code'], ['school', 'division', 'short_name']]

    def __str__(self):
        return f"{self.name} ({self.school.name})"

    @classmethod
    def ensure_defaults_for_division(cls, division):
        definitions = cls.DEFAULT_GRADE_CONFIG.get(division.division_type, [])
        created_or_existing = []

        for definition in definitions:
            defaults = {
                'name': definition['name'],
                'short_name': definition['short_name'],
                'official_basic_code': definition.get('official_basic_code', ''),
                'numeric_order': definition['numeric_order'],
                'key_phase': definition['key_phase'],
                'is_active': True,
            }
            grade_level, _ = cls.objects.get_or_create(
                school=division.school,
                division=division,
                level_code=definition['level_code'],
                defaults=defaults,
            )
            created_or_existing.append(grade_level)

        return created_or_existing


class Class(models.Model):
    """Operational class stream or class arm inside a grade level."""

    LEGACY_LEVEL_DISPLAY_MAP = {
        'CRECHE1': 'Creche 1',
        'CRECHE2': 'Creche 2',
        'KG1': 'KG 1',
        'KG2': 'KG 2',
        'P1': 'Primary 1',
        'P2': 'Primary 2',
        'P3': 'Primary 3',
        'P4': 'Primary 4',
        'P5': 'Primary 5',
        'P6': 'Primary 6',
        'JHS1': 'JHS 1',
        'JHS2': 'JHS 2',
        'JHS3': 'JHS 3',
        'SHS1': 'SHS 1',
        'SHS2': 'SHS 2',
        'SHS3': 'SHS 3',
    }

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='classes')
    division = models.ForeignKey(
        SchoolDivision,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classes',
    )
    grade_level = models.ForeignKey(
        GradeLevel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classes',
    )

    name = models.CharField(max_length=50, help_text="e.g., JHS 1A, Primary 3B")
    level = models.CharField(max_length=20, blank=True, help_text="Legacy level code, e.g. KG1, P1, JHS1")
    section = models.CharField(max_length=10, blank=True, help_text="Legacy class arm, e.g. A, B, C")
    stream_code = models.CharField(max_length=10, blank=True, help_text="Current class arm, e.g. A, B, C")

    class_teacher = models.ForeignKey(
        'teachers.Teacher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='class_teacher_of',
    )

    capacity = models.IntegerField(default=40, help_text="Maximum number of students")
    room_number = models.CharField(max_length=20, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'classes'
        verbose_name = 'Class'
        verbose_name_plural = 'Classes'
        ordering = ['division__sort_order', 'grade_level__numeric_order', 'stream_code', 'name']
        unique_together = [['school', 'name']]

    def __str__(self):
        return f"{self.name} ({self.school.name})"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        self.stream_code = (self.stream_code or self.section or '').strip().upper()
        self.section = self.stream_code

        if not self.grade_level_id and self.school_id and self.level:
            self.grade_level = GradeLevel.objects.filter(school_id=self.school_id, level_code=self.level).select_related('division').first()

        if self.grade_level_id:
            self.division = self.grade_level.division
            self.level = self.grade_level.level_code
            self.name = self.build_name()
        elif self.level and not self.name:
            self.name = self.build_name_from_level()

        super().save(*args, **kwargs)

        if is_new and self.grade_level_id:
            self.assign_curriculum_subjects()

    def assign_curriculum_subjects(self):
        """Auto-assign curriculum subjects based on grade level."""
        from apps.subjects.models import CurriculumSubjectOffering, Subject
        from apps.tenants.models import Tenant
        academic_year = self.school.academic_year or Tenant.get_current_academic_year()
        existing_offerings = CurriculumSubjectOffering.objects.filter(
            school=self.school,
            grade_level=self.grade_level,
            academic_year=academic_year,
            is_active=True,
        ).exists()
        if not existing_offerings:
            CurriculumSubjectOffering.ensure_default_offerings_for_school(self.school)

    def build_name(self):
        base_name = self.get_grade_display_name()
        stream = self.get_stream_display_name()
        return f"{base_name}{stream}" if stream else base_name

    def build_name_from_level(self):
        base_name = self.LEGACY_LEVEL_DISPLAY_MAP.get(self.level, self.level)
        stream = self.get_stream_display_name()
        return f"{base_name}{stream}" if stream else base_name

    def get_level_display(self):
        return self.get_grade_display_name()

    def get_division_display_name(self):
        if self.division_id:
            return self.division.name
        if self.grade_level_id:
            return self.grade_level.division.name
        if self.level.startswith('KG'):
            return 'Kindergarten'
        if self.level.startswith('P'):
            return 'Primary'
        if self.level.startswith('JHS'):
            return 'JHS'
        if self.level.startswith('SHS'):
            return 'SHS'
        return 'Unassigned'

    def get_grade_display_name(self):
        if self.grade_level_id:
            return self.grade_level.name
        return self.LEGACY_LEVEL_DISPLAY_MAP.get(self.level, self.level or self.name)

    def get_stream_display_name(self):
        return self.stream_code or self.section or ''

    def get_student_count(self):
        """Get number of students in this class."""
        return self.students.filter(status='active').count()

    def is_full(self):
        """Check if class is at capacity."""
        return self.get_student_count() >= self.capacity

    def get_available_slots(self):
        """Get number of available slots."""
        return max(0, self.capacity - self.get_student_count())
