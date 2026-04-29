from django import forms
from apps.classes.models import Class, SchoolDivision, GradeLevel
from apps.subjects.models import Subject
from apps.teachers.models import Teacher

from .models import TimetableEntry, TimeSlot, TimetableTemplate, TimetableTemplateEntry


class TimetableEntryForm(forms.ModelForm):
    class Meta:
        model = TimetableEntry
        fields = ['class_assigned', 'subject', 'teacher', 'day', 'period_number', 'time_slot', 'academic_year', 'term', 'notes']
        widgets = {
            'class_assigned': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'subject': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'teacher': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'day': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'period_number': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 1, 'max': 10}),
            'time_slot': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'academic_year': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'term': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'notes': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        selected_class = kwargs.pop('selected_class', None)
        super().__init__(*args, **kwargs)
        
        if school:
            self.fields['class_assigned'].queryset = Class.objects.filter(
                school=school,
                is_active=True,
            ).select_related('division', 'grade_level')
            
            self.fields['teacher'].queryset = Teacher.objects.filter(
                school=school,
                is_active=True
            )
            
            self.fields['time_slot'].queryset = TimeSlot.objects.filter(
                school=school,
                is_active=True
            )
            
            # Filter subjects by class's grade level
            if selected_class:
                self.fields['class_assigned'].initial = selected_class
                self.fields['subject'].queryset = Subject.objects.filter(
                    curriculum_offerings__school=school,
                    curriculum_offerings__grade_level=selected_class.grade_level,
                    curriculum_offerings__academic_year=school.academic_year,
                    curriculum_offerings__is_active=True,
                ).distinct()
            else:
                self.fields['subject'].queryset = Subject.objects.filter(
                    school=school,
                    is_active=True
                )


class TimeSlotForm(forms.ModelForm):
    class Meta:
        model = TimeSlot
        fields = ['day', 'period_number', 'start_time', 'end_time', 'is_break', 'break_name']
        widgets = {
            'day': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'period_number': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 1}),
            'start_time': forms.TimeInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'time'}),
            'is_break': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
            'break_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
        }
    
    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
    
    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        if start_time and end_time and end_time <= start_time:
            self.add_error('end_time', 'End time must be later than start time.')
        
        return cleaned_data


class TimetableTemplateForm(forms.ModelForm):
    class Meta:
        model = TimetableTemplate
        fields = ['name', 'division', 'grade_level', 'is_active', 'is_default']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'division': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'grade_level': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }
    
    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        
        if school:
            self.fields['division'].queryset = SchoolDivision.objects.filter(
                school=school,
                is_active=True
            )
            self.fields['grade_level'].queryset = GradeLevel.objects.filter(
                school=school,
                is_active=True
            ).select_related('division')


class TimetableTemplateEntryForm(forms.ModelForm):
    class Meta:
        model = TimetableTemplateEntry
        fields = ['template', 'subject', 'day', 'period_number', 'weekly_count']
        widgets = {
            'template': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'subject': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'day': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'period_number': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 1}),
            'weekly_count': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'min': 1, 'max': 7}),
        }
    
    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        
        if school:
            self.fields['template'].queryset = TimetableTemplate.objects.filter(school=school)
            self.fields['subject'].queryset = Subject.objects.filter(school=school, is_active=True)
