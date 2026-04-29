"""
Student URL Configuration
"""
from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.student_list, name='list'),
    path('create/', views.student_create, name='create'),
    path('<int:student_id>/', views.student_detail, name='detail'),
    path('<int:student_id>/edit/', views.student_edit, name='edit'),
    path('<int:student_id>/delete/', views.student_delete, name='delete'),
    path('<int:student_id>/create-user/', views.student_create_user, name='create_user'),
    path('export/', views.student_export_csv, name='export_csv'),
]
