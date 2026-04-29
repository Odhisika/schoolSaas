"""
Teacher and Staff Views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponse
from apps.accounts.decorators import school_admin_required
from apps.accounts.utils import create_user_with_default_password
from .models import Teacher, Staff
from .forms import TeacherForm, TeacherFilterForm, StaffForm, StaffFilterForm
import csv


@login_required
@school_admin_required
def teacher_list(request, school_code=None):
    """List all teachers"""
    school = request.tenant
    
    teachers = Teacher.objects.filter(school=school).select_related('user')
    
    filter_form = TeacherFilterForm(request.GET)
    
    if filter_form.is_valid():
        search = filter_form.cleaned_data.get('search')
        gender = filter_form.cleaned_data.get('gender')
        is_active = filter_form.cleaned_data.get('is_active')
        
        if search:
            teachers = teachers.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(staff_id__icontains=search) |
                Q(email__icontains=search)
            )
        
        if gender:
            teachers = teachers.filter(gender=gender)
        
        if is_active:
            teachers = teachers.filter(is_active=(is_active == 'true'))
    
    paginator = Paginator(teachers, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    male_count = Teacher.objects.filter(school=school, is_active=True, gender='male').count()
    female_count = Teacher.objects.filter(school=school, is_active=True, gender='female').count()
    
    context = {
        'title': 'Teachers',
        'teachers': page_obj,
        'filter_form': filter_form,
        'total_teachers': total_teachers,
        'male_count': male_count,
        'female_count': female_count,
    }
    
    return render(request, 'teachers/teacher_list.html', context)


@login_required
@school_admin_required
def teacher_create(request, school_code=None):
    """Create a new teacher"""
    school = request.tenant
    
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES, school=school)
        
        if form.is_valid():
            teacher = form.save(commit=False)
            teacher.school = school
            teacher.save()
            
            # Create user account if email is provided
            if teacher.email:
                user, created, default_password = create_user_with_default_password(
                    email=teacher.email,
                    first_name=teacher.first_name,
                    last_name=teacher.last_name,
                    role='teacher',
                    school=school
                )
                
                # Link user to teacher
                teacher.user = user
                teacher.save(update_fields=['user'])
                
                if created:
                    messages.success(request, f'Teacher {teacher.get_full_name()} added! Login: {user.email} | Password: {default_password}')
                else:
                    messages.success(request, f'Teacher {teacher.get_full_name()} added and linked to existing account!')
            else:
                messages.success(request, f'Teacher {teacher.get_full_name()} added successfully!')
            
            return redirect('teachers:detail', school_code=school_code, teacher_id=teacher.id)
    else:
        form = TeacherForm(school=school)
    
    context = {
        'title': 'Add New Teacher',
        'form': form,
    }
    
    return render(request, 'teachers/teacher_form.html', context)


@login_required
@school_admin_required
def teacher_detail(request, school_code=None, teacher_id=None):
    """View teacher details"""
    school = request.tenant
    teacher = get_object_or_404(Teacher, id=teacher_id, school=school)
    subject_assignments = teacher.subject_assignments.select_related(
        'offering__subject',
        'offering__grade_level',
        'class_assigned',
    ).order_by('academic_year', 'term', 'class_assigned__name')
    
    context = {
        'title': f'Teacher: {teacher.get_full_name()}',
        'teacher': teacher,
        'subject_assignments': subject_assignments,
    }
    
    return render(request, 'teachers/teacher_detail.html', context)


@login_required
@school_admin_required
def teacher_edit(request, school_code=None, teacher_id=None):
    """Edit teacher information"""
    school = request.tenant
    teacher = get_object_or_404(Teacher, id=teacher_id, school=school)
    
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES, instance=teacher, school=school)
        
        if form.is_valid():
            form.save()
            messages.success(request, f'Teacher {teacher.get_full_name()} updated successfully!')
            return redirect('teachers:detail', school_code=school_code, teacher_id=teacher.id)
    else:
        form = TeacherForm(instance=teacher, school=school)
    
    context = {
        'title': f'Edit Teacher: {teacher.get_full_name()}',
        'form': form,
        'teacher': teacher,
    }
    
    return render(request, 'teachers/teacher_form.html', context)


@login_required
@school_admin_required
def teacher_delete(request, school_code=None, teacher_id=None):
    """Delete a teacher"""
    school = request.tenant
    teacher = get_object_or_404(Teacher, id=teacher_id, school=school)
    
    if request.method == 'POST':
        teacher_name = teacher.get_full_name()
        teacher.delete()
        messages.success(request, f'Teacher {teacher_name} deleted successfully!')
        return redirect('teachers:list', school_code=school_code)
    
    context = {
        'title': 'Delete Teacher',
        'teacher': teacher,
    }
    
    return render(request, 'teachers/teacher_confirm_delete.html', context)


@login_required
@school_admin_required
def teacher_export_csv(request, school_code=None):
    """Export teachers to CSV"""
    school = request.tenant
    teachers = Teacher.objects.filter(school=school)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="teachers_{school.code}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Staff ID', 'First Name', 'Middle Name', 'Last Name',
        'Gender', 'Phone', 'Email', 'Specialization',
        'Qualifications', 'GES Number', 'Status'
    ])
    
    for teacher in teachers:
        writer.writerow([
            teacher.staff_id,
            teacher.first_name,
            teacher.middle_name,
            teacher.last_name,
            teacher.gender,
            teacher.phone,
            teacher.email,
            teacher.specialization,
            teacher.qualifications,
            teacher.ges_number,
            'Active' if teacher.is_active else 'Inactive',
        ])
    
    return response


# Staff Views (Non-Teaching Staff)

@login_required
@school_admin_required
def staff_list(request, school_code=None):
    """List all non-teaching staff"""
    school = request.tenant
    
    staff_members = Staff.objects.filter(school=school).select_related('user')
    
    filter_form = StaffFilterForm(request.GET)
    
    if filter_form.is_valid():
        search = filter_form.cleaned_data.get('search')
        staff_type = filter_form.cleaned_data.get('staff_type')
        gender = filter_form.cleaned_data.get('gender')
        is_active = filter_form.cleaned_data.get('is_active')
        
        if search:
            staff_members = staff_members.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(staff_id__icontains=search) |
                Q(email__icontains=search) |
                Q(position_title__icontains=search)
            )
        
        if staff_type:
            staff_members = staff_members.filter(staff_type=staff_type)
        
        if gender:
            staff_members = staff_members.filter(gender=gender)
        
        if is_active:
            staff_members = staff_members.filter(is_active=(is_active == 'true'))
    
    paginator = Paginator(staff_members, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    total_staff = Staff.objects.filter(school=school, is_active=True).count()
    account_staff = Staff.objects.filter(school=school, is_active=True, staff_type='account').count()
    
    context = {
        'title': 'Non-Teaching Staff',
        'staff_members': page_obj,
        'filter_form': filter_form,
        'total_staff': total_staff,
        'account_staff': account_staff,
    }
    
    return render(request, 'teachers/staff_list.html', context)


@login_required
@school_admin_required
def staff_create(request, school_code=None):
    """Create a new staff member"""
    school = request.tenant
    
    if request.method == 'POST':
        form = StaffForm(request.POST, request.FILES)
        
        if form.is_valid():
            staff = form.save(commit=False)
            staff.school = school
            staff.save()
            
            # Create user account if email is provided
            if staff.email:
                # Determine role based on staff type
                role = 'account' if staff.staff_type == 'account' else 'school_admin'
                user, created, default_password = create_user_with_default_password(
                    email=staff.email,
                    first_name=staff.first_name,
                    last_name=staff.last_name,
                    role=role,
                    school=school
                )
                
                # Link user to staff
                staff.user = user
                staff.save(update_fields=['user'])
                
                if created:
                    messages.success(request, f'Staff member {staff.get_full_name()} added! Login: {user.email} | Password: {default_password}')
                else:
                    messages.success(request, f'Staff member {staff.get_full_name()} added and linked to existing account!')
            else:
                messages.success(request, f'Staff member {staff.get_full_name()} added successfully!')
            
            return redirect('teachers:staff_detail', school_code=school_code, staff_id=staff.id)
    else:
        form = StaffForm()
    
    context = {
        'title': 'Add New Staff Member',
        'form': form,
    }
    
    return render(request, 'teachers/staff_form.html', context)


@login_required
@school_admin_required
def staff_detail(request, school_code=None, staff_id=None):
    """View staff details"""
    school = request.tenant
    staff = get_object_or_404(Staff, id=staff_id, school=school)
    
    context = {
        'title': f'Staff: {staff.get_full_name()}',
        'staff': staff,
    }
    
    return render(request, 'teachers/staff_detail.html', context)


@login_required
@school_admin_required
def staff_edit(request, school_code=None, staff_id=None):
    """Edit staff information"""
    school = request.tenant
    staff = get_object_or_404(Staff, id=staff_id, school=school)
    
    if request.method == 'POST':
        form = StaffForm(request.POST, request.FILES, instance=staff)
        
        if form.is_valid():
            form.save()
            messages.success(request, f'Staff member {staff.get_full_name()} updated successfully!')
            return redirect('teachers:staff_detail', school_code=school_code, staff_id=staff.id)
    else:
        form = StaffForm(instance=staff)
    
    context = {
        'title': f'Edit Staff: {staff.get_full_name()}',
        'form': form,
        'staff': staff,
    }
    
    return render(request, 'teachers/staff_form.html', context)


@login_required
@school_admin_required
def staff_delete(request, school_code=None, staff_id=None):
    """Delete a staff member"""
    school = request.tenant
    staff = get_object_or_404(Staff, id=staff_id, school=school)
    
    if request.method == 'POST':
        staff_name = staff.get_full_name()
        staff.delete()
        messages.success(request, f'Staff member {staff_name} deleted successfully!')
        return redirect('teachers:staff_list', school_code=school_code)
    
    context = {
        'title': 'Delete Staff Member',
        'staff': staff,
    }
    
    return render(request, 'teachers/staff_confirm_delete.html', context)


@login_required
@school_admin_required
def staff_export_csv(request, school_code=None):
    """Export staff to CSV"""
    school = request.tenant
    staff_members = Staff.objects.filter(school=school)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="staff_{school.code}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Staff ID', 'First Name', 'Middle Name', 'Last Name',
        'Staff Type', 'Position Title', 'Gender', 'Phone', 'Email',
        'Qualifications', 'Status'
    ])
    
    for staff in staff_members:
        writer.writerow([
            staff.staff_id,
            staff.first_name,
            staff.middle_name,
            staff.last_name,
            staff.get_staff_type_display(),
            staff.position_title,
            staff.gender,
            staff.phone,
            staff.email,
            staff.qualifications,
            'Active' if staff.is_active else 'Inactive',
        ])
    
    return response
