"""
Teacher URL Configuration
"""
from django.urls import path
from . import views

app_name = 'teachers'

urlpatterns = [
    # Teacher routes
    path('', views.teacher_list, name='list'),
    path('create/', views.teacher_create, name='create'),
    path('<int:teacher_id>/', views.teacher_detail, name='detail'),
    path('<int:teacher_id>/edit/', views.teacher_edit, name='edit'),
    path('<int:teacher_id>/delete/', views.teacher_delete, name='delete'),
    path('export/csv/', views.teacher_export_csv, name='export_csv'),
    
    # Staff routes (non-teaching staff)
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/create/', views.staff_create, name='staff_create'),
    path('staff/<int:staff_id>/', views.staff_detail, name='staff_detail'),
    path('staff/<int:staff_id>/edit/', views.staff_edit, name='staff_edit'),
    path('staff/<int:staff_id>/delete/', views.staff_delete, name='staff_delete'),
    path('staff/export/csv/', views.staff_export_csv, name='staff_export_csv'),
]
