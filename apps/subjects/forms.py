from django import forms

from apps.classes.models import Class, GradeLevel, SchoolDivision
from apps.teachers.models import Teacher

from .models import CurriculumSubjectOffering, Subject, SubjectAssignment


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'description', 'is_core', 'is_active', 'is_custom']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'code': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)

    def clean_code(self):
        code = (self.cleaned_data.get('code') or '').upper().strip()
        if self.school:
            queryset = Subject.objects.filter(school=self.school, code=code)
            if self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                raise forms.ValidationError('A subject with this code already exists for this school.')
        return code


class CurriculumSubjectOfferingForm(forms.ModelForm):
    class Meta:
        model = CurriculumSubjectOffering
        fields = [
            'division', 'grade_level', 'subject', 'academic_year',
            'is_core', 'is_optional', 'weekly_periods', 'display_order',
            'notes', 'is_active',
        ]
        widgets = {
            'division': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'grade_level': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'subject': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'academic_year': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'weekly_periods': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0}),
            'display_order': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 0}),
            'notes': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)

        if self.school:
            self.fields['division'].queryset = SchoolDivision.objects.filter(school=self.school, is_active=True)
            self.fields['grade_level'].queryset = GradeLevel.objects.filter(school=self.school, is_active=True).select_related('division')
            self.fields['subject'].queryset = Subject.objects.filter(school=self.school, is_active=True)
            self.fields['academic_year'].initial = self.initial.get('academic_year') or self.school.academic_year

        division_id = self.data.get('division') or getattr(getattr(self.instance, 'division', None), 'id', None)
        if division_id:
            self.fields['grade_level'].queryset = self.fields['grade_level'].queryset.filter(division_id=division_id)

    def clean(self):
        cleaned_data = super().clean()
        division = cleaned_data.get('division')
        grade_level = cleaned_data.get('grade_level')
        subject = cleaned_data.get('subject')
        academic_year = cleaned_data.get('academic_year')

        if grade_level and division and grade_level.division_id != division.id:
            self.add_error('grade_level', 'Selected grade level does not belong to the selected division.')

        if subject and cleaned_data.get('is_core') and cleaned_data.get('is_optional'):
            self.add_error('is_optional', 'A subject offering cannot be both core and optional.')

        if self.school and grade_level and subject and academic_year:
            queryset = CurriculumSubjectOffering.objects.filter(
                school=self.school,
                grade_level=grade_level,
                subject=subject,
                academic_year=academic_year,
            )
            if self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                self.add_error('subject', 'This subject is already offered to the selected grade for that academic year.')

        return cleaned_data


class SubjectAssignmentForm(forms.ModelForm):
    class Meta:
        model = SubjectAssignment
        fields = ['class_assigned', 'offering', 'teacher', 'academic_year', 'term', 'is_active']
        widgets = {
            'class_assigned': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'offering': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'teacher': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'academic_year': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'term': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
        }

    def __init__(self, *args, **kwargs):
        self.school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        academic_year = (
            self.data.get('academic_year')
            or getattr(self.instance, 'academic_year', None)
            or self.initial.get('academic_year')
            or getattr(self.school, 'academic_year', None)
        )

        if self.school:
            self.fields['class_assigned'].queryset = Class.objects.filter(
                school=self.school,
                is_active=True,
            ).select_related('division', 'grade_level')
            self.fields['offering'].queryset = CurriculumSubjectOffering.objects.filter(
                school=self.school,
                academic_year=academic_year,
                is_active=True,
            ).select_related('division', 'grade_level', 'subject')
            self.fields['teacher'].queryset = Teacher.objects.filter(school=self.school, is_active=True)
            self.fields['academic_year'].initial = academic_year

        self.fields['offering'].label_from_instance = (
            lambda offering: f'{offering.grade_level.name} - {offering.subject.name} ({offering.academic_year})'
        )

    def clean(self):
        cleaned_data = super().clean()
        class_assigned = cleaned_data.get('class_assigned')
        offering = cleaned_data.get('offering')
        teacher = cleaned_data.get('teacher')
        academic_year = cleaned_data.get('academic_year')

        if class_assigned and offering:
            if class_assigned.school_id != offering.school_id:
                self.add_error('offering', 'Selected offering must belong to the same school as the class.')
            elif class_assigned.grade_level_id != offering.grade_level_id:
                self.add_error('offering', 'Selected offering must match the selected class grade level.')

        if teacher and class_assigned and teacher.school_id != class_assigned.school_id:
            self.add_error('teacher', 'Selected teacher must belong to the same school as the class.')

        if self.school and class_assigned and offering and academic_year:
            queryset = SubjectAssignment.objects.filter(
                offering=offering,
                teacher=teacher,
                class_assigned=class_assigned,
                academic_year=academic_year,
                term=cleaned_data.get('term'),
            )
            if self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                self.add_error('teacher', 'This teacher is already assigned to that class offering for the selected term.')

        return cleaned_data
