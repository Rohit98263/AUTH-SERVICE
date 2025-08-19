# Production Deployment Checklist

## Pre-Deployment Setup

### 1. Environment Configuration
- [ ] Copy `env.example` to `.env`
- [ ] Set `DEBUG=false`
- [ ] Generate secure `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` for your domain
- [ ] Set `SESSION_COOKIE_SECURE=true`
- [ ] Set `CSRF_COOKIE_SECURE=true`
- [ ] Configure `CSRF_TRUSTED_ORIGINS`

### 2. Database Configuration
- [ ] Configure production database (PostgreSQL/MySQL)
- [ ] Update database credentials in settings
- [ ] Test database connection
- [ ] Plan backup strategy

### 3. Static Files
- [ ] Configure static file serving
- [ ] Set up CDN (optional)
- [ ] Configure `STATIC_ROOT`
- [ ] Configure `MEDIA_ROOT` and `MEDIA_URL`

### 4. Security Headers
- [ ] Configure HTTPS
- [ ] Set up SSL certificate
- [ ] Configure security headers
- [ ] Enable HSTS (HTTP Strict Transport Security)

## Deployment Commands

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Environment setup
cp env.example .env
# Edit .env with production values

# 3. Database setup
python manage.py makemigrations
python manage.py migrate

# 4. Static files
python manage.py collectstatic --noinput

# 5. Create groups and admin user
python manage.py setup_groups
python manage.py createsuperuser

# 6. Test the setup
python manage.py check --deploy
```

## Security Configuration

### Django Settings (settings.py)

```python
# Production security settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = 'DENY'

# Additional security headers
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
```

### Web Server Configuration

#### Nginx Example
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    
    # Security headers
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static/ {
        alias /path/to/static/files/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

## Post-Deployment Verification

### 1. Functionality Tests
- [ ] User registration works
- [ ] User login/logout works
- [ ] Password change works
- [ ] Profile updates work
- [ ] Admin panel accessible
- [ ] Reports page (admin only) works
- [ ] Role-based access control functions

### 2. Security Tests
- [ ] HTTPS redirect works
- [ ] CSRF protection active
- [ ] Session security configured
- [ ] Admin panel protected
- [ ] Unauthorized access redirected

### 3. Performance Tests
- [ ] Page load times acceptable
- [ ] Database queries optimized
- [ ] Static files cached
- [ ] Error pages work (404, 500)

## Monitoring Setup

### 1. Logging
Configure Django logging for production:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/auth-site.log',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'accounts': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### 2. Health Check Endpoint
Add a health check view:

```python
def health_check(request):
    return JsonResponse({'status': 'ok', 'timestamp': timezone.now()})
```

### 3. Error Tracking
- [ ] Configure error tracking (Sentry, etc.)
- [ ] Set up error notifications
- [ ] Monitor failed login attempts

## Backup Strategy

### 1. Database Backup
```bash
# PostgreSQL
pg_dump dbname > backup.sql

# MySQL
mysqldump dbname > backup.sql
```

### 2. Media Files Backup
```bash
# Backup user uploaded files
tar -czf media_backup.tar.gz media/
```

### 3. Automated Backups
- [ ] Set up daily database backups
- [ ] Set up weekly full backups
- [ ] Test backup restoration process

## Performance Optimization

### 1. Database
- [ ] Add database indexes
- [ ] Configure connection pooling
- [ ] Optimize query performance

### 2. Caching
- [ ] Configure Redis/Memcached
- [ ] Enable template caching
- [ ] Cache static assets

### 3. CDN
- [ ] Configure CDN for static files
- [ ] Set appropriate cache headers
- [ ] Optimize images

## SSL/TLS Configuration

### 1. Certificate Setup
- [ ] Obtain SSL certificate
- [ ] Configure certificate renewal
- [ ] Test certificate validity

### 2. Security Configuration
- [ ] Disable weak SSL/TLS versions
- [ ] Configure strong cipher suites
- [ ] Enable OCSP stapling

## Environment Variables

Required production environment variables:

```bash
# Core Django settings
DEBUG=false
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgres://user:password@host:port/dbname

# Security
SESSION_COOKIE_SECURE=true
CSRF_COOKIE_SECURE=true
CSRF_TRUSTED_ORIGINS=https://yourdomain.com

# Email (optional)
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@yourdomain.com
EMAIL_HOST_PASSWORD=your-email-password
EMAIL_USE_TLS=true

# Static files
STATIC_ROOT=/var/www/static/
MEDIA_ROOT=/var/www/media/
```

## Deployment Scripts

### SystemD Service (Linux)
```ini
[Unit]
Description=Django Auth Site
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/your/project
Environment="PATH=/path/to/your/project/venv/bin"
ExecStart=/path/to/your/project/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 authsite.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

### Docker Configuration (Optional)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "authsite.wsgi:application"]
```

## Troubleshooting

### Common Issues
1. **Static files not loading**: Check `STATIC_ROOT` and web server configuration
2. **CSRF errors**: Verify `CSRF_TRUSTED_ORIGINS` includes your domain
3. **Login redirects**: Check `LOGIN_URL` and `LOGIN_REDIRECT_URL` settings
4. **Permission denied**: Verify file permissions and user groups

### Debug Commands
```bash
# Check deployment settings
python manage.py check --deploy

# Test static file collection
python manage.py collectstatic --dry-run

# Validate database
python manage.py dbshell

# Check user groups
python manage.py shell -c "from django.contrib.auth.models import Group; print(Group.objects.all())"
```

---

**Remember**: Always test your deployment in a staging environment before going live!
