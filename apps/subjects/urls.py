from django.urls import path
from . import views

app_name = 'subjects'

urlpatterns = [
    path('', views.subject_list, name='list'),
    path('create/', views.subject_create, name='create'),
    path('assignments/create/', views.assignment_create, name='assignment_create'),
    path('assignments/<int:assignment_id>/edit/', views.assignment_edit, name='assignment_edit'),
    path('assignments/<int:assignment_id>/delete/', views.assignment_delete, name='assignment_delete'),
    path('offerings/create/', views.offering_create, name='offering_create'),
    path('offerings/<int:offering_id>/edit/', views.offering_edit, name='offering_edit'),
    path('offerings/<int:offering_id>/delete/', views.offering_delete, name='offering_delete'),
    path('<int:subject_id>/edit/', views.subject_edit, name='edit'),
    path('<int:subject_id>/delete/', views.subject_delete, name='delete'),
]
