"""
Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', lambda r: redirect('accounts:login'), name='root_redirect'),
    path('admin/', admin.site.urls),
    
    # Authentication
    path('accounts/', include('apps.accounts.urls')),
    
    # Super Admin Portal
    path('super-admin/', include('apps.super_admin.urls')),
    
    # School Routes (tenant-aware)
    path('<str:school_code>/', include([
        path('', include('apps.dashboard.urls')),
        path('students/', include('apps.students.urls')),
        path('teachers/', include('apps.teachers.urls')),
        path('classes/', include('apps.classes.urls')),
        path('subjects/', include('apps.subjects.urls')),
        path('attendance/', include('apps.attendance.urls')),
        path('grades/', include('apps.grades.urls')),
        path('report-cards/', include('apps.reportcards.urls')),
        path('timetable/', include('apps.timetable.urls')),
        path('fees/', include('apps.fees.urls')),
        path('communications/', include('apps.communications.urls')),
    ])),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar
    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns

# Custom error handlers
handler404 = 'apps.accounts.views.custom_404'
handler500 = 'apps.accounts.views.custom_500'
handler403 = 'apps.accounts.views.custom_403'
