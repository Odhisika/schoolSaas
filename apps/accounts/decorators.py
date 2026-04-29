"""
Role-based Access Control Decorators
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def role_required(allowed_roles):
    """
    Decorator to restrict access based on user roles
    
    Usage:
        @role_required(['school_admin', 'teacher'])
        def my_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please login to access this page.')
                return redirect('accounts:login')
            
            # Super admin has access to everything
            if request.user.is_super_admin:
                return view_func(request, *args, **kwargs)
            
            # Check if user's role is in allowed roles
            if request.user.role not in allowed_roles:
                messages.error(request, 'You do not have permission to access this page.')
                raise PermissionDenied
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator


def super_admin_required(view_func):
    """
    Decorator to restrict access to super admins only
    
    Usage:
        @super_admin_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not request.user.is_super_admin:
            messages.error(request, 'Only super administrators can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def school_admin_required(view_func):
    """
    Decorator to restrict access to school admins only
    
    Usage:
        @school_admin_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not (request.user.is_school_admin_role() or request.user.is_super_admin):
            messages.error(request, 'Only school administrators can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def teacher_required(view_func):
    """
    Decorator to restrict access to teachers only
    
    Usage:
        @teacher_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not (request.user.is_teacher_role() or request.user.is_super_admin):
            messages.error(request, 'Only teachers can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def student_required(view_func):
    """
    Decorator to restrict access to students only
    
    Usage:
        @student_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not request.user.is_student_role():
            messages.error(request, 'Only students can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def parent_required(view_func):
    """
    Decorator to restrict access to parents only
    
    Usage:
        @parent_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not request.user.is_parent_role():
            messages.error(request, 'Only parents can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def tenant_required(view_func):
    """
    Decorator to ensure user belongs to a school
    
    Usage:
        @tenant_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        # Super admin doesn't need to belong to a school
        if request.user.is_super_admin:
            return view_func(request, *args, **kwargs)
        
        if not request.user.school:
            messages.error(request, 'You are not associated with any school.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def account_required(view_func):
    """
    Decorator to restrict access to account staff only
    
    Usage:
        @account_required
        def my_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('accounts:login')
        
        if not (request.user.role == request.user.ACCOUNT or request.user.is_super_admin):
            messages.error(request, 'Only account staff can access this page.')
            raise PermissionDenied
        
        return view_func(request, *args, **kwargs)
    
    return wrapper
