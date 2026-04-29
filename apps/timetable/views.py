"""
Timetable Views
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q

from apps.accounts.decorators import role_required, school_admin_required
from apps.classes.models import Class
from apps.subjects.models import Subject
from apps.teachers.models import Teacher

from .forms import (
    TimetableEntryForm,
    TimeSlotForm,
    TimetableTemplateForm,
    TimetableTemplateEntryForm,
)
from .models import TimetableEntry, TimeSlot, TimetableTemplate, TimetableTemplateEntry


# ==============
# MANUAL TIMETABLE VIEWS
# ==============

@login_required
@role_required(['school_admin', 'teacher'])
def timetable_overview(request, school_code=None):
    """View timetable for a class"""
    school = request.tenant
    selected_class_id = request.GET.get('class_id')
    selected_class = None
    
    classes = Class.objects.filter(school=school, is_active=True).select_related('division', 'grade_level')
    
    # Filter by teacher's division if applicable
    if request.user.is_teacher_role():
        from apps.teachers.models import Teacher as TeacherModel
        try:
            teacher = TeacherModel.objects.get(user=request.user, school=school)
            if teacher.division:
                classes = classes.filter(division=teacher.division)
        except TeacherModel.DoesNotExist:
            classes = Class.objects.none()
    
    entries = TimetableEntry.objects.filter(school=school, is_active=True).select_related(
        'class_assigned', 'subject', 'teacher', 'time_slot'
    )
    
    if selected_class_id:
        selected_class = get_object_or_404(Class, id=selected_class_id, school=school)
        entries = entries.filter(class_assigned=selected_class)
    
    # Organize entries by day for display
    timetable_data = {}
    for day_value, day_name in TimeSlot.DAY_CHOICES:
        day_entries = entries.filter(day=day_value).order_by('period_number')
        if day_entries:
            timetable_data[day_value] = {
                'name': day_name,
                'entries': day_entries
            }
    
    context = {
        'title': 'Timetable',
        'classes': classes,
        'selected_class': selected_class,
        'timetable_data': timetable_data,
        'day_choices': TimeSlot.DAY_CHOICES,
    }
    return render(request, 'timetable/timetable_overview.html', context)


@login_required
@school_admin_required
def timetable_entry_create(request, school_code=None):
    """Create a timetable entry manually"""
    school = request.tenant
    selected_class_id = request.GET.get('class_id')
    selected_class = None
    
    if selected_class_id:
        selected_class = get_object_or_404(Class, id=selected_class_id, school=school)
    
    if request.method == 'POST':
        form = TimetableEntryForm(request.POST, school=school, selected_class=selected_class)
        
        if form.is_valid():
            entry = form.save(commit=False)
            entry.school = school
            entry.academic_year = school.academic_year
            entry.save()
            messages.success(request, 'Timetable entry created successfully!')
            return redirect('timetable:overview', school_code=school_code, class_id=selected_class.id if selected_class else None)
    else:
        initial = {}
        if selected_class:
            initial['class_assigned'] = selected_class
        form = TimetableEntryForm(school=school, selected_class=selected_class, initial=initial)
    
    context = {
        'title': 'Add Timetable Entry',
        'form': form,
        'selected_class': selected_class,
    }
    return render(request, 'timetable/timetable_entry_form.html', context)


@login_required
@school_admin_required
def timetable_entry_delete(request, school_code=None, entry_id=None):
    """Delete a timetable entry"""
    school = request.tenant
    entry = get_object_or_404(TimetableEntry, id=entry_id, school=school)
    
    if request.method == 'POST':
        class_id = entry.class_assigned_id
        entry.delete()
        messages.success(request, 'Timetable entry deleted successfully!')
        return redirect('timetable:overview', school_code=school_code, class_id=class_id)
    
    context = {
        'title': 'Delete Timetable Entry',
        'entry': entry,
    }
    return render(request, 'timetable/timetable_entry_confirm_delete.html', context)


# ==============
# TIME SLOT VIEWS
# ==============

@login_required
@school_admin_required
def timeslot_list(request, school_code=None):
    """List all time slots"""
    school = request.tenant
    timeslots = TimeSlot.objects.filter(school=school, is_active=True).order_by('day', 'period_number')
    
    context = {
        'title': 'Time Slots',
        'timeslots': timeslots,
        'day_choices': TimeSlot.DAY_CHOICES,
    }
    return render(request, 'timetable/timeslot_list.html', context)


@login_required
@school_admin_required
def timeslot_create(request, school_code=None):
    """Create a time slot"""
    school = request.tenant
    
    if request.method == 'POST':
        form = TimeSlotForm(request.POST, school=school)
        
        if form.is_valid():
            timeslot = form.save(commit=False)
            timeslot.school = school
            timeslot.save()
            messages.success(request, 'Time slot created successfully!')
            return redirect('timetable:timeslot_list', school_code=school_code)
    else:
        form = TimeSlotForm(school=school)
    
    context = {
        'title': 'Add Time Slot',
        'form': form,
    }
    return render(request, 'timetable/timeslot_form.html', context)


@login_required
@school_admin_required
def timeslot_delete(request, school_code=None, timeslot_id=None):
    """Delete a time slot"""
    school = request.tenant
    timeslot = get_object_or_404(TimeSlot, id=timeslot_id, school=school)
    
    if request.method == 'POST':
        timeslot.delete()
        messages.success(request, 'Time slot deleted successfully!')
        return redirect('timetable:timeslot_list', school_code=school_code)
    
    context = {
        'title': 'Delete Time Slot',
        'timeslot': timeslot,
    }
    return render(request, 'timetable/timeslot_confirm_delete.html', context)


# ==============
# TEMPLATE VIEWS (AUTO-GENERATE)
# ==============

@login_required
@school_admin_required
def template_list(request, school_code=None):
    """List all timetable templates"""
    school = request.tenant
    templates = TimetableTemplate.objects.filter(school=school, is_active=True).select_related('division', 'grade_level')
    
    context = {
        'title': 'Timetable Templates',
        'templates': templates,
    }
    return render(request, 'timetable/template_list.html', context)


@login_required
@school_admin_required
def template_create(request, school_code=None):
    """Create a timetable template"""
    school = request.tenant
    
    if request.method == 'POST':
        form = TimetableTemplateForm(request.POST, school=school)
        
        if form.is_valid():
            template = form.save(commit=False)
            template.school = school
            template.save()
            messages.success(request, 'Template created! Now add entries to define the timetable structure.')
            return redirect('timetable:template_edit', school_code=school_code, template_id=template.id)
    else:
        form = TimetableTemplateForm(school=school)
    
    context = {
        'title': 'Create Template',
        'form': form,
    }
    return render(request, 'timetable/template_form.html', context)


@login_required
@school_admin_required
def template_edit(request, school_code=None, template_id=None):
    """Edit a template and its entries"""
    school = request.tenant
    template = get_object_or_404(TimetableTemplate, id=template_id, school=school)
    entries = template.entries.all().order_by('day', 'period_number')
    
    # Get available subjects for this school
    from apps.subjects.models import Subject
    subjects = Subject.objects.filter(school=school, is_active=True)
    
    if request.method == 'POST':
        action = request.GET.get('action', '')
        
        if action == 'delete' and request.POST.get('entry_id'):
            # Delete an entry
            entry_id = request.POST.get('entry_id')
            entry = get_object_or_404(TimetableTemplateEntry, id=entry_id, template=template)
            entry.delete()
            messages.success(request, 'Entry deleted successfully!')
            return redirect('timetable:template_edit', school_code=school_code, template_id=template.id)
        
        else:
            # Add new entry
            subject_id = request.POST.get('subject_id')
            day = request.POST.get('day')
            period_number = request.POST.get('period_number')
            weekly_count = request.POST.get('weekly_count', 1)
            
            if subject_id and day and period_number:
                subject = get_object_or_404(Subject, id=subject_id, school=school)
                TimetableTemplateEntry.objects.create(
                    template=template,
                    subject=subject,
                    day=int(day),
                    period_number=int(period_number),
                    weekly_count=int(weekly_count)
                )
                messages.success(request, 'Entry added successfully!')
                return redirect('timetable:template_edit', school_code=school_code, template_id=template.id)
    
    context = {
        'title': f'Edit Template: {template.name}',
        'template': template,
        'entries': entries,
        'subjects': subjects,
        'day_choices': TimeSlot.DAY_CHOICES,
    }
    return render(request, 'timetable/template_edit.html', context)


@login_required
@school_admin_required
def template_generate_timetable(request, school_code=None, template_id=None):
    """Auto-generate timetable from template for a specific class"""
    school = request.tenant
    template = get_object_or_404(TimetableTemplate, id=template_id, school=school)
    
    classes = Class.objects.filter(school=school, is_active=True)
    if template.division:
        classes = classes.filter(division=template.division)
    if template.grade_level:
        classes = classes.filter(grade_level=template.grade_level)
    
    if request.method == 'POST':
        class_id = request.POST.get('class_id')
        term = request.POST.get('term', 'first_term')
        selected_class = get_object_or_404(Class, id=class_id, school=school)
        
        # Delete existing entries for this class/term/year
        TimetableEntry.objects.filter(
            school=school,
            class_assigned=selected_class,
            academic_year=school.academic_year,
            term=term
        ).delete()
        
        # Create entries from template
        for template_entry in template.entries.all():
            # Find teacher for this subject
            teacher = Teacher.objects.filter(
                school=school,
                division=selected_class.division,
                specialization__icontains=template_entry.subject.name
            ).first()
            
            TimetableEntry.objects.create(
                school=school,
                class_assigned=selected_class,
                subject=template_entry.subject,
                teacher=teacher,
                day=template_entry.day,
                period_number=template_entry.period_number,
                academic_year=school.academic_year,
                term=term,
                is_active=True
            )
        
        messages.success(request, f'Timetable generated for {selected_class.name}!')
        return redirect('timetable:overview', school_code=school_code, class_id=selected_class.id)
    
    context = {
        'title': f'Generate Timetable from Template',
        'template': template,
        'classes': classes,
    }
    return render(request, 'timetable/template_generate.html', context)
