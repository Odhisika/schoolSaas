"""
Timetable URLs
"""
from django.urls import path, include
from . import views

app_name = 'timetable'

urlpatterns = [
    # Manual timetable management
    path('', views.timetable_overview, name='overview'),
    path('entry/create/', views.timetable_entry_create, name='entry_create'),
    path('entry/<int:entry_id>/delete/', views.timetable_entry_delete, name='entry_delete'),
    
    # Time slots management
    path('timeslots/', views.timeslot_list, name='timeslot_list'),
    path('timeslots/create/', views.timeslot_create, name='timeslot_create'),
    path('timeslots/<int:timeslot_id>/delete/', views.timeslot_delete, name='timeslot_delete'),
    
    # Templates (auto-generate)
    path('templates/', views.template_list, name='template_list'),
    path('templates/create/', views.template_create, name='template_create'),
    path('templates/<int:template_id>/edit/', views.template_edit, name='template_edit'),
    path('templates/<int:template_id>/generate/', views.template_generate_timetable, name='template_generate'),
]
