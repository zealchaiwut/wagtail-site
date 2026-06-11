import os
import urllib.parse
from .base import *

# 1. Force DEBUG to True for now so you see the error page instead of a 400
DEBUG = True

# Database — read from DATABASE_URL env var set in the Kubernetes deployment
_db_url = os.environ.get('DATABASE_URL', '')
if _db_url:
    _parsed = urllib.parse.urlparse(_db_url)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': _parsed.path.lstrip('/'),
            'USER': _parsed.username,
            'PASSWORD': _parsed.password,
            'HOST': _parsed.hostname,
            'PORT': _parsed.port or '5432',
        }
    }

# 2. Allow everything for initial connection testing
ALLOWED_HOSTS = ['*']

# 3. Handle Proxy Headers (Crucial for IBM Nginx)
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# 4. Fix CSRF (The usual silent 400 killer)
CSRF_TRUSTED_ORIGINS = [
    "https://wagtail.mycluster-jp-tok-1-bx2-4x-a8fd6d2a2463aad636c736bb6b7a13a1-0000.jp-tok.containers.appdomain.cloud",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

SECRET_KEY = "wagtail-secret-key-12345"