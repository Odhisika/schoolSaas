"""
Ghana School Management SaaS - Base Settings
"""
import os
from pathlib import Path
from decouple import config, Csv

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Security
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party apps
    'crispy_forms',
    'crispy_tailwind',
    'corsheaders',
    
    # Local apps
    'apps.tenants',
    'apps.accounts',
    'apps.students',
    'apps.teachers',
    'apps.classes',
    'apps.subjects',
    'apps.attendance',
    'apps.grades',
    'apps.reportcards',
    'apps.timetable',
    'apps.fees',
    'apps.communications',
    'apps.super_admin',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.super_admin.middleware.MaintenanceModeMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.tenants.middleware.TenantMiddleware',  # Custom tenant middleware
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.tenants.context_processors.tenant_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Accra'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Crispy Forms
CRISPY_ALLOWED_TEMPLATE_PACKS = 'tailwind'
CRISPY_TEMPLATE_PACK = 'tailwind'

# Database Configuration
# SQLite for development, PostgreSQL for production
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Firebase Configuration (Optional - for file storage only)
FIREBASE_CREDENTIALS_PATH = config('FIREBASE_CREDENTIALS_PATH', default='')
FIREBASE_PROJECT_ID = config('FIREBASE_PROJECT_ID', default='')
FIREBASE_STORAGE_BUCKET = config('FIREBASE_STORAGE_BUCKET', default='')

# Payment Configuration
PAYSTACK_SECRET_KEY = config('PAYSTACK_SECRET_KEY', default='')
PAYSTACK_PUBLIC_KEY = config('PAYSTACK_PUBLIC_KEY', default='')
PAYSTACK_CALLBACK_URL = config('PAYSTACK_CALLBACK_URL', default='')

# SMS Configuration
SMS_PROVIDER = config('SMS_PROVIDER', default='hubtel')
HUBTEL_CLIENT_ID = config('HUBTEL_CLIENT_ID', default='')
HUBTEL_CLIENT_SECRET = config('HUBTEL_CLIENT_SECRET', default='')
HUBTEL_SENDER_ID = config('HUBTEL_SENDER_ID', default='SchoolSMS')

# Email Configuration
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@schoolmanager.com')

# Redis and Celery
REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE

# Session Configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = config('SESSION_COOKIE_AGE', default=86400, cast=int)
SESSION_EXPIRE_AT_BROWSER_CLOSE = config('SESSION_EXPIRE_AT_BROWSER_CLOSE', default=True, cast=bool)
SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=False, cast=bool)
CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=False, cast=bool)

# Cache Configuration
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Login URLs
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'dashboard:index'
LOGOUT_REDIRECT_URL = 'accounts:login'

# Application Settings
APP_NAME = config('APP_NAME', default='Ghana School Manager')
SUPER_ADMIN_EMAIL = config('SUPER_ADMIN_EMAIL', default='admin@schoolmanager.com')
FREE_TRIAL_DAYS = config('FREE_TRIAL_DAYS', default=14, cast=int)

# File Upload Settings
MAX_UPLOAD_SIZE = config('MAX_UPLOAD_SIZE', default=5242880, cast=int)  # 5MB
ALLOWED_IMAGE_TYPES = ['jpg', 'jpeg', 'png', 'gif']
ALLOWED_DOCUMENT_TYPES = ['pdf', 'doc', 'docx', 'xls', 'xlsx']

# Ghana-specific Settings
GHANA_REGIONS = [
    ('Greater Accra', 'Greater Accra'),
    ('Ashanti', 'Ashanti'),
    ('Western', 'Western'),
    ('Central', 'Central'),
    ('Eastern', 'Eastern'),
    ('Volta', 'Volta'),
    ('Northern', 'Northern'),
    ('Upper East', 'Upper East'),
    ('Upper West', 'Upper West'),
    ('Brong Ahafo', 'Brong Ahafo'),
]

GHANA_GRADING_SYSTEMS = {
    'primary_jhs': [
        ('A1', 'Excellent (80-100%)'),
        ('B2', 'Very Good (70-79%)'),
        ('B3', 'Good (65-69%)'),
        ('C4', 'Credit (60-64%)'),
        ('C5', 'Credit (55-59%)'),
        ('C6', 'Credit (50-54%)'),
        ('D7', 'Pass (45-49%)'),
        ('E8', 'Pass (40-44%)'),
        ('F9', 'Fail (0-39%)'),
    ],
    'shs': [
        ('A1', 'Excellent (80-100)'),
        ('B2', 'Very Good (70-79)'),
        ('B3', 'Good (65-69)'),
        ('C4', 'Credit (60-64)'),
        ('C5', 'Credit (55-59)'),
        ('C6', 'Credit (50-54)'),
        ('D7', 'Pass (45-49)'),
        ('E8', 'Pass (40-44)'),
        ('F9', 'Fail (0-39)'),
    ]
}

# School Types
SCHOOL_TYPES = [
    ('primary', 'Primary School'),
    ('jhs', 'Junior High School'),
    ('shs', 'Senior High School'),
    ('combined', 'Combined School'),
]

# Academic Terms
ACADEMIC_TERMS = [
    ('first_term', 'First Term (Sep-Dec)'),
    ('second_term', 'Second Term (Jan-Apr)'),
    ('third_term', 'Third Term (May-Jul)'),
]

# Subscription Plans
SUBSCRIPTION_PLANS = {
    'trial': {
        'name': 'Free Trial',
        'price': 0,
        'duration_days': FREE_TRIAL_DAYS,
        'max_students': 50,
        'max_teachers': 10,
        'features': ['basic_reporting', 'attendance', 'grades']
    },
    'basic': {
        'name': 'Basic Plan',
        'price': 200,  # GHS per month
        'duration_days': 30,
        'max_students': 200,
        'max_teachers': 20,
        'features': ['basic_reporting', 'attendance', 'grades', 'sms_notifications']
    },
    'premium': {
        'name': 'Premium Plan',
        'price': 500,
        'duration_days': 30,
        'max_students': 1000,
        'max_teachers': 100,
        'features': ['advanced_reporting', 'attendance', 'grades', 'sms_notifications', 
                    'mobile_money_payments', 'timetable', 'bulk_operations']
    },
    'enterprise': {
        'name': 'Enterprise Plan',
        'price': 1000,
        'duration_days': 30,
        'max_students': -1,  # Unlimited
        'max_teachers': -1,
        'features': ['all_features', 'priority_support', 'custom_branding', 'api_access']
    }
}

# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
