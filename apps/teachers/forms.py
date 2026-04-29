"""
Teacher and Staff Forms
"""
from django import forms
from .models import Teacher, Staff


class TeacherForm(forms.ModelForm):
    """Form for creating/editing teachers"""
    
    class Meta:
        model = Teacher
        fields = [
            'first_name', 'middle_name', 'last_name',
            'date_of_birth', 'gender',
            'phone', 'email', 'address',
            'ghana_card_number', 'ges_number',
            'qualifications', 'specialization', 'date_joined',
            'division',
            'bank_name', 'account_number',
            'photo', 'is_active'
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
            'ghana_card_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'ges_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'qualifications': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
            'specialization': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'date_joined': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'division': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'bank_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'account_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'photo': forms.FileInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        if school:
            self.fields['division'].queryset = self.fields['division'].queryset.filter(school=school, is_active=True)


class TeacherFilterForm(forms.Form):
    """Form for filtering teachers"""
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border rounded-lg',
            'placeholder': 'Search by name, staff ID, or email...'
        })
    )
    
    gender = forms.ChoiceField(
        choices=[('', 'All'), ('male', 'Male'), ('female', 'Female')],
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'})
    )
    
    is_active = forms.ChoiceField(
        choices=[('', 'All'), ('true', 'Active'), ('false', 'Inactive')],
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'})
    )


class StaffForm(forms.ModelForm):
    """Form for creating/editing non-teaching staff"""
    
    class Meta:
        model = Staff
        fields = [
            'first_name', 'middle_name', 'last_name',
            'date_of_birth', 'gender',
            'phone', 'email', 'address',
            'staff_type', 'position_title',
            'ghana_card_number',
            'qualifications', 'date_joined',
            'bank_name', 'account_number',
            'photo', 'is_active'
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
            'staff_type': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'position_title': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'ghana_card_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'qualifications': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
            'date_joined': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'bank_name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'account_number': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'photo': forms.FileInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }


class StaffFilterForm(forms.Form):
    """Form for filtering staff"""
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border rounded-lg',
            'placeholder': 'Search by name, staff ID, or email...'
        })
    )
    
    staff_type = forms.ChoiceField(
        choices=[('', 'All')] + Staff.STAFF_TYPES,
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'})
    )
    
    gender = forms.ChoiceField(
        choices=[('', 'All'), ('male', 'Male'), ('female', 'Female')],
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'})
    )
    
    is_active = forms.ChoiceField(
        choices=[('', 'All'), ('true', 'Active'), ('false', 'Inactive')],
        required=False,
        widget=forms.Select(attrs={'class': 'px-4 py-2 border rounded-lg'})
    )
