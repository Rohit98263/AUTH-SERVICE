import logging
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.conf import settings
from django.views.generic import View, TemplateView
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.urls import reverse_lazy, reverse
from django.core.exceptions import PermissionDenied

from .forms import RegisterForm, LoginForm, ProfileForm, PasswordChangeForm
from .models import CustomUser

logger = logging.getLogger('accounts')


class RegisterView(View):
    """
    User registration view.
    """
    template_name = 'auth/register.html'
    form_class = RegisterForm
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
            
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            logger.info(f'New user registered: {user.email}')
            
            # Auto-login after registration if configured
            if getattr(settings, 'AUTO_LOGIN_AFTER_REGISTER', True):
                login(request, user)
                messages.success(request, f'Welcome! Your account has been created successfully.')
                return redirect('dashboard')
            else:
                messages.success(request, 'Your account has been created successfully. Please log in.')
                return redirect('login')
        
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """
    User login view with remember me functionality.
    """
    template_name = 'auth/login.html'
    form_class = LoginForm
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
            
        form = self.form_class(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            
            # Handle remember me functionality
            remember_me = form.cleaned_data.get('remember_me', False)
            if remember_me:
                # Set session to expire in REMEMBER_ME_DAYS
                request.session.set_expiry(
                    60 * 60 * 24 * getattr(settings, 'REMEMBER_ME_DAYS', 30)
                )
            else:
                # Session expires when browser closes
                request.session.set_expiry(0)
            
            # Login user and rotate session key for security
            login(request, user)
            request.session.cycle_key()
            
            logger.info(f'User logged in: {user.email}')
            messages.success(request, f'Welcome back, {user.get_short_name()}!')
            
            # Redirect to next parameter or dashboard
            next_url = request.GET.get('next') or request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('dashboard')
        
        return render(request, self.template_name, {'form': form})


@require_http_methods(["POST"])
@csrf_protect
def logout_view(request):
    """     
    User logout view - POST only for security.
    """
    if request.user.is_authenticated:
        user_email = request.user.email
        logout(request)
        logger.info(f'User logged out: {user_email}')
        messages.success(request, 'You have been logged out successfully.')
    
    return redirect('login')


@method_decorator(login_required, name='dispatch')
class DashboardView(TemplateView):
    """
    Dashboard view for authenticated users.
    """
    template_name = 'dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context.update({
            'user': user,
            'user_groups': user.groups.all(),
            'is_admin': user.groups.filter(name='admin').exists(),
            'is_member': user.groups.filter(name='member').exists(),
        })
        return context


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    """
    User profile view for updating account information.
    """
    template_name = 'profile.html'
    form_class = ProfileForm
    
    def get(self, request):
        form = self.form_class(instance=request.user)
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = self.form_class(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            logger.info(f'User profile updated: {request.user.email}')
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('profile')
        
        return render(request, self.template_name, {'form': form})


@method_decorator(login_required, name='dispatch')
class PasswordChangeView(View):
    """
    Password change view for authenticated users.
    """
    template_name = 'auth/password_change.html'
    form_class = PasswordChangeForm
    
    def get(self, request):
        form = self.form_class(request.user)
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = self.form_class(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Update session to prevent logout after password change
            update_session_auth_hash(request, user)
            logger.info(f'Password changed for user: {user.email}')
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('profile')
        
        return render(request, self.template_name, {'form': form})


def admin_required(user):
    """Check if user is in admin group."""
    return user.is_authenticated and user.groups.filter(name='admin').exists()


@user_passes_test(admin_required, login_url='login')
def reports_view(request):
    """
    Reports view - requires admin group membership.
    """
    # Get some sample data for the reports
    total_users = CustomUser.objects.count()
    active_users = CustomUser.objects.filter(is_active=True).count()
    admin_users = CustomUser.objects.filter(groups__name='admin').count()
    member_users = CustomUser.objects.filter(groups__name='member').count()
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'admin_users': admin_users,
        'member_users': member_users,
        'recent_users': CustomUser.objects.order_by('-date_joined')[:10],
    }
    
    logger.info(f'Admin user {request.user.email} accessed reports')
    return render(request, 'reports.html', context)


def session_info_view(request):
    """
    Debug view to show session information as JSON.
    """
    if request.user.is_authenticated:
        user_data = {
            'is_authenticated': True,
            'email': request.user.email,
            'full_name': request.user.full_name,
            'is_staff': request.user.is_staff,
            'is_superuser': request.user.is_superuser,
            'groups': list(request.user.groups.values_list('name', flat=True)),
            'last_login': request.user.last_login.isoformat() if request.user.last_login else None,
            'date_joined': request.user.date_joined.isoformat(),
        }
    else:
        user_data = {
            'is_authenticated': False,
            'email': None,
        }
    
    return JsonResponse(user_data)
