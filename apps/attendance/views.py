"""
Attendance Views - Professional UI
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from apps.accounts.decorators import role_required
from apps.classes.models import Class
from apps.students.models import Student
from .models import Attendance, AttendanceSummary


@login_required
@role_required(['school_admin', 'teacher'])
def mark_attendance(request, school_code=None):
    """Mark attendance for a class"""
    school = request.tenant
    
    # Get classes filtered by teacher's division if applicable
    from apps.teachers.models import Teacher
    classes = Teacher.get_classes_for_user(request.user, school)
    
    selected_class = None
    selected_date = timezone.now().date()
    students = []
    attendance_records = {}
    
    if request.method == 'GET':
        class_id = request.GET.get('class_id')
        date_str = request.GET.get('date')
        
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                selected_date = timezone.now().date()
        
        if class_id:
            selected_class = get_object_or_404(Class, id=class_id, school=school)
            students = Student.objects.filter(
                school=school,
                current_class=selected_class,
                status='active'
            ).order_by('first_name', 'last_name')
            
            # Get existing attendance records for this date
            existing_records = Attendance.objects.filter(
                school=school,
                class_attended=selected_class,
                date=selected_date
            )
            
            # Create a dictionary mapping student IDs to attendance status
            attendance_dict = {
                record.student_id: record.status 
                for record in existing_records
            }
            
            # Add attendance status to each student object
            students_with_attendance = []
            for student in students:
                student.attendance_status = attendance_dict.get(student.id, None)
                students_with_attendance.append(student)
            
            students = students_with_attendance
    
    if request.method == 'POST':
        class_id = request.POST.get('class_id')
        date_str = request.POST.get('date')
        
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                selected_date = timezone.now().date()
        
        selected_class = get_object_or_404(Class, id=class_id, school=school)
        
        # Get teacher if user is teacher
        teacher = None
        if request.user.is_teacher_role():
            from apps.teachers.models import Teacher
            try:
                teacher = Teacher.objects.get(user=request.user, school=school)
            except Teacher.DoesNotExist:
                pass
        
        # Process attendance
        students = Student.objects.filter(
            school=school,
            current_class=selected_class,
            status='active'
        )
        
        count = 0
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status in ['present', 'absent', 'late', 'excused']:
                # Update or create attendance record
                Attendance.objects.update_or_create(
                    school=school,
                    student=student,
                    date=selected_date,
                    defaults={
                        'class_attended': selected_class,
                        'status': status,
                        'marked_by': teacher
                    }
                )
                count += 1
        
        messages.success(request, f'Attendance marked for {count} students.')
        return redirect(f'/{ school.code}/attendance/mark/?class_id={class_id}&date={date_str}')
    
    context = {
        'title': 'Mark Attendance',
        'classes': classes,
        'selected_class': selected_class,
        'selected_date': selected_date,
        'students': students,
    }
    
    return render(request, 'attendance/mark_attendance.html', context)


@login_required
@role_required(['school_admin', 'teacher'])
def attendance_report(request, school_code=None):
    """View attendance reports"""
    school = request.tenant
    
    # Get filter parameters
    class_id = request.GET.get('class_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Get classes filtered by teacher's division if applicable
    from apps.teachers.models import Teacher
    classes = Teacher.get_classes_for_user(request.user, school)
    
    selected_class = None
    attendance_data = []
    summary = {
        'present': 0,
        'absent': 0,
        'late': 0,
        'excused': 0,
        'total_records': 0,
        'attendance_rate': 0,
    }

    if class_id:
        selected_class = get_object_or_404(Class, id=class_id, school=school)
        
        # Default date range (last 30 days)
        if not start_date:
            start_date = (timezone.now().date() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = timezone.now().date().strftime('%Y-%m-%d')
        
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
        except ValueError:
            start = timezone.now().date() - timedelta(days=30)
            start_date = start.strftime('%Y-%m-%d')

        try:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            end = timezone.now().date()
            end_date = end.strftime('%Y-%m-%d')
        
        # Get students
        students = Student.objects.filter(
            school=school,
            current_class=selected_class,
            status='active'
        ).order_by('first_name', 'last_name')
        
        # Get attendance records
        for student in students:
            records = Attendance.objects.filter(
                school=school,
                student=student,
                date__gte=start,
                date__lte=end
            ).values('status').annotate(count=Count('status'))
            
            stats = {
                'student': student,
                'present': 0,
                'absent': 0,
                'late': 0,
                'excused': 0,
                'total': 0
            }
            
            for record in records:
                stats[record['status']] = record['count']
                stats['total'] += record['count']
            
            if stats['total'] > 0:
                stats['percentage'] = (stats['present'] / stats['total']) * 100
            else:
                stats['percentage'] = 0

            attendance_data.append(stats)

        class_records = Attendance.objects.filter(
            school=school,
            class_attended=selected_class,
            date__gte=start,
            date__lte=end
        ).values('status').annotate(count=Count('status'))

        for record in class_records:
            summary[record['status']] = record['count']
            summary['total_records'] += record['count']

        if summary['total_records'] > 0:
            summary['attendance_rate'] = round((summary['present'] / summary['total_records']) * 100, 1)

    context = {
        'title': 'Attendance Report',
        'classes': classes,
        'selected_class': selected_class,
        'start_date': start_date,
        'end_date': end_date,
        'attendance_data': attendance_data,
        'summary': summary,
    }
    
    return render(request, 'attendance/attendance_report.html', context)
