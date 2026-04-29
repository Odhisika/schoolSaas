"""
Context processors for tenants
"""
from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError


def tenant_context(request):
    """
    Add tenant information to all template contexts
    """
    app_name = settings.APP_NAME
    support_email = getattr(settings, 'DEFAULT_FROM_EMAIL', '')
    
    try:
        from apps.super_admin.models import SystemConfiguration
        
        system_config = getattr(request, 'system_config', None) or SystemConfiguration.get_solo()
        app_name = system_config.app_name
        support_email = system_config.support_email
    except (OperationalError, ProgrammingError):
        system_config = None
    
    context = {
        'APP_NAME': app_name,
        'SUPPORT_EMAIL': support_email,
        'system_config': system_config,
    }
    
    # Always try to get school_code from tenant or user
    school_code = None
    if hasattr(request, 'tenant') and request.tenant:
        school_code = request.tenant.code
    elif request.user.is_authenticated and hasattr(request.user, 'school') and request.user.school:
        school_code = request.user.school.code
    
    if school_code:
        school = request.user.school if request.user.is_authenticated and hasattr(request.user, 'school') and request.user.school else None
        if not school and hasattr(request, 'tenant') and request.tenant:
            school = request.tenant
        
        if school:
            context.update({
                'current_school': school,
                'school_name': school.name,
                'school_code': school_code,
                'school_logo': school.get_logo_url() if hasattr(school, 'get_logo_url') else (school.logo.url if school.logo else ''),
                'school_motto': school.motto if hasattr(school, 'motto') else '',
                'academic_year': school.academic_year if hasattr(school, 'academic_year') else '',
                'current_term': school.current_term if hasattr(school, 'current_term') else '',
            })
    
    return context
