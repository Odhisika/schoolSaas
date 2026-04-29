from django.urls import path
from apps.dashboard import views as dashboard_views
from . import views

app_name = 'super_admin'

urlpatterns = [
    path('dashboard/', dashboard_views.super_admin_dashboard, name='dashboard'),
    path('schools/', views.schools_list, name='schools'),
    path('schools/create/', views.school_create, name='school_create'),
    path('schools/<int:school_id>/edit/', views.school_edit, name='school_edit'),
    path('schools/<int:school_id>/renew/', views.school_renew, name='school_renew'),
    path('schools/<int:school_id>/delete/', views.school_delete, name='school_delete'),
    path('schools/<int:school_id>/status/', views.school_status_update, name='school_status_update'),
    path('schools/<int:school_id>/notify/', views.school_notify, name='school_notify'),
    path('analytics/', views.analytics, name='analytics'),
    path('analytics/export/', views.analytics_export, name='analytics_export'),
    path('settings/', views.settings, name='settings'),
    path('settings/maintenance/', views.settings_toggle_maintenance, name='settings_toggle_maintenance'),
]
