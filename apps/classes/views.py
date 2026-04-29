from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.accounts.decorators import school_admin_required
from .models import Class
from .forms import ClassForm

@login_required
@school_admin_required
def class_list(request, school_code=None):
    school = request.tenant
    classes = Class.objects.filter(school=school).select_related('division', 'grade_level', 'class_teacher')
    context = {'title': 'Classes', 'classes': classes}
    return render(request, 'classes/class_list.html', context)

@login_required
@school_admin_required
def class_create(request, school_code=None):
    school = request.tenant
    if request.method == 'POST':
        form = ClassForm(request.POST, school=school)
        if form.is_valid():
            class_obj = form.save(commit=False)
            class_obj.school = school
            class_obj.save()
            messages.success(request, f'Class {class_obj.name} created successfully!')
            return redirect('classes:list', school_code=school.code)
    else:
        form = ClassForm(school=school)
    return render(request, 'classes/class_form.html', {'title': 'Add Class', 'form': form})

@login_required
@school_admin_required
def class_edit(request, school_code=None, class_id=None):
    school = request.tenant
    class_obj = get_object_or_404(Class, id=class_id, school=school)
    if request.method == 'POST':
        form = ClassForm(request.POST, instance=class_obj, school=school)
        if form.is_valid():
            form.save()
            messages.success(request, f'Class {class_obj.name} updated successfully!')
            return redirect('classes:list', school_code=school.code)
    else:
        form = ClassForm(instance=class_obj, school=school)
    return render(request, 'classes/class_form.html', {'title': 'Edit Class', 'form': form, 'class': class_obj})

@login_required
@school_admin_required
def class_delete(request, school_code=None, class_id=None):
    school = request.tenant
    class_obj = get_object_or_404(Class, id=class_id, school=school)
    if request.method == 'POST':
        name = class_obj.name
        class_obj.delete()
        messages.success(request, f'Class {name} deleted successfully!')
        return redirect('classes:list', school_code=school.code)
    return render(request, 'classes/class_confirm_delete.html', {'title': 'Delete Class', 'class': class_obj})
