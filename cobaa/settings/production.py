from .base import *

# Detect environment
IS_AZURE = 'WEBSITE_HOSTNAME' in os.environ
DEBUG = not IS_AZURE  # Debug on for local, off for Azure

# Host configuration
if IS_AZURE:
    ALLOWED_HOSTS = [os.environ['WEBSITE_HOSTNAME'], 'cobaa.library.ohio.gov']
    CSRF_TRUSTED_ORIGINS = [
        'https://' + os.environ['WEBSITE_HOSTNAME'],
        'https://cobaa.library.ohio.gov'
    ]
    # HTTPS-only cookies. (HTTP->HTTPS redirect is done by App Service "HTTPS Only".)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # Tell browsers to use HTTPS only. Start short (1 hour); raise to 31536000 (1 year)
    # once confirmed nothing breaks. Browsers remember this for the full duration.
    SECURE_HSTS_SECONDS = 3600
else:
    ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
    CSRF_TRUSTED_ORIGINS = ['http://127.0.0.1', 'http://localhost']

CLOUDINARY_STORAGE = {
    'CLOUD_NAME': os.environ['CLOUDINARY_CLOUD_NAME'],
    'API_KEY': os.environ['CLOUDINARY_API_KEY'],
    'API_SECRET': os.environ['CLOUDINARY_API_SECRET'],
}

# Database configuration
if IS_AZURE:
    db_name = '/mnt/database/db.sqlite3'
else:
    db_name = BASE_DIR / 'db.sqlite3'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': db_name,
        'OPTIONS': {
            'timeout': 15,
            'transaction_mode': 'IMMEDIATE',
            'init_command': '''
                PRAGMA journal_mode=DELETE;
                PRAGMA synchronous=FULL;
                PRAGMA cache_size=-64000;
                PRAGMA temp_store=MEMORY;
                PRAGMA optimize;
            '''
        }
    }
}
