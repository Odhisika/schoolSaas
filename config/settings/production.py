"""
Production Settings
"""
from .base import *
import dj_database_url

DEBUG = False

# Database - PostgreSQL
DATABASES['default'] = dj_database_url.config(
    default=config('DATABASE_URL', default=''),
    conn_max_age=600
)

# If DATABASE_URL not provided, keep SQLite
if not DATABASES['default']:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Security Settings
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_HTTPONLY = True

# CORS Settings
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='', cast=Csv())

# Cache with Redis
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'school_saas',
        'TIMEOUT': 300,
    }
}

# Logging
LOGGING['handlers']['file']['filename'] = '/var/log/school_saas/django.log'

# Admin email for error notifications
ADMINS = [
    ('Admin', SUPER_ADMIN_EMAIL),
]

MANAGERS = ADMINS
