"""
Super Admin Views - system-wide management.
"""
import csv
from datetime import timedelta

from django.conf import settings as django_settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.decorators import super_admin_required
from apps.accounts.models import User
from apps.tenants.models import Tenant

from .forms import SchoolCreationForm, SchoolUpdateForm, SubscriptionRenewalForm, SystemConfigurationForm
from .models import SubscriptionRenewal, SystemConfiguration


SETTINGS_SECTIONS = ('general', 'communication', 'storage')


def get_school_queryset():
    return Tenant.objects.annotate(
        active_students=Count('students', filter=Q(students__status='active'), distinct=True),
        active_teachers=Count('teachers', filter=Q(teachers__is_active=True), distinct=True),
        school_admins=Count('users', filter=Q(users__role=User.SCHOOL_ADMIN), distinct=True),
        total_users=Count('users', distinct=True),
    ).order_by('-created_at')


def get_system_configuration():
    return SystemConfiguration.get_solo()


@super_admin_required
def schools_list(request):
    """List all schools in the system."""
    schools = get_school_queryset()

    status_filter = request.GET.get('status')
    if status_filter:
        if status_filter == 'expired':
            schools = schools.filter(subscription_end__lte=timezone.now())
        else:
            schools = schools.filter(status=status_filter, subscription_end__gt=timezone.now())

    search_query = request.GET.get('q')
    if search_query:
        schools = schools.filter(
            Q(name__icontains=search_query)
            | Q(code__icontains=search_query)
            | Q(email__icontains=search_query)
        )

    context = {
        'title': 'School Management',
        'schools': schools,
        'system_config': getattr(request, 'system_config', get_system_configuration()),
    }
    return render(request, 'super_admin/schools_list.html', context)


@super_admin_required
def school_create(request):
    """Register a new school and administrator."""
    system_config = getattr(request, 'system_config', get_system_configuration())

    if request.method == 'POST' and not system_config.allow_school_registrations:
        messages.error(request, 'School registration is currently disabled in system settings.')
        return redirect('super_admin:schools')

    if request.method == 'POST':
        form = SchoolCreationForm(request.POST)
        if form.is_valid():
            tenant = Tenant.objects.create(
                name=form.cleaned_data['school_name'],
                school_type=form.cleaned_data['school_type'],
                email=form.cleaned_data['school_email'],
                phone=form.cleaned_data['school_phone'],
                address=form.cleaned_data['school_address'],
                subscription_plan=form.cleaned_data['subscription_plan'],
            )

            plan = django_settings.SUBSCRIPTION_PLANS.get(tenant.subscription_plan, {})
            tenant.max_students = plan.get('max_students', tenant.max_students)
            tenant.max_teachers = plan.get('max_teachers', tenant.max_teachers)
            tenant.subscription_end = timezone.now() + timedelta(days=plan.get('duration_days', django_settings.FREE_TRIAL_DAYS))
            if tenant.subscription_plan != 'trial':
                tenant.status = 'active'
            tenant.save()

            password = User.objects.make_random_password(length=12)
            user = User.objects.create_user(
                email=form.cleaned_data['admin_email'],
                password=password,
                first_name=form.cleaned_data['admin_first_name'],
                last_name=form.cleaned_data['admin_last_name'],
                role=User.SCHOOL_ADMIN,
                school=tenant,
            )

            context = {
                'title': 'School Registration Successful',
                'tenant': tenant,
                'user': user,
                'password': password,
            }
            return render(request, 'super_admin/school_create_success.html', context)
    else:
        form = SchoolCreationForm()

    context = {
        'title': 'Register New School',
        'form': form,
        'system_config': system_config,
    }
    return render(request, 'super_admin/school_create.html', context)


@super_admin_required
def school_edit(request, school_id):
    """Edit an existing school."""
    school = get_object_or_404(Tenant, pk=school_id)

    if request.method == 'POST':
        form = SchoolUpdateForm(request.POST, instance=school)
        if form.is_valid():
            updated_school = form.save(commit=False)
            if updated_school.subscription_plan != 'trial' and updated_school.status == 'trial':
                updated_school.status = 'active'

            updated_school.save()
            messages.success(request, f'{updated_school.name} was updated successfully.')
            return redirect('super_admin:schools')
    else:
        form = SchoolUpdateForm(instance=school)

    context = {
        'title': f'Edit {school.name}',
        'school': school,
        'form': form,
        'renewal_history': school.subscription_renewals.select_related('renewed_by')[:5],
    }
    return render(request, 'super_admin/school_edit.html', context)


@super_admin_required
def school_renew(request, school_id):
    """Renew a school subscription manually, including cash renewals."""
    school = get_object_or_404(Tenant, pk=school_id)

    if request.method == 'POST':
        form = SubscriptionRenewalForm(request.POST, school=school)
        if form.is_valid():
            renewal = form.save(commit=False)
            renewal.school = school
            renewal.renewed_by = request.user
            renewal.previous_end = school.subscription_end

            school.renew_subscription(
                days=form.cleaned_data['duration_days'],
                plan_name=form.cleaned_data['plan'],
            )
            school.refresh_from_db()

            renewal.plan = school.subscription_plan
            renewal.new_end = school.subscription_end
            renewal.save()

            messages.success(
                request,
                f'{school.name} renewed successfully until {timezone.localtime(school.subscription_end):%b %d, %Y %I:%M %p}.',
            )
            return redirect('super_admin:school_edit', school_id=school.id)
    else:
        form = SubscriptionRenewalForm(school=school)

    context = {
        'title': f'Renew {school.name}',
        'school': school,
        'form': form,
        'renewal_history': school.subscription_renewals.select_related('renewed_by')[:10],
    }
    return render(request, 'super_admin/school_renew.html', context)


@super_admin_required
def school_delete(request, school_id):
    """Delete a school and all related records."""
    school = get_object_or_404(get_school_queryset(), pk=school_id)

    if request.method == 'POST':
        school_name = school.name
        school.delete()
        messages.success(request, f'{school_name} and its related records were deleted.')
        return redirect('super_admin:schools')

    context = {
        'title': f'Delete {school.name}',
        'school': school,
    }
    return render(request, 'super_admin/school_confirm_delete.html', context)


@super_admin_required
def school_status_update(request, school_id):
    """Activate or suspend a school."""
    if request.method != 'POST':
        return redirect('super_admin:schools')

    school = get_object_or_404(Tenant, pk=school_id)
    action = request.POST.get('action')

    if action == 'activate':
        school.activate()
        messages.success(request, f'{school.name} is now active.')
    elif action == 'suspend':
        school.suspend()
        messages.warning(request, f'{school.name} has been suspended.')
    else:
        messages.error(request, 'Unknown school action.')

    return redirect(request.POST.get('next') or 'super_admin:schools')


@super_admin_required
def school_notify(request, school_id):
    """Send an expiry notification to school contacts."""
    if request.method != 'POST':
        return redirect('super_admin:dashboard')

    school = get_object_or_404(Tenant, pk=school_id)
    recipients = [school.email] + list(
        school.users.filter(role=User.SCHOOL_ADMIN).values_list('email', flat=True)
    )
    recipients = [email for email in dict.fromkeys(recipients) if email]

    if not recipients:
        messages.error(request, f'No email recipients were found for {school.name}.')
        return redirect(request.POST.get('next') or 'super_admin:dashboard')

    config = getattr(request, 'system_config', get_system_configuration())
    send_mail(
        subject=f'{school.name} subscription expires in {school.days_remaining()} day(s)',
        message=(
            f'{school.name} ({school.code}) has {school.days_remaining()} day(s) remaining on its '
            f'{school.get_subscription_plan_display()} subscription. '
            f'Current end date: {school.subscription_end:%Y-%m-%d %H:%M}.'
        ),
        from_email=config.default_from_email,
        recipient_list=recipients,
        fail_silently=False,
    )
    messages.success(request, f'Expiry notification sent to {len(recipients)} recipient(s) for {school.name}.')
    return redirect(request.POST.get('next') or 'super_admin:dashboard')


def build_analytics_context():
    schools = get_school_queryset()
    total_schools = schools.count()
    active_schools = schools.filter(status='active').count()
    trial_schools = schools.filter(status='trial').count()
    suspended_schools = schools.filter(status='suspended').count()
    total_users = User.objects.count()
    total_students = sum(school.active_students for school in schools)
    total_teachers = sum(school.active_teachers for school in schools)

    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    previous_month_end = month_start - timedelta(seconds=1)
    previous_month_start = previous_month_end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    new_schools_this_month = schools.filter(created_at__gte=month_start).count()
    new_schools_last_month = schools.filter(
        created_at__gte=previous_month_start,
        created_at__lte=previous_month_end,
    ).count()
    growth_rate = 100 if new_schools_last_month == 0 and new_schools_this_month else 0
    if new_schools_last_month:
        growth_rate = round(((new_schools_this_month - new_schools_last_month) / new_schools_last_month) * 100, 1)

    avg_students_per_school = round(total_students / total_schools, 1) if total_schools else 0
    retention_rate = round(((active_schools + trial_schools) / total_schools) * 100, 1) if total_schools else 0

    type_counts = list(
        schools.values('school_type').annotate(count=Count('id')).order_by('-count', 'school_type')
    )
    plan_counts = list(
        schools.values('subscription_plan').annotate(count=Count('id')).order_by('-count', 'subscription_plan')
    )

    revenue_breakdown = []
    estimated_monthly_revenue = 0
    for item in plan_counts:
        plan_config = django_settings.SUBSCRIPTION_PLANS.get(item['subscription_plan'], {})
        amount = plan_config.get('price', 0) * item['count']
        estimated_monthly_revenue += amount
        revenue_breakdown.append(
            {
                'plan': item['subscription_plan'],
                'label': plan_config.get('name', item['subscription_plan'].title()),
                'count': item['count'],
                'amount': amount,
            }
        )

    top_schools = sorted(
        list(schools),
        key=lambda school: (school.active_students + school.active_teachers, school.total_users),
        reverse=True,
    )[:5]

    return {
        'schools': schools,
        'total_schools': total_schools,
        'active_schools': active_schools,
        'trial_schools': trial_schools,
        'suspended_schools': suspended_schools,
        'total_users': total_users,
        'total_students': total_students,
        'total_teachers': total_teachers,
        'new_schools_this_month': new_schools_this_month,
        'growth_rate': growth_rate,
        'avg_students_per_school': avg_students_per_school,
        'retention_rate': retention_rate,
        'type_counts': type_counts,
        'plan_counts': plan_counts,
        'revenue_breakdown': revenue_breakdown,
        'estimated_monthly_revenue': estimated_monthly_revenue,
        'top_schools': top_schools,
        'generated_at': now,
    }


@super_admin_required
def analytics(request):
    """System-wide analytics with export support."""
    context = {
        'title': 'System Analytics',
        **build_analytics_context(),
    }
    return render(request, 'super_admin/analytics.html', context)


@super_admin_required
def analytics_export(request):
    """Export current analytics and school data as CSV."""
    context = build_analytics_context()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="system-analytics.csv"'

    writer = csv.writer(response)
    writer.writerow(['Metric', 'Value'])
    writer.writerow(['Generated At', timezone.localtime(context['generated_at']).strftime('%Y-%m-%d %H:%M:%S')])
    writer.writerow(['Total Schools', context['total_schools']])
    writer.writerow(['Active Schools', context['active_schools']])
    writer.writerow(['Trial Schools', context['trial_schools']])
    writer.writerow(['Suspended Schools', context['suspended_schools']])
    writer.writerow(['Total Users', context['total_users']])
    writer.writerow(['Total Students', context['total_students']])
    writer.writerow(['Total Teachers', context['total_teachers']])
    writer.writerow(['New Schools This Month', context['new_schools_this_month']])
    writer.writerow(['Growth Rate (%)', context['growth_rate']])
    writer.writerow(['Average Students Per School', context['avg_students_per_school']])
    writer.writerow(['Retention Rate (%)', context['retention_rate']])
    writer.writerow(['Estimated Monthly Revenue (GHS)', context['estimated_monthly_revenue']])
    writer.writerow([])
    writer.writerow(
        [
            'School Code',
            'School Name',
            'Plan',
            'Status',
            'Students',
            'Teachers',
            'Users',
            'Subscription End',
        ]
    )

    for school in context['schools']:
        writer.writerow(
            [
                school.code,
                school.name,
                school.get_subscription_plan_display(),
                school.get_status_display(),
                school.active_students,
                school.active_teachers,
                school.total_users,
                timezone.localtime(school.subscription_end).strftime('%Y-%m-%d %H:%M:%S'),
            ]
        )

    return response


@super_admin_required
def settings(request):
    """System-wide settings."""
    config = getattr(request, 'system_config', get_system_configuration())
    section = request.GET.get('section', 'general')
    if section not in SETTINGS_SECTIONS:
        section = 'general'

    if request.method == 'POST':
        section = request.POST.get('section', section)
        form = SystemConfigurationForm(request.POST, instance=config)
        if form.is_valid():
            config = form.save(commit=False)
            config.last_updated_by = request.user
            config.save()
            messages.success(request, 'System settings were updated successfully.')
            return redirect(f"{request.path}?section={section}")
    else:
        form = SystemConfigurationForm(instance=config)

    context = {
        'title': 'System Settings',
        'settings_form': form,
        'system_config': config,
        'active_section': section,
    }
    return render(request, 'super_admin/settings.html', context)


@super_admin_required
def settings_toggle_maintenance(request):
    """Toggle maintenance mode on or off."""
    if request.method != 'POST':
        return redirect('super_admin:settings')

    config = get_system_configuration()
    config.maintenance_mode = not config.maintenance_mode
    config.last_updated_by = request.user
    config.save()

    state = 'enabled' if config.maintenance_mode else 'disabled'
    messages.success(request, f'Maintenance mode {state}.')
    return redirect('super_admin:settings')
