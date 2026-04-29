# 🏫 Ghana School Management SaaS Platform

A comprehensive multi-tenant School Management System built with Django and Firebase Firestore, specifically designed for Ghanaian primary and secondary schools.

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Django](https://img.shields.io/badge/django-5.0-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

## 🎯 Features

### Multi-Tenancy
- Complete data isolation between schools
- School-specific branding (logo, colors, motto)
- Subscription management (Trial, Basic, Premium, Enterprise)
- Super Admin portal for school management

### User Management
- 5 User Roles: Super Admin, School Admin, Teacher, Student, Parent
- Role-based access control
- Custom authentication system
- Profile management

### Academic Management
- **Students**: Registration, profiles, class assignments, promotion/demotion
- **Teachers**: Staff management, subject assignments, timetables
- **Classes**: Ghana education system (P1-P6, JHS 1-3, SHS 1-3)
- **Subjects**: Subject creation and teacher-subject mappings

### Attendance System
- Daily attendance marking
- Period-based attendance (secondary schools)
- Attendance reports and analytics
- Automated SMS notifications to parents

### Grading & Assessment
- Ghana grading system (A1-F9)
- Continuous Assessment (CA) + Exam scores
- Automatic grade calculation and position ranking
- Subject-wise performance tracking
- Grade approval workflow

### Report Card System (Ghana Format) ⭐
- Official Ghana-style terminal reports
- School branding with logo and motto
- Subject performance with grades and positions
- Teacher remarks (per subject, class teacher, headteacher)
- Attendance and conduct records
- PDF generation for printing
- Bulk generation for entire classes
- Digital distribution to parents

### Fee Management
- Ghana-specific fee types (Tuition, PTA, ICT, etc.)
- Mobile Money integration (MTN, Vodafone, AirtelTigo)
- Paystack/Flutterwave payment gateway
- Payment tracking and receipts
- Fee defaulters reports
- SMS payment reminders

### Communications
- School-wide announcements
- Class-specific notices
- Parent-teacher messaging
- SMS notifications
- Email alerts
- Notice board

### Analytics & Reports
- Student performance analysis
- Class performance comparison
- Attendance statistics
- Fee collection reports
- Academic excellence lists
- Custom report generation

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.10 or higher
Redis (for caching and Celery)
Firebase project with Firestore
```

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ghana-school-saas.git
cd ghana-school-saas
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Firebase Setup**
   - Create a Firebase project at https://console.firebase.google.com/
   - Enable Firestore Database
   - Enable Storage
   - Download service account key JSON
   - Save as `serviceAccountKey.json` in project root

5. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your configuration
```

6. **Run Development Server**
```bash
python manage.py runserver
```

7. **Run Celery Worker** (separate terminal)
```bash
celery -A config worker -l info
```

8. **Access the Application**
   - Main app: http://localhost:8000
   - Super Admin: http://localhost:8000/super-admin/

## 📁 Project Structure

```
ghana_school_saas/
├── config/                 # Django project configuration
│   ├── settings/          # Environment-specific settings
│   ├── urls.py           # Main URL routing
│   ├── celery.py         # Celery configuration
│   └── firebase_config.py # Firebase integration
├── apps/
│   ├── tenants/          # Multi-tenancy system
│   ├── accounts/         # User authentication
│   ├── students/         # Student management
│   ├── teachers/         # Teacher management
│   ├── classes/          # Class management
│   ├── subjects/         # Subject management
│   ├── attendance/       # Attendance tracking
│   ├── grades/           # Grading system
│   ├── reportcards/      # Report card generation
│   ├── fees/             # Fee management
│   ├── communications/   # Messaging & notifications
│   ├── super_admin/      # Super admin portal
│   └── dashboard/        # User dashboards
├── templates/            # Django templates
├── static/              # CSS, JS, images
├── media/               # User uploads
└── docs/                # Documentation
```

## 🗄️ Database (Firestore)

The system uses Firebase Firestore with the following structure:

```
schools/                    # Tenant collection
  ├── {school_id}/
  │   ├── students/        # School-specific students
  │   ├── teachers/        # School-specific teachers
  │   ├── classes/         # School-specific classes
  │   ├── grades/          # Student grades
  │   ├── reportcards/     # Report cards
  │   ├── attendance/      # Attendance records
  │   └── fees/            # Fee records
  
users/                      # Global users collection
  └── {user_id}/
      ├── email
      ├── role
      └── school_id       # Links user to school
```

## 🎨 Technology Stack

- **Backend**: Django 5.0
- **Database**: Firebase Firestore (NoSQL)
- **Storage**: Firebase Storage
- **Frontend**: Django Templates + Tailwind CSS
- **Task Queue**: Celery + Redis
- **PDF Generation**: WeasyPrint
- **Payments**: Paystack, Flutterwave
- **SMS**: Hubtel, Arkesel
- **Deployment**: Google Cloud Platform / Heroku

## 🔐 Security Features

- ✅ Multi-tenant data isolation
- ✅ Role-based access control (RBAC)
- ✅ Password hashing (PBKDF2)
- ✅ CSRF protection
- ✅ XSS protection
- ✅ HTTPS enforcement (production)
- ✅ Session management
- ✅ Audit logging
- ✅ File upload validation
- ✅ Rate limiting

## 📱 Supported Ghana Education Levels

### Primary School
- Primary 1 (P1) to Primary 6 (P6)

### Junior High School (JHS)
- JHS 1, JHS 2, JHS 3
- BECE preparation

### Senior High School (SHS)
- SHS 1, SHS 2, SHS 3
- WASSCE preparation

## 💳 Subscription Plans

### Trial (Free)
- 14 days free trial
- Up to 50 students
- Up to 10 teachers
- Basic features

### Basic (GH₵ 200/month)
- Up to 200 students
- Up to 20 teachers
- SMS notifications
- Basic reporting

### Premium (GH₵ 500/month)
- Up to 1000 students
- Up to 100 teachers
- Mobile Money payments
- Advanced reporting
- Bulk operations

### Enterprise (GH₵ 1000/month)
- Unlimited students & teachers
- All features
- Priority support
- Custom branding
- API access

## 📊 Reports Available

1. **Student Reports**
   - Individual performance
   - Term-by-term progress
   - Attendance summary
   - Fee statement

2. **Class Reports**
   - Class performance
   - Subject-wise analysis
   - Attendance statistics
   - Top performers

3. **School Reports**
   - Overall performance
   - Enrollment statistics
   - Financial summary
   - Teacher statistics

4. **Report Cards**
   - Ghana-style terminal reports
   - PDF format
   - Bulk generation
   - Digital distribution

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 🚀 Deployment

### Google Cloud Platform

```bash
# Deploy to App Engine
gcloud app deploy

# Deploy Celery worker
gcloud app deploy worker.yaml
```

### Heroku

```bash
# Create app
heroku create ghana-school-saas

# Add Redis addon
heroku addons:create heroku-redis:hobby-dev

# Deploy
git push heroku main

# Run worker
heroku ps:scale worker=1
```

## 📖 Documentation

- [Project Structure](docs/PROJECT_STRUCTURE.md)
- [API Documentation](docs/API.md) (Coming soon)
- [User Guide](docs/USER_GUIDE.md) (Coming soon)
- [Developer Guide](docs/DEVELOPER_GUIDE.md) (Coming soon)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- Your Name - Initial work

## 🙏 Acknowledgments

- Ghana Education Service (GES) for education standards
- All Ghanaian teachers and school administrators who provided feedback
- Django and Firebase communities

## 📞 Support

For support, email support@yourschoolsaas.com or join our Slack channel.

## 🗺️ Roadmap

- [x] Multi-tenancy architecture
- [x] User authentication
- [ ] Student management (In Progress)
- [ ] Teacher management
- [ ] Attendance system
- [ ] Grading system
- [ ] Report card generation
- [ ] Fee management with Mobile Money
- [ ] SMS notifications
- [ ] Mobile apps (iOS/Android)
- [ ] AI-powered insights
- [ ] Biometric attendance

---

**Built with ❤️ for Ghanaian Schools**
