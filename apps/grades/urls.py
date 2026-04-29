"""
Grades URL Configuration
"""
from django.urls import path
from . import views

app_name = 'grades'

urlpatterns = [
    path('entry/', views.grade_entry, name='entry'),
    path('overview/', views.grade_overview, name='overview'),
]
