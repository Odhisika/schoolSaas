# Ghana School SaaS - Quick Reference Card

## 📋 Essential Commands

### Development
```bash
# Activate virtual environment
source venv/bin/activate

# Run development server
python manage.py runserver

# Run Celery worker
celery -A config worker -l info

# Start Redis
redis-server
```

### Django Management
```bash
# Create app
python manage.py startapp appname

# Collect static files
python manage.py collectstatic

# Shell
python manage.py shell
```

## 🔑 Key Files

### Configuration
- `config/settings/base.py` - Base settings
- `config/settings/development.py` - Dev settings
- `config/settings/production.py` - Prod settings
- `.env` - Environment variables (create from .env.example)

### Multi-Tenancy
- `apps/tenants/models.py` - Tenant model
- `apps/tenants/middleware.py` - Tenant detection
- `config/firebase_config.py` - Firebase utilities

### Authentication
- `apps/accounts/models.py` - User model
- `apps/accounts/backends.py` - Auth backend (TODO)
- `apps/accounts/views.py` - Auth views (TODO)

## 🏗️ Project Structure

```
ghana_school_saas/
├── config/           # Django settings
├── apps/            # All Django apps
│   ├── tenants/     # Multi-tenancy ✅
│   ├── accounts/    # Authentication ⏳
│   ├── students/    # Students ⏳
│   ├── teachers/    # Teachers ⏳
│   ├── ...
├── templates/       # HTML templates
├── static/         # CSS, JS, images
└── docs/           # Documentation
```

## 🔐 User Roles

```python
User.SUPER_ADMIN     # System-wide access
User.SCHOOL_ADMIN    # School management
User.TEACHER         # Teaching duties
User.STUDENT         # Student access
User.PARENT          # Parent access
```

## 💻 Common Code Patterns

### Create a Tenant
```python
from apps.tenants.models import Tenant

school = Tenant.objects.create(
    name="Ghana National School",
    code="GNS001",
    school_type="combined",
    email="admin@gns.edu.gh",
    subscription_plan="premium"
)
```

### Create a User
```python
from apps.accounts.models import User

user = User.objects.create_user(
    email="teacher@school.com",
    password="secure_password",
    role=User.TEACHER,
    school_id=school.id,
    first_name="Kwame"
)
```

### Query with Tenant Scope
```python
from config.firebase_config import firestore_db

# Add document to school
firestore_db.add_tenant_document(
    school_id=request.tenant.id,
    subcollection='students',
    data={'name': 'Ama Asante'}
)

# Query documents in school
students = firestore_db.query_tenant_documents(
    school_id=request.tenant.id,
    subcollection='students',
    filters=[('class', '==', 'JHS 1A')]
)
```

### Template Usage
```django
{% extends 'base.html' %}

{% block title %}Dashboard{% endblock %}

{% block content %}
  <h1>{{ current_school.name }}</h1>
  <p>Welcome, {{ user.get_full_name }}!</p>
  <p>Role: {{ user.get_role_display }}</p>
{% endblock %}
```

## 🌍 Ghana-Specific

### Class Levels
```python
PRIMARY = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6']
JHS = ['JHS 1', 'JHS 2', 'JHS 3']
SHS = ['SHS 1', 'SHS 2', 'SHS 3']
```

### Grading Scale
```python
A1: 80-100  # Excellent
B2: 70-79   # Very Good
B3: 65-69   # Good
C4: 60-64   # Credit
C5: 55-59   # Credit
C6: 50-54   # Credit
D7: 45-49   # Pass
E8: 40-44   # Pass
F9: 0-39    # Fail
```

### Academic Terms
```python
FIRST_TERM: September - December
SECOND_TERM: January - April
THIRD_TERM: May - July/August
```

## 🔧 Environment Variables

```bash
# Essential
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Firebase
FIREBASE_CREDENTIALS_PATH=./serviceAccountKey.json
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com

# Payment (Paystack)
PAYSTACK_SECRET_KEY=sk_test_xxxxx
PAYSTACK_PUBLIC_KEY=pk_test_xxxxx

# SMS (Hubtel)
HUBTEL_CLIENT_ID=your-client-id
HUBTEL_CLIENT_SECRET=your-client-secret

# Email
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

## 📱 URL Structure

```
/ - Home/Landing
/accounts/login/ - Login
/super-admin/ - Super admin portal
/SCH123456/ - School-specific root
/SCH123456/dashboard/ - Dashboard
/SCH123456/students/ - Students list
/SCH123456/teachers/ - Teachers list
/SCH123456/report-cards/ - Report cards
```

## 🚨 Security Checklist

- [ ] Never commit .env or Firebase keys
- [ ] Always use tenant-scoped queries
- [ ] Validate all user inputs
- [ ] Use HTTPS in production
- [ ] Set DEBUG=False in production
- [ ] Use strong SECRET_KEY
- [ ] Implement rate limiting
- [ ] Validate file uploads
- [ ] Test tenant isolation
- [ ] Enable CSRF protection

## 📊 Subscription Plans

```python
TRIAL: 0 GHS, 14 days, 50 students
BASIC: 200 GHS/month, 200 students
PREMIUM: 500 GHS/month, 1000 students
ENTERPRISE: 1000 GHS/month, unlimited
```

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.students

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 🚀 Deployment

### Heroku
```bash
heroku create app-name
heroku addons:create heroku-redis:hobby-dev
git push heroku main
heroku ps:scale worker=1
```

### Google Cloud
```bash
gcloud app deploy
gcloud app deploy worker.yaml
```

## 📞 Support

- Documentation: `/docs/`
- Issues: GitHub Issues
- Email: support@yourapp.com

## 🎯 Development Priorities

1. ✅ Multi-tenancy (DONE)
2. ⏳ Authentication views (NEXT)
3. ⏳ Super admin portal
4. ⏳ Student management
5. ⏳ Grading system
6. ⏳ Report cards (CRITICAL)
7. ⏳ Fee management
8. ⏳ Mobile Money integration

---

**Quick Start**: Run `./setup.sh` to set up everything!

**Remember**: Always test tenant isolation! 🔒
