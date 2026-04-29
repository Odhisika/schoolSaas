from django.db import models
from django.utils import timezone


class SystemConfiguration(models.Model):
    """Singleton model for super-admin managed system settings."""

    app_name = models.CharField(max_length=120, default='Ghana School Manager')
    system_timezone = models.CharField(max_length=64, default='Africa/Accra')
    support_email = models.EmailField(default='support@schoolmanager.com')
    default_from_email = models.EmailField(default='noreply@schoolmanager.com')
    sms_sender_id = models.CharField(max_length=32, default='SchoolSMS')
    allow_school_registrations = models.BooleanField(default=True)
    maintenance_mode = models.BooleanField(default=False)
    maintenance_message = models.TextField(
        default='The system is temporarily unavailable while maintenance is in progress.'
    )
    backup_retention_days = models.PositiveIntegerField(default=30)
    storage_limit_mb = models.PositiveIntegerField(default=5120)
    last_updated_at = models.DateTimeField(auto_now=True)
    last_updated_by = models.ForeignKey(
        'accounts.User',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='updated_system_configurations',
    )

    class Meta:
        db_table = 'system_configurations'
        verbose_name = 'System Configuration'
        verbose_name_plural = 'System Configurations'

    def __str__(self):
        return self.app_name

    @classmethod
    def get_solo(cls):
        config, _ = cls.objects.get_or_create(pk=1)
        return config


class SubscriptionRenewal(models.Model):
    """Audit trail for manual subscription renewals handled by super admins."""

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('mobile_money', 'Mobile Money'),
        ('cheque', 'Cheque'),
        ('other', 'Other'),
    ]

    school = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='subscription_renewals',
    )
    renewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subscription_renewals_processed',
    )
    plan = models.CharField(max_length=20)
    duration_days = models.PositiveIntegerField()
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash')
    payment_reference = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)
    previous_end = models.DateTimeField()
    new_end = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'subscription_renewals'
        ordering = ['-created_at']
        verbose_name = 'Subscription Renewal'
        verbose_name_plural = 'Subscription Renewals'

    def __str__(self):
        return f"{self.school.name} renewal on {timezone.localtime(self.created_at):%Y-%m-%d}"
