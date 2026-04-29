from django import forms

from apps.teachers.models import Teacher

from .models import Class, GradeLevel, SchoolDivision


class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = ['division', 'grade_level', 'stream_code', 'class_teacher', 'capacity', 'room_number', 'is_active']
        widgets = {
            'division': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'grade_level': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'stream_code': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'placeholder': 'A'}),
            'class_teacher': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'capacity': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'room_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
        }

    def __init__(self, *args, **kwargs):
        self.school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)

        self.fields['stream_code'].label = 'Class Arm / Stream'
        self.fields['stream_code'].help_text = 'Examples: A, B, C'

        if self.school:
            self.fields['division'].queryset = SchoolDivision.objects.filter(school=self.school, is_active=True)
            self.fields['grade_level'].queryset = GradeLevel.objects.filter(school=self.school, is_active=True).select_related('division')
            self.fields['class_teacher'].queryset = Teacher.objects.filter(school=self.school, is_active=True)

        division_id = self.data.get('division') or getattr(getattr(self.instance, 'division', None), 'id', None)
        if division_id:
            self.fields['grade_level'].queryset = self.fields['grade_level'].queryset.filter(division_id=division_id)

    def clean(self):
        cleaned_data = super().clean()
        division = cleaned_data.get('division')
        grade_level = cleaned_data.get('grade_level')
        stream_code = (cleaned_data.get('stream_code') or '').strip().upper()

        if grade_level and division and grade_level.division_id != division.id:
            self.add_error('grade_level', 'Selected grade level does not belong to the selected division.')

        cleaned_data['stream_code'] = stream_code
        return cleaned_data
