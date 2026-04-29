from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template.loader import render_to_string
from apps.accounts.decorators import role_required
from apps.students.models import Student
from apps.grades.models import Grade, TermResult
from apps.attendance.models import AttendanceSummary
from weasyprint import HTML
import io

@login_required
@role_required(['school_admin', 'teacher'])
def report_card_list(request, school_code=None):
    school = request.tenant
    term = request.GET.get('term', 'first_term')
    year = request.GET.get('year', school.academic_year)
    
    results = TermResult.objects.filter(
        school=school,
        academic_year=year,
        term=term
    ).select_related('student', 'class_assigned')
    
    context = {
        'title': 'Report Cards',
        'results': results,
        'term': term,
        'year': year,
    }
    return render(request, 'reportcards/report_card_list.html', context)

@login_required
@role_required(['school_admin', 'teacher'])
def generate_report_card(request, school_code=None, student_id=None):
    school = request.tenant
    student = get_object_or_404(Student, id=student_id, school=school)
    
    term = request.GET.get('term', 'first_term')
    year = request.GET.get('year', school.academic_year)
    
    # Get term result
    term_result = get_object_or_404(
        TermResult,
        school=school,
        student=student,
        academic_year=year,
        term=term
    )
    
    # Get all grades
    grades = Grade.objects.filter(
        school=school,
        student=student,
        academic_year=year,
        term=term
    ).select_related('subject').order_by('subject__name')
    
    context = {
        'school': school,
        'student': student,
        'term_result': term_result,
        'grades': grades,
        'term': term,
        'year': year,
        'grading_components': school.get_enabled_grading_components(),
        'grading_scale_display': school.get_grading_scale_display(),
    }
    
    # Generate HTML
    html_string = render_to_string('reportcards/report_card_pdf.html', context)
    
    # Convert to PDF
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf = html.write_pdf()
    
    # Return PDF response
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="report_card_{student.student_id}_{term}_{year}.pdf"'
    
    return response
