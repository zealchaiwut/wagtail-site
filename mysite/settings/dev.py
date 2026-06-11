from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-y66ui_7-_%$xh9+5-knr^k#n6wtx9v&^*xp6u$hn*i4+8d!xvl"

# SECURITY WARNING: define the correct hosts in production!
ALLOWED_HOSTS = ["*"]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "wagtail_local",
        "USER": "chaiwutchaianuchittrakul",
        "PASSWORD": "",
        "HOST": "localhost",
        "PORT": "5432",
    }
}


try:
    from .local import *
except ImportError:
    pass
