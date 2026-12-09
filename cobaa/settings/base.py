import os
from pathlib import Path

ADMINS = [('David W. Green', 'dgreen@library.ohio.gov',)]

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/3.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ['SECRET_KEY']

# Application definition

INSTALLED_APPS = [
    'whitenoise.runserver_nostatic',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # 'cloudinary_storage',
    # 'cloudinary',
    'django_bootstrap5',
    'django_filters',
    'cart.apps.CartConfig',
    'books.apps.BooksConfig',
    'pdf.apps.PdfConfig',
    'orders.apps.OrdersConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware', ]

ROOT_URLCONF = 'cobaa.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates']
        ,
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'cart.context_processors.cart',
                'cart.context_processors.saved_list',
            ],
        },
    },
]

WSGI_APPLICATION = 'cobaa.wsgi.application'

# Password validation
# https://docs.djangoproject.com/en/3.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/3.2/topics/i18n/
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/New_York'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/3.2/howto/static-files/

STATIC_URL = '/static/'
STATIC_ROOT = Path(BASE_DIR / 'static')
STATICFILES_DIRS = [Path(BASE_DIR / 'assets')]

# Default Cloudinary storage
# DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.RawMediaCloudinaryStorage'

# Default primary key field type
# https://docs.djangoproject.com/en/3.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Bootstrap 5 Settings
BOOTSTRAP5 = {
    'server_side_validation': False,
    'success_css_class': ''
}

# Cart Settings
CART_SESSION_ID = 'cart'

# Cookie Settings
SESSION_COOKIE_AGE = 15780000

# Django-Filter Settings
FILTERS_EMPTY_CHOICE_LABEL = 'All Books'

# Admin URL: set DJANGO_ADMIN_URL in the App Service settings to a hard-to-guess path
# (e.g. "manage-7f3k9q/") so scanners probing /admin/ don't find the login page.
ADMIN_URL = (os.environ.get('DJANGO_ADMIN_URL', '').strip('/') or 'admin') + '/'

# Logging: don't log "Not Found" warnings for 404s (mostly bots probing paths like
# /phpmyadmin or /wp-login.php). Real errors (5xx) are still logged.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'skip_404': {
            '()': 'django.utils.log.CallbackFilter',
            'callback': lambda record: getattr(record, 'status_code', None) != 404,
        },
    },
    'loggers': {
        'django.request': {
            'filters': ['skip_404'],
        },
    },
}
