"""
Tenant Middleware - Handles multi-tenancy isolation
"""
from django.shortcuts import redirect
from django.urls import reverse
from django.http import HttpResponseForbidden
from .models import Tenant
import logging

logger = logging.getLogger(__name__)


class TenantMiddleware:
    """
    Middleware to identify and load the current tenant (school)
    based on the school_code in the URL path
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Skip tenant detection for specific paths
        exempt_paths = [
            '/admin/',
            '/super-admin/',
            '/accounts/',
            '/static/',
            '/media/',
        ]
        
        # Check if current path is exempt
        if any(request.path.startswith(path) for path in exempt_paths):
            request.tenant = None
            response = self.get_response(request)
            return response
        
        # Extract school code from URL
        school_code = self.get_school_code(request)
        
        if not school_code:
            # No school code in URL, redirect to login or super admin
            if request.user.is_authenticated:
                # User is logged in but no school code
                if hasattr(request.user, 'is_super_admin') and request.user.is_super_admin:
                    return redirect('super_admin:dashboard')
                else:
                    # Regular user, redirect to their school
                    if hasattr(request.user, 'school') and request.user.school:
                        return redirect(f'/{request.user.school.code}/')
            
            request.tenant = None
            response = self.get_response(request)
            return response
        
        # Load tenant
        try:
            tenant = Tenant.objects.get(code=school_code)
        except Tenant.DoesNotExist:
            logger.warning(f"Tenant not found for code: {school_code}")
            return HttpResponseForbidden("School not found")
        
        # Check if tenant is active
        if not tenant.is_active():
            logger.warning(f"Inactive tenant access attempt: {school_code}")
            return HttpResponseForbidden("School subscription has expired")
        
        # Attach tenant to request
        request.tenant = tenant
        
        # Verify user has access to this tenant
        if request.user.is_authenticated:
            if not self.user_has_access(request.user, tenant):
                logger.warning(f"User {request.user.email} denied access to {school_code}")
                return HttpResponseForbidden("You don't have access to this school")
        
        response = self.get_response(request)
        return response
    
    def get_school_code(self, request):
        """
        Extract school code from URL path
        Example: /SCH123456/dashboard/ -> SCH123456
        """
        path_parts = request.path.strip('/').split('/')
        
        if not path_parts or not path_parts[0]:
            return None
        
        potential_code = path_parts[0]
        
        # School codes must start with 'SCH' and have at least 6 characters
        # OR be a known school code pattern
        if potential_code.startswith('SCH') and len(potential_code) >= 6:
            return potential_code
        
        return None
    
    def user_has_access(self, user, tenant):
        """
        Verify that the user has access to this tenant
        """
        # Super admin has access to all tenants
        if hasattr(user, 'is_super_admin') and user.is_super_admin:
            return True
        
        # Check if user belongs to this school
        if hasattr(user, 'school_id'):
            return user.school_id == tenant.id
        
        # If no school_id, deny access
        return False


class TenantIsolationMiddleware:
    """
    Additional middleware to ensure data isolation between tenants
    This middleware runs after authentication
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Add tenant context to the request
        if hasattr(request, 'tenant') and request.tenant:
            # Set tenant-specific database connection if needed
            # For Firestore, we'll use the tenant.id to scope queries
            pass
        
        response = self.get_response(request)
        return response
