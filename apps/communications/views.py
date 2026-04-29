from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import school_admin_required
from apps.students.models import Student
from apps.teachers.models import Teacher

from .forms import AnnouncementForm
from .models import Announcement


def get_recipient_count(announcement, school):
    if announcement.audience == 'students':
        return Student.objects.filter(school=school, status='active').count()
    if announcement.audience == 'teachers':
        return Teacher.objects.filter(school=school, is_active=True).count()
    if announcement.audience == 'class' and announcement.class_assigned:
        return announcement.class_assigned.students.filter(status='active').count()
    return school.users.count()


@login_required
@school_admin_required
def communication_center(request, school_code=None):
    school = request.tenant
    announcements = Announcement.objects.filter(school=school).select_related('class_assigned', 'created_by')

    if request.method == 'POST':
        form = AnnouncementForm(request.POST, school=school)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.school = school
            announcement.created_by = request.user
            if announcement.audience != 'class':
                announcement.class_assigned = None
            announcement.save()
            messages.success(request, 'Announcement created successfully.')
            return redirect('communications:index', school_code=school.code)
    else:
        form = AnnouncementForm(school=school)

    announcement_rows = []
    for announcement in announcements:
        announcement.recipient_count = get_recipient_count(announcement, school)
        announcement_rows.append(announcement)

    context = {
        'title': 'Communications',
        'form': form,
        'announcements': announcement_rows,
    }
    return render(request, 'communications/communication_center.html', context)


@login_required
@school_admin_required
def announcement_delete(request, school_code=None, announcement_id=None):
    school = request.tenant
    announcement = get_object_or_404(Announcement, id=announcement_id, school=school)
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, 'Announcement deleted.')
    return redirect('communications:index', school_code=school.code)
