"""
Utility functions for account management
"""
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User as DjangoUser
from .models import User


# Default passwords for different user types
DEFAULT_PASSWORDS = {
    'student': 'student123',
    'account': 'account123',
    'parent': 'parent123',
    'school_admin': 'admin123',
    'teacher': 'teacher123',
}


def get_default_password(user_type):
    """Get default password for user type"""
    return DEFAULT_PASSWORDS.get(user_type, 'default123')


def create_user_with_default_password(email, first_name, last_name, role, school=None):
    """
    Create a user with default password based on role.
    If user exists, update their role, school, and reset password to default.
    Returns (user, created, default_password)
    """
    default_password = get_default_password(role)
    
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            'first_name': first_name,
            'last_name': last_name,
            'role': role,
            'school': school,
            'is_active': True,
        }
    )
    
    if created:
        user.set_password(default_password)
        user.save()
    else:
        # Update role and school if user exists
        user.role = role
        if school:
            user.school = school
        # Always reset password to default for consistency
        user.set_password(default_password)
        user.save(update_fields=['role', 'school', 'password'])
    
    return user, created, default_password
