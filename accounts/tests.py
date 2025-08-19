from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.conf import settings
import json

User = get_user_model()


class CustomUserModelTest(TestCase):
    """Test cases for the CustomUser model."""

    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'password': 'testpassword123',
            'full_name': 'Test User'
        }

    def test_create_user(self):
        """Test creating a regular user."""
        user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password'],
            full_name=self.user_data['full_name']
        )
        self.assertEqual(user.email, self.user_data['email'])
        self.assertEqual(user.full_name, self.user_data['full_name'])
        self.assertTrue(user.check_password(self.user_data['password']))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_superuser(self):
        """Test creating a superuser."""
        user = User.objects.create_superuser(
            email=self.user_data['email'],
            password=self.user_data['password'],
            full_name=self.user_data['full_name']
        )
        self.assertEqual(user.email, self.user_data['email'])
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_create_user_without_email(self):
        """Test that creating a user without email raises ValueError."""
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password=self.user_data['password'])

    def test_email_normalization(self):
        """Test that email is normalized to lowercase."""
        user = User.objects.create_user(
            email='TEST@EXAMPLE.COM',
            password=self.user_data['password']
        )
        self.assertEqual(user.email, 'TEST@example.com')

    def test_user_string_representation(self):
        """Test the string representation of user."""
        user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password']
        )
        self.assertEqual(str(user), self.user_data['email'])

    def test_get_full_name(self):
        """Test get_full_name method."""
        user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password'],
            full_name=self.user_data['full_name']
        )
        self.assertEqual(user.get_full_name(), self.user_data['full_name'])
        
        # Test with no full name
        user.full_name = ''
        user.save()
        self.assertEqual(user.get_full_name(), user.email)

    def test_get_short_name(self):
        """Test get_short_name method."""
        user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password'],
            full_name='John Doe'
        )
        self.assertEqual(user.get_short_name(), 'John')
        
        # Test with no full name
        user.full_name = ''
        user.save()
        self.assertEqual(user.get_short_name(), 'test')


class AuthenticationFormsTest(TestCase):
    """Test cases for authentication forms."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpassword123',
            full_name='Test User'
        )

    def test_register_form_valid_data(self):
        """Test register form with valid data."""
        from accounts.forms import RegisterForm
        
        form_data = {
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        form = RegisterForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_register_form_duplicate_email(self):
        """Test register form with duplicate email."""
        from accounts.forms import RegisterForm
        
        form_data = {
            'email': 'test@example.com',  # Already exists
            'full_name': 'Another User',
            'password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        form = RegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_register_form_password_mismatch(self):
        """Test register form with password mismatch."""
        from accounts.forms import RegisterForm
        
        form_data = {
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password': 'newpassword123',
            'confirm_password': 'differentpassword'
        }
        form = RegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('confirm_password', form.errors)

    def test_login_form_valid_data(self):
        """Test login form with valid data."""
        from accounts.forms import LoginForm
        
        form_data = {
            'username': 'test@example.com',
            'password': 'testpassword123',
            'remember_me': True
        }
        form = LoginForm(data=form_data)
        form.request = None  # Mock request object
        self.assertTrue(form.is_valid())

    def test_profile_form_valid_data(self):
        """Test profile form with valid data."""
        from accounts.forms import ProfileForm
        
        form_data = {
            'full_name': 'Updated Name'
        }
        form = ProfileForm(data=form_data, instance=self.user)
        self.assertTrue(form.is_valid())


class AuthenticationViewsTest(TestCase):
    """Test cases for authentication views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpassword123',
            full_name='Test User'
        )
        self.admin_group = Group.objects.create(name='admin')
        self.member_group = Group.objects.create(name='member')

    def test_register_view_get(self):
        """Test GET request to register view."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create Account')

    def test_register_view_post_valid(self):
        """Test POST request to register view with valid data."""
        form_data = {
            'email': 'newuser@example.com',
            'full_name': 'New User',
            'password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        response = self.client.post(reverse('register'), data=form_data)
        
        # Check if user was created
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())
        
        # Check redirect (auto-login or login page depending on settings)
        if getattr(settings, 'AUTO_LOGIN_AFTER_REGISTER', True):
            self.assertRedirects(response, reverse('dashboard'))
        else:
            self.assertRedirects(response, reverse('login'))

    def test_register_view_post_invalid(self):
        """Test POST request to register view with invalid data."""
        form_data = {
            'email': 'test@example.com',  # Already exists
            'full_name': 'Another User',
            'password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A user with this email already exists')

    def test_login_view_get(self):
        """Test GET request to login view."""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign In')

    def test_login_view_post_valid(self):
        """Test POST request to login view with valid credentials."""
        form_data = {
            'username': 'test@example.com',
            'password': 'testpassword123',
            'remember_me': False
        }
        response = self.client.post(reverse('login'), data=form_data)
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_view_post_invalid(self):
        """Test POST request to login view with invalid credentials."""
        form_data = {
            'username': 'test@example.com',
            'password': 'wrongpassword',
            'remember_me': False
        }
        response = self.client.post(reverse('login'), data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct email and password')

    def test_login_remember_me(self):
        """Test login with remember me functionality."""
        form_data = {
            'username': 'test@example.com',
            'password': 'testpassword123',
            'remember_me': True
        }
        response = self.client.post(reverse('login'), data=form_data)
        self.assertRedirects(response, reverse('dashboard'))
        
        # Check if session is set to remember
        self.assertGreater(self.client.session.get_expiry_age(), 24 * 60 * 60)  # More than 1 day

    def test_logout_view(self):
        """Test logout view."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

    def test_dashboard_view_authenticated(self):
        """Test dashboard view for authenticated user."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, self.user.email)

    def test_dashboard_view_unauthenticated(self):
        """Test dashboard view redirects unauthenticated users."""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_profile_view_authenticated(self):
        """Test profile view for authenticated user."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Profile Settings')

    def test_profile_view_post_valid(self):
        """Test profile update with valid data."""
        self.client.login(email='test@example.com', password='testpassword123')
        form_data = {
            'full_name': 'Updated Name'
        }
        response = self.client.post(reverse('profile'), data=form_data)
        self.assertRedirects(response, reverse('profile'))
        
        # Check if user was updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Updated Name')

    def test_password_change_view_authenticated(self):
        """Test password change view for authenticated user."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('password_change'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Change Password')

    def test_password_change_post_valid(self):
        """Test password change with valid data."""
        self.client.login(email='test@example.com', password='testpassword123')
        form_data = {
            'old_password': 'testpassword123',
            'new_password1': 'newpassword123',
            'new_password2': 'newpassword123'
        }
        response = self.client.post(reverse('password_change'), data=form_data)
        self.assertRedirects(response, reverse('profile'))
        
        # Check if password was changed
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpassword123'))


class AuthorizationTest(TestCase):
    """Test cases for role-based authorization."""

    def setUp(self):
        self.client = Client()
        self.admin_group = Group.objects.create(name='admin')
        self.member_group = Group.objects.create(name='member')
        
        self.admin_user = User.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            full_name='Admin User'
        )
        self.admin_user.groups.add(self.admin_group)
        
        self.member_user = User.objects.create_user(
            email='member@example.com',
            password='memberpass123',
            full_name='Member User'
        )
        self.member_user.groups.add(self.member_group)
        
        self.regular_user = User.objects.create_user(
            email='regular@example.com',
            password='regularpass123',
            full_name='Regular User'
        )

    def test_reports_view_admin_access(self):
        """Test that admin users can access reports."""
        self.client.login(email='admin@example.com', password='adminpass123')
        response = self.client.get(reverse('reports'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Reports & Analytics')

    def test_reports_view_member_denied(self):
        """Test that member users cannot access reports."""
        self.client.login(email='member@example.com', password='memberpass123')
        response = self.client.get(reverse('reports'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('reports')}")

    def test_reports_view_regular_denied(self):
        """Test that regular users cannot access reports."""
        self.client.login(email='regular@example.com', password='regularpass123')
        response = self.client.get(reverse('reports'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('reports')}")

    def test_reports_view_unauthenticated_denied(self):
        """Test that unauthenticated users cannot access reports."""
        response = self.client.get(reverse('reports'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('reports')}")


class SessionInfoTest(TestCase):
    """Test cases for session info view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpassword123',
            full_name='Test User'
        )
        self.admin_group = Group.objects.create(name='admin')

    def test_session_info_authenticated(self):
        """Test session info for authenticated user."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('session_info'))
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.content)
        self.assertTrue(data['is_authenticated'])
        self.assertEqual(data['email'], 'test@example.com')
        self.assertEqual(data['full_name'], 'Test User')

    def test_session_info_unauthenticated(self):
        """Test session info for unauthenticated user."""
        response = self.client.get(reverse('session_info'))
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.content)
        self.assertFalse(data['is_authenticated'])
        self.assertIsNone(data['email'])

    def test_session_info_with_groups(self):
        """Test session info includes user groups."""
        self.user.groups.add(self.admin_group)
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('session_info'))
        
        data = json.loads(response.content)
        self.assertIn('admin', data['groups'])


class SecurityTest(TestCase):
    """Test cases for security features."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpassword123'
        )

    def test_csrf_protection_logout(self):
        """Test that logout requires CSRF token."""
        self.client.login(email='test@example.com', password='testpassword123')
        
        # Try logout without CSRF token
        response = self.client.post(reverse('logout'), data={})
        self.assertEqual(response.status_code, 403)  # CSRF failure

    def test_login_redirects_authenticated_user(self):
        """Test that login page redirects already authenticated users."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('login'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_register_redirects_authenticated_user(self):
        """Test that register page redirects already authenticated users."""
        self.client.login(email='test@example.com', password='testpassword123')
        response = self.client.get(reverse('register'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_session_rotation_on_login(self):
        """Test that session key changes on login."""
        # Get initial session key
        self.client.get(reverse('login'))
        initial_session_key = self.client.session.session_key
        
        # Login
        form_data = {
            'username': 'test@example.com',
            'password': 'testpassword123',
        }
        self.client.post(reverse('login'), data=form_data)
        
        # Session key should have changed
        new_session_key = self.client.session.session_key
        self.assertNotEqual(initial_session_key, new_session_key)
