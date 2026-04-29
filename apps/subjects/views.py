from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import school_admin_required

from .forms import CurriculumSubjectOfferingForm, SubjectAssignmentForm, SubjectForm
from .models import CurriculumSubjectOffering, Subject, SubjectAssignment


@login_required
@school_admin_required
def subject_list(request, school_code=None):
    school = request.tenant
    subjects = Subject.objects.filter(school=school).prefetch_related('curriculum_offerings')
    offerings = CurriculumSubjectOffering.objects.filter(school=school).select_related(
        'division', 'grade_level', 'subject'
    )
    assignments = SubjectAssignment.objects.filter(
        class_assigned__school=school,
    ).select_related('offering__subject', 'offering__grade_level', 'class_assigned', 'teacher')

    division_id = request.GET.get('division_id')
    grade_level_id = request.GET.get('grade_level_id')
    academic_year = request.GET.get('academic_year') or school.academic_year

    if division_id:
        offerings = offerings.filter(division_id=division_id)
    if grade_level_id:
        offerings = offerings.filter(grade_level_id=grade_level_id)
        assignments = assignments.filter(offering__grade_level_id=grade_level_id)
    if academic_year:
        offerings = offerings.filter(academic_year=academic_year)
        assignments = assignments.filter(academic_year=academic_year)
    if division_id:
        assignments = assignments.filter(offering__division_id=division_id)

    assignments = assignments.order_by('class_assigned__name', 'term', 'offering__subject__name')

    context = {
        'title': 'Subjects',
        'subjects': subjects,
        'offerings': offerings,
        'assignments': assignments,
        'active_year': academic_year,
        'divisions': school.divisions.filter(is_active=True),
        'grade_levels': school.grade_levels.filter(is_active=True).select_related('division'),
    }
    return render(request, 'subjects/subject_list.html', context)


@login_required
@school_admin_required
def subject_create(request, school_code=None):
    school = request.tenant
    if request.method == 'POST':
        form = SubjectForm(request.POST, school=school)
        if form.is_valid():
            subject = form.save(commit=False)
            subject.school = school
            subject.save()
            messages.success(request, f'Subject {subject.name} created!')
            return redirect('subjects:list')
    else:
        form = SubjectForm(school=school, initial={'is_active': True})
    return render(request, 'subjects/subject_form.html', {'title': 'Add Subject', 'form': form})


@login_required
@school_admin_required
def subject_edit(request, school_code=None, subject_id=None):
    school = request.tenant
    subject = get_object_or_404(Subject, id=subject_id, school=school)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject, school=school)
        if form.is_valid():
            form.save()
            messages.success(request, f'Subject {subject.name} updated!')
            return redirect('subjects:list')
    else:
        form = SubjectForm(instance=subject, school=school)
    return render(request, 'subjects/subject_form.html', {'title': 'Edit Subject', 'form': form, 'subject': subject})


@login_required
@school_admin_required
def subject_delete(request, school_code=None, subject_id=None):
    school = request.tenant
    subject = get_object_or_404(Subject, id=subject_id, school=school)
    if request.method == 'POST':
        name = subject.name
        subject.delete()
        messages.success(request, f'Subject {name} deleted!')
        return redirect('subjects:list')
    return render(request, 'subjects/subject_confirm_delete.html', {'subject': subject})


@login_required
@school_admin_required
def offering_create(request, school_code=None):
    school = request.tenant
    if request.method == 'POST':
        form = CurriculumSubjectOfferingForm(request.POST, school=school)
        if form.is_valid():
            offering = form.save(commit=False)
            offering.school = school
            offering.save()
            messages.success(request, f'Curriculum offering for {offering.subject.name} created.')
            return redirect('subjects:list')
    else:
        form = CurriculumSubjectOfferingForm(school=school, initial={'academic_year': school.academic_year, 'is_active': True})
    return render(request, 'subjects/subject_offering_form.html', {'title': 'Add Curriculum Offering', 'form': form})


@login_required
@school_admin_required
def offering_edit(request, school_code=None, offering_id=None):
    school = request.tenant
    offering = get_object_or_404(CurriculumSubjectOffering, id=offering_id, school=school)
    if request.method == 'POST':
        form = CurriculumSubjectOfferingForm(request.POST, instance=offering, school=school)
        if form.is_valid():
            form.save()
            messages.success(request, f'Curriculum offering for {offering.subject.name} updated.')
            return redirect('subjects:list')
    else:
        form = CurriculumSubjectOfferingForm(instance=offering, school=school)
    return render(
        request,
        'subjects/subject_offering_form.html',
        {'title': 'Edit Curriculum Offering', 'form': form, 'offering': offering},
    )


@login_required
@school_admin_required
def offering_delete(request, school_code=None, offering_id=None):
    school = request.tenant
    offering = get_object_or_404(CurriculumSubjectOffering, id=offering_id, school=school)
    if request.method == 'POST':
        label = f'{offering.grade_level.name} - {offering.subject.name}'
        offering.delete()
        messages.success(request, f'Curriculum offering {label} deleted.')
        return redirect('subjects:list')
    return render(request, 'subjects/subject_offering_confirm_delete.html', {'offering': offering})


@login_required
@school_admin_required
def assignment_create(request, school_code=None):
    school = request.tenant
    if request.method == 'POST':
        form = SubjectAssignmentForm(request.POST, school=school)
        if form.is_valid():
            assignment = form.save()
            messages.success(
                request,
                f'{assignment.teacher.get_full_name()} assigned to {assignment.class_assigned.name} for {assignment.subject.name}.',
            )
            return redirect('subjects:list')
    else:
        form = SubjectAssignmentForm(school=school, initial={'academic_year': school.academic_year, 'is_active': True})
    return render(request, 'subjects/subject_assignment_form.html', {'title': 'Assign Teacher to Subject', 'form': form})


@login_required
@school_admin_required
def assignment_edit(request, school_code=None, assignment_id=None):
    school = request.tenant
    assignment = get_object_or_404(SubjectAssignment, id=assignment_id, class_assigned__school=school)
    if request.method == 'POST':
        form = SubjectAssignmentForm(request.POST, instance=assignment, school=school)
        if form.is_valid():
            assignment = form.save()
            messages.success(
                request,
                f'Teacher assignment for {assignment.class_assigned.name} and {assignment.subject.name} updated.',
            )
            return redirect('subjects:list')
    else:
        form = SubjectAssignmentForm(instance=assignment, school=school)
    return render(
        request,
        'subjects/subject_assignment_form.html',
        {'title': 'Edit Teacher Assignment', 'form': form, 'assignment': assignment},
    )


@login_required
@school_admin_required
def assignment_delete(request, school_code=None, assignment_id=None):
    school = request.tenant
    assignment = get_object_or_404(SubjectAssignment, id=assignment_id, class_assigned__school=school)
    if request.method == 'POST':
        label = f'{assignment.class_assigned.name} - {assignment.subject.name} - {assignment.teacher.get_full_name()}'
        assignment.delete()
        messages.success(request, f'Teacher assignment {label} deleted.')
        return redirect('subjects:list')
    return render(request, 'subjects/subject_assignment_confirm_delete.html', {'assignment': assignment})
