from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs (will be included under /auth/)
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    path('session/', views.session_info_view, name='session_info'),
    
    # Dashboard URL (will be included under /dashboard/)
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Profile URL (will be included under /me/)
    path('', views.ProfileView.as_view(), name='profile'),
    
    # Reports URL (will be included under /reports/)
    path('', views.reports_view, name='reports'),
]
