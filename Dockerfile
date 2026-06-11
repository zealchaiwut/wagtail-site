# Use an official Python runtime based on Debian 12 "bookworm"
FROM --platform=linux/amd64 python:3.12-slim-bookworm

# 1. Create the user
RUN useradd -m wagtail

# 2. Install system packages
RUN apt-get update --yes --quiet && apt-get install --yes --quiet --no-install-recommends \
    build-essential \
    libpq-dev \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libwebp-dev \
 && rm -rf /var/lib/apt/lists/*

# 3. Setup working directory
WORKDIR /app

# 4. Install requirements (as root)
COPY requirements.txt /
RUN pip install --no-cache-dir "gunicorn==22.0.0" && \
    pip install --no-cache-dir -r /requirements.txt

# 5. Copy code
COPY . .

# 6. FIX ALL PERMISSIONS AS ROOT
# We create the static/media folders and chown everything in one layer.
RUN mkdir -p /app/static /app/media /home/wagtail && \
    chown -R wagtail:wagtail /app /home/wagtail /usr/local/lib/python3.12/site-packages

# 7. Set environment variables
ENV HOME=/tmp \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    DJANGO_SETTINGS_MODULE=mysite.settings.production

# 8. RUN COLLECTSTATIC AS ROOT (To avoid the Permission Denied error)
# This ensures files are written correctly. Ownership is already set by the previous step.
RUN python manage.py collectstatic --noinput --clear

# 9. SWITCH TO USER FOR RUNTIME ONLY
USER wagtail

# 10. Final Execution Command
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn \
    --bind 0.0.0.0:8000 \
    --log-level debug \
    --workers 2 \
    --threads 4 \
    --worker-class gthread \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    --capture-output \
    --enable-stdio-inheritance \
    --chdir /app mysite.wsgi:application"]
