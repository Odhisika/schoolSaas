"""
Student Forms
"""
from django import forms

from apps.classes.models import Class, GradeLevel, SchoolDivision

from .models import Student


class StudentForm(forms.ModelForm):
    """Form for creating/editing students."""

    division = forms.ModelChoiceField(
        queryset=SchoolDivision.objects.none(),
        required=False,
        widget=forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
    )
    grade_level = forms.ModelChoiceField(
        queryset=GradeLevel.objects.none(),
        required=False,
        widget=forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
    )

    class Meta:
        model = Student
        fields = [
            'first_name', 'middle_name', 'last_name',
            'date_of_birth', 'gender',
            'phone', 'email', 'address', 'region',
            'ghana_card_number',
            'current_class', 'admission_date', 'previous_school',
            'parent_name', 'parent_phone', 'parent_email',
            'parent_address', 'parent_occupation',
            'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship',
            'blood_group', 'allergies', 'medical_conditions',
            'photo', 'status',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'middle_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'last_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'phone': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'email': forms.EmailInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'address': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
            'region': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'ghana_card_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'current_class': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'admission_date': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'previous_school': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'parent_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'parent_phone': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'parent_email': forms.EmailInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'parent_address': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 2}),
            'parent_occupation': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'emergency_contact_relationship': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'blood_group': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'allergies': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 2}),
            'medical_conditions': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 2}),
            'photo': forms.FileInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'status': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
        }

    def __init__(self, *args, **kwargs):
        self.school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)

        if self.school:
            divisions = SchoolDivision.objects.filter(school=self.school, is_active=True)
            grade_levels = GradeLevel.objects.filter(school=self.school, is_active=True).select_related('division')
            classes = Class.objects.filter(school=self.school, is_active=True).select_related('division', 'grade_level')

            self.fields['division'].queryset = divisions
            self.fields['grade_level'].queryset = grade_levels
            self.fields['current_class'].queryset = classes

        division_id = self.data.get('division') or getattr(getattr(self.instance.current_class, 'division', None), 'id', None)
        grade_level_id = self.data.get('grade_level') or getattr(getattr(self.instance, 'current_class', None), 'grade_level_id', None)

        if division_id:
            self.fields['grade_level'].queryset = self.fields['grade_level'].queryset.filter(division_id=division_id)

        if grade_level_id:
            self.fields['current_class'].queryset = self.fields['current_class'].queryset.filter(grade_level_id=grade_level_id)
        elif division_id:
            self.fields['current_class'].queryset = self.fields['current_class'].queryset.filter(division_id=division_id)

        if self.instance.pk and self.instance.current_class_id:
            self.fields['division'].initial = self.instance.current_class.division_id
            self.fields['grade_level'].initial = self.instance.current_class.grade_level_id

    def clean(self):
        cleaned_data = super().clean()
        division = cleaned_data.get('division')
        grade_level = cleaned_data.get('grade_level')
        current_class = cleaned_data.get('current_class')

        if current_class:
            if not division:
                cleaned_data['division'] = current_class.division
                division = current_class.division
            if not grade_level:
                cleaned_data['grade_level'] = current_class.grade_level
                grade_level = current_class.grade_level

            if division and current_class.division_id != division.id:
                self.add_error('current_class', 'Selected class does not belong to the chosen division.')

            if grade_level and current_class.grade_level_id != grade_level.id:
                self.add_error('current_class', 'Selected class does not belong to the chosen grade level.')

        return cleaned_data


class StudentFilterForm(forms.Form):
    """Form for filtering students."""

    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'placeholder': 'Search...'}),
    )
    division_filter = forms.ModelChoiceField(
        queryset=SchoolDivision.objects.none(),
        required=False,
        empty_label='All Divisions',
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'}),
    )
    grade_filter = forms.ModelChoiceField(
        queryset=GradeLevel.objects.none(),
        required=False,
        empty_label='All Grades',
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'}),
    )
    class_filter = forms.ModelChoiceField(
        queryset=Class.objects.none(),
        required=False,
        empty_label='All Classes',
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'}),
    )
    gender = forms.ChoiceField(
        choices=[('', 'All'), ('male', 'Male'), ('female', 'Female')],
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'}),
    )
    status = forms.ChoiceField(
        choices=[('', 'All')] + Student.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'}),
    )

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        if school:
            self.fields['division_filter'].queryset = SchoolDivision.objects.filter(school=school, is_active=True)
            self.fields['grade_filter'].queryset = GradeLevel.objects.filter(school=school, is_active=True).select_related('division')
            self.fields['class_filter'].queryset = Class.objects.filter(school=school, is_active=True).select_related('division', 'grade_level')

        division_id = self.data.get('division_filter')
        grade_level_id = self.data.get('grade_filter')

        if division_id:
            self.fields['grade_filter'].queryset = self.fields['grade_filter'].queryset.filter(division_id=division_id)
            self.fields['class_filter'].queryset = self.fields['class_filter'].queryset.filter(division_id=division_id)

        if grade_level_id:
            self.fields['class_filter'].queryset = self.fields['class_filter'].queryset.filter(grade_level_id=grade_level_id)
