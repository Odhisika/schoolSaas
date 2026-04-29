from django import forms
from django.conf import settings as django_settings
from apps.tenants.models import Tenant
from apps.accounts.models import User
from .models import SubscriptionRenewal, SystemConfiguration

class SchoolCreationForm(forms.Form):
    # School Details
    school_name = forms.CharField(
        label="School Name",
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    school_type = forms.ChoiceField(
        label="School Type",
        choices=Tenant.SCHOOL_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    school_email = forms.EmailField(
        label="School Email",
        widget=forms.EmailInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    school_phone = forms.CharField(
        label="School Phone",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    school_address = forms.CharField(
        label="School Address",
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
        required=False
    )
    subscription_plan = forms.ChoiceField(
        label="Subscription Plan",
        choices=Tenant.SUBSCRIPTION_CHOICES,
        widget=forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )

    # Admin Details
    admin_first_name = forms.CharField(
        label="Admin First Name",
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    admin_last_name = forms.CharField(
        label="Admin Last Name",
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    admin_email = forms.EmailField(
        label="Admin Email",
        help_text="This will be used as the username for login.",
        widget=forms.EmailInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    
    def clean_school_email(self):
        email = self.cleaned_data['school_email']
        # Check if tenant with this email exists? Maybe not strictly unique but good practice.
        # Strict uniqueness on admin_email is more important.
        return email

    def clean_admin_email(self):
        email = self.cleaned_data['admin_email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email


class SchoolUpdateForm(forms.ModelForm):
    class Meta:
        model = Tenant
        fields = [
            'name',
            'school_type',
            'email',
            'phone',
            'address',
            'region',
            'motto',
            'subscription_plan',
            'status',
            'subscription_end',
            'max_students',
            'max_teachers',
            'academic_year',
            'current_term',
            'grading_system',
            'allow_sms',
            'allow_mobile_money',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'school_type': forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'email': forms.EmailInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'phone': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'region': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'motto': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'subscription_plan': forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'status': forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'subscription_end': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'max_students': forms.NumberInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'max_teachers': forms.NumberInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'academic_year': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'current_term': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'grading_system': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'allow_sms': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500'}),
            'allow_mobile_money': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.subscription_end:
            self.initial['subscription_end'] = self.instance.subscription_end.strftime('%Y-%m-%dT%H:%M')


class SystemConfigurationForm(forms.ModelForm):
    class Meta:
        model = SystemConfiguration
        fields = [
            'app_name',
            'system_timezone',
            'support_email',
            'default_from_email',
            'sms_sender_id',
            'allow_school_registrations',
            'maintenance_message',
            'backup_retention_days',
            'storage_limit_mb',
        ]
        widgets = {
            'app_name': forms.TextInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'system_timezone': forms.TextInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'support_email': forms.EmailInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'default_from_email': forms.EmailInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'sms_sender_id': forms.TextInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'allow_school_registrations': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500'}),
            'maintenance_message': forms.Textarea(attrs={'rows': 4, 'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'backup_retention_days': forms.NumberInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
            'storage_limit_mb': forms.NumberInput(attrs={'class': 'w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm'}),
        }


class SubscriptionRenewalForm(forms.ModelForm):
    plan = forms.ChoiceField(
        choices=Tenant.SUBSCRIPTION_CHOICES,
        widget=forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )
    duration_days = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'})
    )

    class Meta:
        model = SubscriptionRenewal
        fields = [
            'plan',
            'duration_days',
            'amount_paid',
            'payment_method',
            'payment_reference',
            'notes',
        ]
        widgets = {
            'amount_paid': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'payment_method': forms.Select(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'payment_reference': forms.TextInput(attrs={'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
            'notes': forms.Textarea(attrs={'rows': 4, 'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm'}),
        }

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        self.school = school

        if school:
            self.fields['plan'].initial = school.subscription_plan
            plan = django_settings.SUBSCRIPTION_PLANS.get(school.subscription_plan, {})
            self.fields['duration_days'].initial = plan.get('duration_days', django_settings.FREE_TRIAL_DAYS)
            self.fields['amount_paid'].initial = plan.get('price', 0)
