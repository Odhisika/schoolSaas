"""
Dashboard Views - Role-based dashboards
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from apps.accounts.decorators import role_required, super_admin_required, school_admin_required, teacher_required, student_required, account_required

from .forms import SchoolSettingsForm


@login_required
def index(request, school_code=None):
    """Main dashboard - redirects based on user role"""
    
    if request.user.is_super_admin:
        return super_admin_dashboard(request)
    elif request.user.is_school_admin_role():
        return school_admin_dashboard(request, school_code=school_code)
    elif request.user.is_teacher_role():
        return teacher_dashboard(request, school_code=school_code)
    elif request.user.is_student_role():
        return student_dashboard(request, school_code=school_code)
    elif request.user.is_parent_role():
        return parent_dashboard(request, school_code=school_code)
    elif request.user.role == request.user.ACCOUNT:
        return account_dashboard(request, school_code=school_code)
    else:
        return render(request, 'dashboard/no_role.html')


@super_admin_required
def super_admin_dashboard(request):
    """Super Admin Dashboard"""
    from apps.tenants.models import Tenant
    from apps.accounts.models import User
    from apps.super_admin.models import SystemConfiguration
    
    # Get statistics
    total_schools = Tenant.objects.count()
    active_schools = Tenant.objects.filter(status='active').count()
    trial_schools = Tenant.objects.filter(status='trial').count()
    total_users = User.objects.count()
    
    # Recent schools
    recent_schools = Tenant.objects.annotate(
        total_users=Count('users', distinct=True)
    ).order_by('-created_at')[:5]
    
    # Schools expiring soon (within 7 days)
    expiring_soon = Tenant.objects.filter(
        subscription_end__lte=timezone.now() + timedelta(days=7),
        subscription_end__gte=timezone.now()
    ).order_by('subscription_end')

    system_config = getattr(request, 'system_config', SystemConfiguration.get_solo())

    context = {
        'title': 'Super Admin Dashboard',
        'total_schools': total_schools,
        'active_schools': active_schools,
        'trial_schools': trial_schools,
        'total_users': total_users,
        'recent_schools': recent_schools,
        'expiring_soon': expiring_soon,
        'generated_at': timezone.now(),
        'system_config': system_config,
    }
    
    return render(request, 'dashboard/super_admin.html', context)


@school_admin_required
def school_admin_dashboard(request, school_code=None):
    """School Admin Dashboard"""
    school = request.tenant
    
    # Import here to avoid circular imports
    try:
        from apps.students.models import Student
        total_students = Student.objects.filter(school=school, status='active').count()
        male_students = Student.objects.filter(school=school, status='active', gender='male').count()
        female_students = Student.objects.filter(school=school, status='active', gender='female').count()
        recent_students = Student.objects.filter(
            school=school,
            created_at__gte=timezone.now() - timedelta(days=7)
        ).order_by('-created_at')[:5]
    except:
        total_students = 0
        male_students = 0
        female_students = 0
        recent_students = []
    
    try:
        from apps.teachers.models import Teacher
        total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    except:
        total_teachers = 0
    
    context = {
        'title': 'School Dashboard',
        'total_students': total_students,
        'total_teachers': total_teachers,
        'male_students': male_students,
        'female_students': female_students,
        'recent_students': recent_students,
        'school': school,
    }
    
    return render(request, 'dashboard/school_admin.html', context)


@school_admin_required
def school_settings(request, school_code=None):
    """School-admin editable settings for branding and grading."""
    school = request.tenant

    if request.method == 'POST':
        form = SchoolSettingsForm(request.POST, request.FILES, instance=school)
        if form.is_valid():
            form.save()
            messages.success(request, 'School settings updated successfully.')
            return redirect('dashboard:settings', school_code=school.code)
    else:
        form = SchoolSettingsForm(instance=school)

    context = {
        'title': 'School Settings',
        'form': form,
        'school': school,
        'grading_components': school.get_grading_components(),
        'grading_scale_display': school.get_grading_scale_display(),
    }
    return render(request, 'dashboard/school_settings.html', context)


@teacher_required
def teacher_dashboard(request, school_code=None):
    """Teacher Dashboard"""
    school = request.tenant
    
    try:
        from apps.teachers.models import Teacher
        teacher = Teacher.objects.get(user=request.user, school=school)
    except:
        teacher = None
    
    context = {
        'title': 'Teacher Dashboard',
        'teacher': teacher,
        'school': school,
    }
    
    return render(request, 'dashboard/teacher.html', context)


@student_required
def student_dashboard(request, school_code=None):
    """Student Dashboard"""
    school = request.tenant
    
    try:
        from apps.students.models import Student
        student = Student.objects.get(user=request.user, school=school)
    except:
        student = None
    
    context = {
        'title': 'Student Dashboard',
        'student': student,
        'school': school,
    }
    
    return render(request, 'dashboard/student.html', context)


def parent_dashboard(request, school_code=None):
    """Parent Dashboard"""
    school = request.tenant
    
    context = {
        'title': 'Parent Dashboard',
        'school': school,
    }
    
    return render(request, 'dashboard/parent.html', context)


@account_required
def account_dashboard(request, school_code=None):
    """Account Portal Dashboard - Financial Management"""
    school = request.tenant
    
    try:
        from apps.fees.models import FeeStructure, Payment
        from django.db.models import Sum
        
        # Financial statistics
        total_fee_structures = FeeStructure.objects.filter(school=school).count()
        total_payments = Payment.objects.filter(school=school).count()
        total_revenue = Payment.objects.filter(
            school=school, 
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Recent payments
        recent_payments = Payment.objects.filter(school=school).order_by('-payment_date')[:10]
        
        # Pending payments
        pending_payments = Payment.objects.filter(
            school=school, 
            status='pending'
        ).count()
        
    except:
        total_fee_structures = 0
        total_payments = 0
        total_revenue = 0
        recent_payments = []
        pending_payments = 0
    
    context = {
        'title': 'Account Portal - Financial Management',
        'school': school,
        'total_fee_structures': total_fee_structures,
        'total_payments': total_payments,
        'total_revenue': total_revenue,
        'recent_payments': recent_payments,
        'pending_payments': pending_payments,
    }
    
    return render(request, 'dashboard/account.html', context)
