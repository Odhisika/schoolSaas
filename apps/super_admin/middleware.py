from django.db.utils import OperationalError, ProgrammingError
from django.shortcuts import render

from .models import SystemConfiguration


class MaintenanceModeMiddleware:
    """Restrict access for non-super-admin users when maintenance mode is enabled."""

    EXEMPT_PREFIXES = (
        '/admin/',
        '/static/',
        '/media/',
        '/accounts/login/',
        '/accounts/logout/',
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(self.EXEMPT_PREFIXES):
            return self.get_response(request)

        try:
            config = SystemConfiguration.get_solo()
        except (OperationalError, ProgrammingError):
            return self.get_response(request)

        request.system_config = config

        if config.maintenance_mode and not getattr(request.user, 'is_super_admin', False):
            return render(
                request,
                'super_admin/maintenance_mode.html',
                {'title': 'Maintenance Mode', 'system_config': config},
                status=503,
            )

        return self.get_response(request)
