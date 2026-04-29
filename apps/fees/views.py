from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import school_admin_required, account_required
from apps.students.models import Student

from .forms import FeeStructureForm, StudentPaymentForm
from .models import FeeStructure, StudentPayment


@login_required
@account_required
def fee_dashboard(request, school_code=None):
    """Accountant Dashboard - Main fees page"""
    school = request.tenant
    fee_structures = FeeStructure.objects.filter(school=school).select_related('class_assigned')
    payments = StudentPayment.objects.filter(school=school).select_related('student', 'fee_structure', 'recorded_by')[:10]
    students = Student.objects.filter(school=school, status='active')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create_structure':
            structure_form = FeeStructureForm(request.POST, school=school)
            payment_form = StudentPaymentForm(school=school)
            if structure_form.is_valid():
                fee_structure = structure_form.save(commit=False)
                fee_structure.school = school
                fee_structure.save()
                messages.success(request, f'Fee structure "{fee_structure.name}" created.')
                return redirect('fees:index', school_code=school.code)
        elif action == 'record_payment':
            structure_form = FeeStructureForm(school=school)
            payment_form = StudentPaymentForm(request.POST, school=school)
            if payment_form.is_valid():
                payment = payment_form.save(commit=False)
                payment.school = school
                payment.recorded_by = request.user
                payment.save()
                messages.success(request, f'Payment recorded for {payment.student.get_full_name()}.')
                return redirect('fees:index', school_code=school.code)
        else:
            structure_form = FeeStructureForm(school=school)
            payment_form = StudentPaymentForm(school=school)
    else:
        structure_form = FeeStructureForm(school=school, initial={'academic_year': school.academic_year})
        payment_form = StudentPaymentForm(school=school)

    total_expected = sum(structure.amount for structure in fee_structures)
    total_collected = StudentPayment.objects.filter(school=school).aggregate(total=Sum('amount_paid'))['total'] or 0
    outstanding = max(total_expected - total_collected, 0)

    context = {
        'title': 'Fees & Payments',
        'fee_structures': fee_structures,
        'payments': payments,
        'structure_form': structure_form,
        'payment_form': payment_form,
        'total_expected': total_expected,
        'total_collected': total_collected,
        'outstanding': outstanding,
        'student_count': students.count(),
    }
    return render(request, 'fees/fee_dashboard.html', context)


@login_required
@account_required
def fee_structure_delete(request, school_code=None, structure_id=None):
    school = request.tenant
    fee_structure = get_object_or_404(FeeStructure, id=structure_id, school=school)
    if request.method == 'POST':
        fee_structure.delete()
        messages.success(request, 'Fee structure deleted.')
    return redirect('fees:structure_list', school_code=school_code)


@login_required
@account_required
def payment_delete(request, school_code=None, payment_id=None):
    school = request.tenant
    payment = get_object_or_404(StudentPayment, id=payment_id, school=school)
    if request.method == 'POST':
        payment.delete()
        messages.success(request, 'Payment deleted.')
    return redirect('fees:payment_list', school_code=school_code)


@login_required
@account_required
def fee_structure_list(request, school_code=None):
    """List all fee structures"""
    school = request.tenant
    fee_structures = FeeStructure.objects.filter(school=school).select_related('class_assigned')
    
    context = {
        'title': 'Fee Structures',
        'fee_structures': fee_structures,
    }
    return render(request, 'fees/fee_structure_list.html', context)


@login_required
@account_required
def fee_structure_create(request, school_code=None):
    """Create a new fee structure"""
    school = request.tenant
    
    if request.method == 'POST':
        form = FeeStructureForm(request.POST, school=school)
        if form.is_valid():
            fee_structure = form.save(commit=False)
            fee_structure.school = school
            fee_structure.save()
            messages.success(request, f'Fee structure "{fee_structure.name}" created.')
            return redirect('fees:structure_list', school_code=school_code)
    else:
        form = FeeStructureForm(school=school, initial={'academic_year': school.academic_year})
    
    context = {
        'title': 'Create Fee Structure',
        'form': form,
    }
    return render(request, 'fees/fee_structure_form.html', context)


@login_required
@account_required
def payment_list(request, school_code=None):
    """List all payments"""
    school = request.tenant
    payments = StudentPayment.objects.filter(school=school).select_related(
        'student', 'fee_structure', 'recorded_by'
    ).order_by('-payment_date')
    
    context = {
        'title': 'Payment Records',
        'payments': payments,
    }
    return render(request, 'fees/payment_list.html', context)


@login_required
@account_required
def payment_create(request, school_code=None):
    """Record a new payment"""
    school = request.tenant
    
    if request.method == 'POST':
        form = StudentPaymentForm(request.POST, school=school)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.school = school
            payment.recorded_by = request.user
            payment.save()
            messages.success(request, f'Payment recorded for {payment.student.get_full_name()}.')
            return redirect('fees:payment_list', school_code=school_code)
    else:
        form = StudentPaymentForm(school=school)
    
    context = {
        'title': 'Record Payment',
        'form': form,
    }
    return render(request, 'fees/payment_form.html', context)


@login_required
@account_required
def fee_reports(request, school_code=None):
    """Financial reports"""
    school = request.tenant
    
    from django.db.models import Sum
    
    total_expected = FeeStructure.objects.filter(school=school).aggregate(total=Sum('amount'))['total'] or 0
    total_collected = StudentPayment.objects.filter(school=school).aggregate(total=Sum('amount_paid'))['total'] or 0
    total_payments = StudentPayment.objects.filter(school=school).count()
    
    # Calculate collection rate
    collection_rate = 0
    if total_expected > 0:
        collection_rate = (total_collected / total_expected) * 100
    
    # Payments by month
    from django.db.models.functions import TruncMonth
    monthly_payments = StudentPayment.objects.filter(
        school=school
    ).annotate(
        month=TruncMonth('payment_date')
    ).values('month').annotate(
        total=Sum('amount_paid')
    ).order_by('-month')[:12]
    
    context = {
        'title': 'Financial Reports',
        'total_expected': total_expected,
        'total_collected': total_collected,
        'outstanding': total_expected - total_collected,
        'total_payments': total_payments,
        'collection_rate': collection_rate,
        'monthly_payments': monthly_payments,
    }
    return render(request, 'fees/fee_reports.html', context)
