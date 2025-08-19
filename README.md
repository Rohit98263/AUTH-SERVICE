# Django Authentication & Authorization System

A production-ready full-stack Django project implementing comprehensive email/password authentication with role-based authorization.

## Features

### 🔐 Authentication
- **Email-based Authentication**: Users login with email instead of username
- **Secure Registration**: Strong password validation and email uniqueness
- **Remember Me**: Optional persistent sessions (30 days)
- **Session Security**: Session rotation on login, HttpOnly/Secure cookies
- **Password Management**: Secure password change with current password verification

### 👥 Authorization
- **Role-Based Access Control (RBAC)**: Django Groups (`admin`, `member`)
- **Protected Views**: Different access levels based on user roles
- **Admin Reports**: Analytics dashboard for admin users only
- **Permission Management**: Flexible permission system via Django admin

### 🎨 User Interface
- **Modern Bootstrap UI**: Responsive design with Bootstrap 5
- **Professional Templates**: Clean, intuitive user interface
- **Form Validation**: Client and server-side validation with error messages
- **User Feedback**: Django messages framework for notifications
- **Navigation**: Role-aware navigation menu

### 🛡️ Security
- **CSRF Protection**: All forms protected against CSRF attacks
- **Password Validation**: Django's built-in password validators
- **Session Management**: Secure session configuration
- **Input Validation**: Comprehensive form and data validation

## Tech Stack

- **Backend**: Django 5.0+, Python 3.11+
- **Database**: SQLite (easily configurable for PostgreSQL/MySQL)
- **Frontend**: Django Templates + Bootstrap 5 + Bootstrap Icons
- **Styling**: Bootstrap CDN (no local assets required)
- **Configuration**: python-decouple for environment management

## Project Structure

```
authfeature/
├── authsite/                 # Main Django project
│   ├── settings.py          # Project settings
│   ├── urls.py             # Main URL configuration
│   └── wsgi.py             # WSGI configuration
├── accounts/                # Authentication app
│   ├── models.py           # Custom User model
│   ├── views.py            # Authentication views
│   ├── forms.py            # Authentication forms
│   ├── urls.py             # App URL patterns
│   ├── admin.py            # Admin configuration
│   ├── tests.py            # Comprehensive test suite
│   └── management/         # Management commands
│       └── commands/
│           ├── setup_groups.py
│           ├── assign_user_group.py
│           └── create_sample_users.py
├── templates/              # Django templates
│   ├── base.html          # Base template with navbar
│   ├── dashboard.html     # User dashboard
│   ├── profile.html       # User profile page
│   ├── reports.html       # Admin reports page
│   ├── auth/              # Authentication templates
│   └── partials/          # Reusable template components
├── requirements.txt        # Python dependencies
├── env.example            # Environment variables template
└── manage.py              # Django management script
```

## Quick Start

### 1. Setup Environment

```bash
# Clone or create the project directory
cd authfeature

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment template
cp env.example .env

# Edit .env file with your settings (optional for development)
```

### 3. Initialize Database

```bash
# Create and apply migrations
python manage.py makemigrations
python manage.py migrate

# Setup user groups (admin, member)
python manage.py setup_groups

# Create a superuser account
python manage.py createsuperuser

# (Optional) Create sample test users
python manage.py create_sample_users
```

### 4. Run Development Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` to access the application.

## Default Test Accounts

If you run `python manage.py create_sample_users`, these accounts will be created:

- **Admin User**: `admin@example.com` / `admin123456`
- **Member User**: `member@example.com` / `member123456`

## URL Structure

| URL | View | Access Level | Description |
|-----|------|-------------|-------------|
| `/` | Home | Public | Redirects to dashboard |
| `/auth/register/` | Register | Public | User registration |
| `/auth/login/` | Login | Public | User login |
| `/auth/logout/` | Logout | Authenticated | User logout (POST only) |
| `/auth/password/change/` | Password Change | Authenticated | Change password |
| `/dashboard/` | Dashboard | Authenticated | Main user dashboard |
| `/me/` | Profile | Authenticated | User profile management |
| `/reports/` | Reports | Admin Group | Analytics dashboard |
| `/auth/session/` | Session Info | Public | JSON session information |
| `/admin/` | Django Admin | Staff | Django admin interface |

## Management Commands

### Setup Groups
```bash
python manage.py setup_groups [--recreate]
```
Creates default user groups (`admin`, `member`) with appropriate permissions.

### Assign User to Group
```bash
python manage.py assign_user_group <email> <group_name> [--remove]
```
Add or remove users from groups.

### Create Sample Users
```bash
python manage.py create_sample_users [--skip-existing]
```
Creates test users for development and testing.

## Configuration Options

### Environment Variables (.env)

```bash
# Debug mode (never enable in production)
DEBUG=true

# Secret key (generate a secure one for production)
SECRET_KEY=your-secret-key-here

# Allowed hosts
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# CSRF trusted origins
CSRF_TRUSTED_ORIGINS=http://localhost:8000,https://yourdomain.com

# Remember me duration (days)
REMEMBER_ME_DAYS=30

# Auto-login after registration
AUTO_LOGIN_AFTER_REGISTER=true

# Email verification requirement
EMAIL_VERIFICATION_REQUIRED=false

# Security settings for production
SESSION_COOKIE_SECURE=true
CSRF_COOKIE_SECURE=true
```

### Authentication Behavior

- **Auto-login after registration**: Controlled by `AUTO_LOGIN_AFTER_REGISTER`
- **Remember me duration**: Controlled by `REMEMBER_ME_DAYS`
- **Email verification**: Scaffold available, controlled by `EMAIL_VERIFICATION_REQUIRED`

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python manage.py test

# Run specific test class
python manage.py test accounts.tests.AuthenticationViewsTest

# Run with coverage (install coverage first)
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

### Test Coverage

The test suite includes:
- Custom User model functionality
- Authentication forms validation
- Authentication views and redirects
- Role-based authorization
- Security features (CSRF, session management)
- Session information API

## Security Features

### Authentication Security
- Email uniqueness validation
- Strong password requirements (Django validators)
- Session rotation on login
- Secure session configuration
- CSRF protection on all forms

### Cookie Security
- HttpOnly cookies (prevent XSS)
- Secure cookies (HTTPS only, configurable)
- SameSite protection
- Configurable session expiration

### Authorization Security
- Role-based access control
- View-level permission checking
- Admin-only areas protection
- Automatic redirect for unauthorized access

## Production Deployment

### Security Checklist

1. **Environment Variables**:
   ```bash
   DEBUG=false
   SECRET_KEY=generate-a-secure-secret-key
   SESSION_COOKIE_SECURE=true
   CSRF_COOKIE_SECURE=true
   ```

2. **Database**: Configure PostgreSQL or MySQL
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'your_db_name',
           'USER': 'your_db_user',
           'PASSWORD': 'your_db_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

3. **Static Files**: Configure static file serving
   ```bash
   python manage.py collectstatic
   ```

4. **Allowed Hosts**: Configure for your domain
   ```bash
   ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
   ```

5. **HTTPS**: Enable HTTPS and update cookie settings

### Deployment Commands

```bash
# Install production dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic

# Create superuser
python manage.py createsuperuser

# Setup groups
python manage.py setup_groups
```

## Customization

### Adding New Roles

1. Create new groups via admin or management command
2. Add permission checks in views:
   ```python
   @user_passes_test(lambda u: u.groups.filter(name='your_role').exists())
   def your_view(request):
       # Your view logic
   ```

### Custom User Fields

1. Add fields to `CustomUser` model
2. Create and apply migrations
3. Update forms and templates as needed

### Email Verification

The project includes scaffolding for email verification:
1. Enable in settings: `EMAIL_VERIFICATION_REQUIRED=true`
2. Configure email backend in Django settings
3. Implement email sending logic in registration view

## API Endpoints

### Session Information API
- **URL**: `/auth/session/`
- **Method**: GET
- **Response**: JSON with user session information
- **Use**: Debugging, frontend integration

Example response:
```json
{
  "is_authenticated": true,
  "email": "user@example.com",
  "full_name": "User Name",
  "is_staff": false,
  "is_superuser": false,
  "groups": ["member"],
  "last_login": "2023-01-01T12:00:00Z",
  "date_joined": "2023-01-01T10:00:00Z"
}
```

## Troubleshooting

### Common Issues

1. **Migration Issues**:
   ```bash
   python manage.py makemigrations accounts
   python manage.py migrate
   ```

2. **Groups Not Found**:
   ```bash
   python manage.py setup_groups
   ```

3. **Permission Denied**:
   Check user group assignments in Django admin

4. **CSRF Errors**:
   Ensure `{% csrf_token %}` is in all forms

### Development Tips

1. Use the session info endpoint to debug authentication state
2. Check Django admin for user and group management
3. Use management commands for bulk operations
4. Test with multiple browsers for session isolation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is provided as-is for educational and development purposes.

---

**Built with Django 5.0+ and Bootstrap 5**

For support or questions, refer to the Django documentation or create an issue in the project repository.
