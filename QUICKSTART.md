# 🚀 Quick Start Guide - SQLite Development Version

## What Changed?

✅ **Removed Firebase Authentication** - Now using Django's built-in authentication  
✅ **Using SQLite for Development** - No Firebase setup needed for dev  
✅ **Standard Django Models** - All data stored in SQLite/PostgreSQL  
✅ **Complete Authentication System** - Login, logout, registration ready  
✅ **Beautiful Tailwind UI** - Professional login page and dashboard  

## Getting Started (5 Minutes!)

### Step 1: Extract and Setup
```bash
# Extract the project
cd ghana_school_saas

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Setup Database
```bash
# Create database tables
python manage.py makemigrations
python manage.py migrate

# Create superuser (for Django admin)
python manage.py createsuperuser
# Email: admin@school.com
# Password: (choose a password)
```

### Step 3: Create .env File
```bash
# Copy example
cp .env.example .env

# Minimal .env for development:
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Step 4: Run Development Server
```bash
python manage.py runserver
```

Visit: **http://localhost:8000/accounts/login/**

### Step 5: Access Django Admin (Optional)
Visit: **http://localhost:8000/admin/**

Use the superuser credentials you created.

## Creating Your First School

### Option 1: Via Django Admin
1. Go to http://localhost:8000/admin/
2. Click on "Schools" under TENANTS
3. Click "Add School"
4. Fill in:
   - Name: "Test School Ghana"
   - School Type: "Combined"
   - Email: "school@test.com"
   - Phone: "0241234567"
   - Subscription Plan: "Premium"
5. Save

The system will auto-generate a school code (e.g., SCH123456)

### Option 2: Via Django Shell
```bash
python manage.py shell
```

```python
from apps.tenants.models import Tenant
from apps.accounts.models import User

# Create a school
school = Tenant.objects.create(
    name="Ghana National School",
    school_type="combined",
    email="admin@gns.edu.gh",
    phone="0241234567",
    address="123 Main St, Accra",
    region="Greater Accra",
    subscription_plan="premium",
    max_students=1000,
    max_teachers=100
)

print(f"School created with code: {school.code}")

# Create a school admin user
admin_user = User.objects.create_user(
    email="admin@gns.edu.gh",
    password="AdminPass123!",
    first_name="John",
    last_name="Mensah",
    role=User.SCHOOL_ADMIN,
    school=school
)

print(f"School admin created: {admin_user.email}")

# Create a teacher
teacher = User.objects.create_user(
    email="teacher@gns.edu.gh",
    password="TeacherPass123!",
    first_name="Ama",
    last_name="Asante",
    role=User.TEACHER,
    school=school
)

# Create a student
student = User.objects.create_user(
    email="student@gns.edu.gh",
    password="StudentPass123!",
    first_name="Kwame",
    last_name="Boateng",
    role=User.STUDENT,
    school=school
)

print("Done! You can now login with these users.")
```

## Testing the System

### Test User Login
1. Go to http://localhost:8000/accounts/login/
2. Login with any user you created
3. You'll be redirected to their dashboard

### Test School Admin
- Email: admin@gns.edu.gh
- Password: AdminPass123!
- URL after login: http://localhost:8000/SCH123456/ (your school code)

### Test Teacher
- Email: teacher@gns.edu.gh
- Password: TeacherPass123!

### Test Student
- Email: student@gns.edu.gh
- Password: StudentPass123!

## Project Structure

```
ghana_school_saas/
├── db.sqlite3           # SQLite database (auto-created)
├── manage.py            # Django management
├── config/              # Settings
│   └── settings/
│       ├── base.py      # Base settings
│       ├── development.py  # Dev settings (default)
│       └── production.py   # Production settings
├── apps/
│   ├── tenants/         # School management (Multi-tenancy)
│   ├── accounts/        # Authentication ✅ COMPLETE
│   ├── students/        # Student management (TODO)
│   ├── teachers/        # Teacher management (TODO)
│   └── ...
└── templates/
    ├── base.html        # Base template ✅
    ├── components/      # Reusable components ✅
    └── accounts/        # Auth templates ✅
```

## What's Working Now

✅ User Authentication (Login/Logout)  
✅ Multi-tenancy (Multiple schools)  
✅ Role-based Access Control  
✅ Beautiful Tailwind CSS UI  
✅ Django Admin  
✅ Password Management  
✅ Session Management  
✅ Flash Messages  
✅ Responsive Design  

## What to Build Next

1. **Dashboard Views** - Create dashboard for each role
2. **Student Management** - CRUD operations
3. **Teacher Management** - CRUD operations
4. **Classes & Subjects** - Academic structure
5. **Attendance System** - Mark and track attendance
6. **Grading System** - Enter grades, calculate positions
7. **Report Cards** - Ghana-style PDF generation
8. **Fee Management** - Fee structure, payments
9. **Communications** - Announcements, messaging

## Database Schema

```sql
-- Schools (Tenants)
CREATE TABLE schools (
    id INTEGER PRIMARY KEY,
    code VARCHAR(20) UNIQUE,
    name VARCHAR(200),
    school_type VARCHAR(20),
    email VARCHAR(254),
    phone VARCHAR(20),
    status VARCHAR(20),
    subscription_plan VARCHAR(20),
    created_at DATETIME
);

-- Users
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR(254) UNIQUE,
    password VARCHAR(128),
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    role VARCHAR(20),
    school_id INTEGER REFERENCES schools(id),
    is_active BOOLEAN,
    date_joined DATETIME
);
```

## Common Commands

```bash
# Make migrations (after model changes)
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Open Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic

# Run tests
python manage.py test

# Create a new app
python manage.py startapp app_name
```

## Troubleshooting

### "No module named 'decouple'"
```bash
pip install python-decouple
```

### "No such table: schools"
```bash
python manage.py makemigrations
python manage.py migrate
```

### "CSRF verification failed"
- Clear browser cookies
- Make sure {% csrf_token %} is in forms

### Can't login
- Check user exists: `python manage.py shell` → `User.objects.all()`
- Check password is set correctly
- Check user.is_active == True

## Production Deployment

### Using PostgreSQL
```python
# In .env
DATABASE_URL=postgresql://user:password@localhost:5432/school_db
```

### Migrate to PostgreSQL
```bash
# Install PostgreSQL
pip install psycopg2-binary

# Update .env with DATABASE_URL
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Run migrations
python manage.py migrate
```

## Next Steps

1. Create sample data for testing
2. Build student management module
3. Build teacher management module
4. Continue with the 16-week roadmap

## Support

- Check `docs/` folder for detailed documentation
- Read `PROJECT_HANDOFF.md` for complete overview
- Use Django admin for quick data entry
- Test thoroughly with multiple schools

---

**You're now ready to build! The authentication is complete and working.** 🎉

Start by creating test schools and users, then move on to building the core modules.

Good luck! 🚀
