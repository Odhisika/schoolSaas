"""
Authentication Views
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .forms import LoginForm, UserRegistrationForm, ProfileUpdateForm, PasswordChangeForm


def login_view(request):
    """User login view"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.is_super_admin:
            return redirect('super_admin:dashboard')
        elif request.user.school:
            return redirect(f'/{request.user.school.code}/')
        else:
            return redirect('/')
    
    if request.method == 'POST':
        form = LoginForm(request.POST, request=request)
        
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Handle remember me
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            
            # Redirect based on user role
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            
            if user.is_super_admin:
                return redirect('super_admin:dashboard')
            elif user.school:
                return redirect(f'/{user.school.code}/')
            else:
                return redirect('/')
    else:
        form = LoginForm()
    
    context = {
        'form': form,
        'title': 'Login'
    }
    return render(request, 'accounts/login.html', context)


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


def register_view(request):
    """User registration view"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        return redirect('/')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Your account has been created! You can now login.')
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()
    
    context = {
        'form': form,
        'title': 'Register'
    }
    return render(request, 'accounts/register.html', context)


@login_required
def profile_view(request):
    """User profile view"""
    context = {
        'title': 'My Profile'
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    context = {
        'form': form,
        'title': 'Edit Profile'
    }
    return render(request, 'accounts/profile_edit.html', context)


@login_required
def password_change_view(request):
    """Change user password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        
        if form.is_valid():
            form.save()
            # Update session to prevent logout
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form,
        'title': 'Change Password'
    }
    return render(request, 'accounts/password_change.html', context)


# Error handlers
def custom_404(request, exception):
    """Custom 404 error handler"""
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    """Custom 500 error handler"""
    return render(request, 'errors/500.html', status=500)


def custom_403(request, exception):
    """Custom 403 error handler"""
    return render(request, 'errors/403.html', status=403)
