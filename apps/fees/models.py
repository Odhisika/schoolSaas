from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.classes.models import Class
from apps.students.models import Student
from apps.tenants.models import Tenant


class FeeStructure(models.Model):
    """School fee setup for a class, term, and academic year."""

    TERM_CHOICES = [
        ('first_term', 'First Term'),
        ('second_term', 'Second Term'),
        ('third_term', 'Third Term'),
    ]

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='fee_structures')
    name = models.CharField(max_length=120)
    class_assigned = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='fee_structures',
        null=True,
        blank=True,
    )
    academic_year = models.CharField(max_length=20)
    term = models.CharField(max_length=20, choices=TERM_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'fee_structures'
        ordering = ['-academic_year', 'term', 'name']

    def __str__(self):
        return f"{self.name} - {self.school.name}"

    def get_total_paid(self):
        return sum(payment.amount_paid for payment in self.payments.all())

    def get_balance(self):
        return max(self.amount - self.get_total_paid(), 0)


class StudentPayment(models.Model):
    """Recorded fee payments for students, including offline payments."""

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('mobile_money', 'Mobile Money'),
        ('bank_transfer', 'Bank Transfer'),
        ('card', 'Card'),
        ('other', 'Other'),
    ]

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='student_payments')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    fee_structure = models.ForeignKey(
        FeeStructure,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
    )
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash')
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recorded_payments',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'student_payments'
        ordering = ['-payment_date', '-created_at']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.amount_paid}"
