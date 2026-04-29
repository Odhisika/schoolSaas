"""
Student Views - Complete CRUD operations
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from apps.accounts.decorators import role_required, school_admin_required
from apps.accounts.utils import create_user_with_default_password
from .models import Student
from .forms import StudentForm, StudentFilterForm
import csv


@login_required
@role_required(['school_admin', 'teacher'])
def student_list(request, school_code=None):
    """List all students with filtering and pagination"""
    school = request.tenant
    
    # Get all students for this school
    students = Student.objects.filter(school=school).select_related(
        'current_class',
        'current_class__division',
        'current_class__grade_level',
        'user',
    )
    
    # Filter by teacher's division if applicable
    if request.user.is_teacher_role():
        from apps.teachers.models import Teacher
        try:
            teacher = Teacher.objects.get(user=request.user, school=school)
            if teacher.division:
                students = students.filter(current_class__division=teacher.division)
        except Teacher.DoesNotExist:
            students = Student.objects.none()
    
    # Apply filters
    filter_form = StudentFilterForm(request.GET, school=school)
    
    if filter_form.is_valid():
        search = filter_form.cleaned_data.get('search')
        division_filter = filter_form.cleaned_data.get('division_filter')
        grade_filter = filter_form.cleaned_data.get('grade_filter')
        class_filter = filter_form.cleaned_data.get('class_filter')
        gender = filter_form.cleaned_data.get('gender')
        status = filter_form.cleaned_data.get('status')
        
        if search:
            students = students.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(student_id__icontains=search) |
                Q(parent_name__icontains=search)
            )
        
        if division_filter:
            students = students.filter(current_class__division=division_filter)

        if grade_filter:
            students = students.filter(current_class__grade_level=grade_filter)

        if class_filter:
            students = students.filter(current_class=class_filter)
        
        if gender:
            students = students.filter(gender=gender)
        
        if status:
            students = students.filter(status=status)
    
    # Pagination
    paginator = Paginator(students, 20)  # 20 students per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_students = Student.objects.filter(school=school, status='active').count()
    male_count = Student.objects.filter(school=school, status='active', gender='male').count()
    female_count = Student.objects.filter(school=school, status='active', gender='female').count()
    
    context = {
        'title': 'Students',
        'students': page_obj,
        'filter_form': filter_form,
        'total_students': total_students,
        'male_count': male_count,
        'female_count': female_count,
    }
    
    return render(request, 'students/student_list.html', context)


@login_required
@school_admin_required
def student_create(request, school_code=None):
    """Create a new student"""
    school = request.tenant
    
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, school=school)
        
        if form.is_valid():
            student = form.save(commit=False)
            student.school = school
            student.save()
            
            # Create student user account if email is provided
            if student.email:
                user, created, default_password = create_user_with_default_password(
                    email=student.email,
                    first_name=student.first_name,
                    last_name=student.last_name,
                    role='student',
                    school=school
                )
                
                # Link user to student
                student.user = user
                student.save(update_fields=['user'])
                
                if created:
                    messages.success(request, f'Student {student.get_full_name()} added! Login: {user.email} | Password: {default_password}')
                else:
                    messages.success(request, f'Student {student.get_full_name()} added and linked to existing account!')
            
            # Create parent user account if parent_email is provided
            if student.parent_email:
                parent_user, parent_created, parent_password = create_user_with_default_password(
                    email=student.parent_email,
                    first_name=student.parent_name.split()[0] if student.parent_name else 'Parent',
                    last_name=' '.join(student.parent_name.split()[1:]) if student.parent_name and len(student.parent_name.split()) > 1 else '',
                    role='parent',
                    school=school
                )
                
                if parent_created:
                    messages.info(request, f'Parent account created! Login: {parent_user.email} | Password: {parent_password}')
            
            if not student.email and not student.parent_email:
                messages.success(request, f'Student {student.get_full_name()} added successfully!')
            
            return redirect('students:detail', school_code=school_code, student_id=student.id)
    else:
        form = StudentForm(school=school)
    
    context = {
        'title': 'Add New Student',
        'form': form,
    }
    
    return render(request, 'students/student_form.html', context)


@login_required
@role_required(['school_admin', 'teacher'])
def student_detail(request, school_code=None, student_id=None):
    """View student details"""
    school = request.tenant
    student = get_object_or_404(Student, id=student_id, school=school)
    
    context = {
        'title': f'Student: {student.get_full_name()}',
        'student': student,
    }
    
    return render(request, 'students/student_detail.html', context)


@login_required
@school_admin_required
def student_edit(request, school_code=None, student_id=None):
    """Edit student information"""
    school = request.tenant
    student = get_object_or_404(Student, id=student_id, school=school)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student, school=school)
        
        if form.is_valid():
            form.save()
            messages.success(request, f'Student {student.get_full_name()} updated successfully!')
            return redirect('students:detail', school_code=school_code, student_id=student.id)
    else:
        form = StudentForm(instance=student, school=school)
    
    context = {
        'title': f'Edit Student: {student.get_full_name()}',
        'form': form,
        'student': student,
    }
    
    return render(request, 'students/student_form.html', context)


@login_required
@school_admin_required
def student_delete(request, school_code=None, student_id=None):
    """Delete a student"""
    school = request.tenant
    student = get_object_or_404(Student, id=student_id, school=school)
    
    if request.method == 'POST':
        student_name = student.get_full_name()
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('students:list', school_code=school_code)
    
    context = {
        'title': 'Delete Student',
        'student': student,
    }
    
    return render(request, 'students/student_confirm_delete.html', context)


@login_required
@school_admin_required
def student_create_user(request, school_code=None, student_id=None):
    """Create user account for student"""
    school = request.tenant
    student = get_object_or_404(Student, id=student_id, school=school)
    
    if student.user:
        messages.warning(request, 'Student already has a user account!')
        return redirect('students:detail', school_code=school_code, student_id=student.id)
    
    if request.method == 'POST':
        password = request.POST.get('password')
        user = student.create_user_account(password=password)
        
        messages.success(request, f'User account created! Email: {user.email}')
        return redirect('students:detail', school_code=school_code, student_id=student.id)
    
    context = {
        'title': 'Create User Account',
        'student': student,
    }
    
    return render(request, 'students/student_create_user.html', context)


@login_required
@school_admin_required
def student_export_csv(request, school_code=None):
    """Export students to CSV"""
    school = request.tenant
    students = Student.objects.filter(school=school).select_related(
        'current_class',
        'current_class__division',
        'current_class__grade_level',
    )
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="students_{school.code}.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Student ID', 'First Name', 'Middle Name', 'Last Name',
        'Date of Birth', 'Gender', 'Class', 'Phone', 'Email',
        'Parent Name', 'Parent Phone', 'Status'
    ])
    
    for student in students:
        writer.writerow([
            student.student_id,
            student.first_name,
            student.middle_name,
            student.last_name,
            student.date_of_birth,
            student.gender,
            student.get_class_name(),
            student.phone,
            student.email,
            student.parent_name,
            student.parent_phone,
            student.status,
        ])
    
    return response
