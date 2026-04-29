from django import forms

from apps.classes.models import Class
from apps.students.models import Student

from .models import FeeStructure, StudentPayment


class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['name', 'class_assigned', 'academic_year', 'term', 'amount', 'due_date', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'class_assigned': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'academic_year': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'term': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'amount': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'step': '0.01', 'min': '0'}),
            'due_date': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        self.fields['class_assigned'].required = False
        if school:
            self.fields['class_assigned'].queryset = Class.objects.filter(school=school, is_active=True)


class StudentPaymentForm(forms.ModelForm):
    class Meta:
        model = StudentPayment
        fields = ['student', 'fee_structure', 'amount_paid', 'payment_date', 'payment_method', 'reference', 'notes']
        widgets = {
            'student': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'fee_structure': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'amount_paid': forms.NumberInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'step': '0.01', 'min': '0'}),
            'payment_date': forms.DateInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'reference': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'notes': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        self.fields['fee_structure'].required = False
        if school:
            self.fields['student'].queryset = Student.objects.filter(school=school, status='active').order_by('first_name', 'last_name')
            self.fields['fee_structure'].queryset = FeeStructure.objects.filter(school=school, is_active=True).order_by('-academic_year', 'name')
