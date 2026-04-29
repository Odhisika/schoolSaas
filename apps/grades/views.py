"""
Grades Views - Professional UI
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count, Max, Min
from apps.accounts.decorators import role_required
from apps.classes.models import Class
from apps.subjects.models import Subject
from apps.students.models import Student
from .models import Grade, TermResult


ALL_GRADE_COMPONENT_FIELDS = [
    'class_score',
    'exam_score',
    'assignment_score',
    'quiz_score',
    'project_score',
    'other_score',
]


@login_required
@role_required(['school_admin', 'teacher'])
def grade_entry(request, school_code=None):
    """Grade entry interface"""
    school = request.tenant
    
    # Get classes filtered by teacher's division if applicable
    from apps.teachers.models import Teacher
    classes = Teacher.get_classes_for_user(request.user, school)
    
    selected_class = None
    selected_subject = None
    selected_term = None
    selected_year = school.academic_year
    student_rows = []
    subjects = Subject.objects.none()
    grading_components = school.get_enabled_grading_components()
    
    if request.method == 'GET':
        class_id = request.GET.get('class_id')
        subject_id = request.GET.get('subject_id')
        term = request.GET.get('term', 'first_term')
        year = request.GET.get('year', school.academic_year)
        
        selected_term = term
        selected_year = year

        if class_id:
            selected_class = get_object_or_404(Class, id=class_id, school=school)
            subjects = Subject.objects.filter(
                curriculum_offerings__school=school,
                curriculum_offerings__grade_level=selected_class.grade_level,
                curriculum_offerings__academic_year=year,
                curriculum_offerings__is_active=True,
            ).distinct()
        
        if class_id and subject_id:
            selected_subject = get_object_or_404(Subject, id=subject_id, school=school)
            
            students = Student.objects.filter(
                school=school,
                current_class=selected_class,
                status='active'
            ).order_by('first_name', 'last_name')
            
            # Get existing grades
            existing_grades = Grade.objects.filter(
                school=school,
                subject=selected_subject,
                class_assigned=selected_class,
                academic_year=year,
                term=term
            )
            
            grades_dict = {grade.student_id: grade for grade in existing_grades}

            for student in students:
                grade = grades_dict.get(student.id)
                student_rows.append({
                    'student': student,
                    'component_values': [
                        {
                            'field': component['field'],
                            'label': component['label'],
                            'weight': component['weight'],
                            'value': getattr(grade, component['field']) if grade else '',
                        }
                        for component in grading_components
                    ],
                    'total': grade.total_score if grade else 0,
                    'grade': grade.grade if grade else '',
                    'remarks': grade.remarks if grade else '',
                })
    
    if request.method == 'POST':
        class_id = request.POST.get('class_id')
        subject_id = request.POST.get('subject_id')
        term = request.POST.get('term')
        year = request.POST.get('year')
        
        selected_class = get_object_or_404(Class, id=class_id, school=school)
        selected_subject = get_object_or_404(Subject, id=subject_id, school=school)
        selected_term = term
        selected_year = year
        subjects = Subject.objects.filter(
            curriculum_offerings__school=school,
            curriculum_offerings__grade_level=selected_class.grade_level,
            curriculum_offerings__academic_year=year,
            curriculum_offerings__is_active=True,
        ).distinct()
        
        students = Student.objects.filter(
            school=school,
            current_class=selected_class,
            status='active'
        )
        
        count = 0
        skipped = 0
        for student in students:
            remarks = request.POST.get(f'remarks_{student.id}', '')
            defaults = {field_name: 0 for field_name in ALL_GRADE_COMPONENT_FIELDS}
            defaults['remarks'] = remarks
            has_any_value = False
            is_valid_row = True

            for component in grading_components:
                raw_value = (request.POST.get(f"{component['field']}_{student.id}") or '').strip()
                if raw_value:
                    has_any_value = True
                try:
                    value = float(raw_value) if raw_value else 0
                except ValueError:
                    is_valid_row = False
                    break

                if value < 0 or value > component['weight']:
                    is_valid_row = False
                    break
                defaults[component['field']] = value

            if not has_any_value and not remarks.strip():
                continue

            if not is_valid_row:
                skipped += 1
                continue

            Grade.objects.update_or_create(
                school=school,
                student=student,
                subject=selected_subject,
                class_assigned=selected_class,
                academic_year=year,
                term=term,
                defaults=defaults,
            )
            count += 1
        
        # Calculate positions
        calculate_positions(school, selected_class, selected_subject, year, term)
        
        if skipped:
            messages.warning(request, f'Grades saved for {count} students. {skipped} row(s) were skipped because component values were invalid.')
        else:
            messages.success(request, f'Grades saved for {count} students.')
        return redirect(f'/{school.code}/grades/entry/?class_id={class_id}&subject_id={subject_id}&term={term}&year={year}')
    
    context = {
        'title': 'Grade Entry',
        'classes': classes,
        'subjects': subjects,
        'selected_class': selected_class,
        'selected_subject': selected_subject,
        'selected_term': selected_term,
        'selected_term_display': dict(Grade._meta.get_field('term').choices).get(selected_term, ''),
        'selected_year': selected_year,
        'student_rows': student_rows,
        'grading_components': grading_components,
        'grading_summary': school.get_grading_component_summary(),
        'grading_scale_display': school.get_grading_scale_display(),
        'pass_mark': school.pass_mark,
    }
    
    return render(request, 'grades/grade_entry.html', context)


def calculate_positions(school, class_assigned, subject, year, term):
    """Calculate positions for a subject"""
    grades = Grade.objects.filter(
        school=school,
        class_assigned=class_assigned,
        subject=subject,
        academic_year=year,
        term=term
    ).order_by('-total_score')
    
    position = 1
    for grade in grades:
        grade.position = position
        grade.save(update_fields=['position'])
        position += 1

@login_required
@role_required(['school_admin', 'teacher'])
def grade_overview(request, school_code=None):
    """Grade overview and statistics"""
    school = request.tenant
    
    class_id = request.GET.get('class_id')
    term = request.GET.get('term', 'first_term')
    year = request.GET.get('year', school.academic_year)
    
    # Get classes filtered by teacher's division if applicable
    from apps.teachers.models import Teacher
    classes = Teacher.get_classes_for_user(request.user, school)
    selected_class = None
    statistics = []
    overview_summary = {
        'subjects': 0,
        'students_graded': 0,
        'overall_average': 0,
        'best_score': 0,
        'lowest_score': 0,
    }

    if class_id:
        selected_class = get_object_or_404(Class, id=class_id, school=school)
        
        subjects = Subject.objects.filter(
            curriculum_offerings__school=school,
            curriculum_offerings__grade_level=selected_class.grade_level,
            curriculum_offerings__academic_year=year,
            curriculum_offerings__is_active=True,
        ).distinct()
        
        for subject in subjects:
            grades = Grade.objects.filter(
                school=school,
                class_assigned=selected_class,
                subject=subject,
                academic_year=year,
                term=term
            )
            
            if grades.exists():
                avg_score = grades.aggregate(Avg('total_score'))['total_score__avg']
                count = grades.count()
                passed = grades.filter(total_score__gte=school.pass_mark).count()
                failed = grades.filter(total_score__lt=school.pass_mark).count()
                
                statistics.append({
                    'subject': subject,
                    'count': count,
                    'average': round(avg_score, 2) if avg_score else 0,
                    'passed': passed,
                    'failed': failed,
                    'pass_rate': round((passed / count * 100), 1) if count > 0 else 0
                })

        all_grades = Grade.objects.filter(
            school=school,
            class_assigned=selected_class,
            academic_year=year,
            term=term
        )
        if all_grades.exists():
            aggregates = all_grades.aggregate(
                overall_average=Avg('total_score'),
                best_score=Max('total_score'),
                lowest_score=Min('total_score'),
            )
            overview_summary.update({
                'subjects': len(statistics),
                'students_graded': all_grades.values('student').distinct().count(),
                'overall_average': round(aggregates['overall_average'], 2) if aggregates['overall_average'] else 0,
                'best_score': round(aggregates['best_score'], 2) if aggregates['best_score'] else 0,
                'lowest_score': round(aggregates['lowest_score'], 2) if aggregates['lowest_score'] else 0,
            })

    context = {
        'title': 'Grade Overview',
        'classes': classes,
        'selected_class': selected_class,
        'selected_term': term,
        'selected_term_display': dict(Grade._meta.get_field('term').choices).get(term, ''),
        'selected_year': year,
        'statistics': statistics,
        'overview_summary': overview_summary,
        'grading_summary': school.get_grading_component_summary(),
        'pass_mark': school.pass_mark,
    }
    
    return render(request, 'grades/grade_overview.html', context)
