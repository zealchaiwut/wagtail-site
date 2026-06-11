# Wagtail Site

A Django + Wagtail CMS site with News, Laws & Regulations, and Search apps.

- **Django** 6.0.4
- **Wagtail** 7.3.1
- **Python** 3.12+

## Project Structure

```
wagtail-site/
├── mysite/      # Project config, settings, urls, base templates
├── home/        # HomePage with quick-link buttons
├── news/        # News & Updates (EN/TH bilingual pages, tags, attachments)
├── reg/         # Laws & Regulations (EN/TH bilingual pages, tags, attachments)
├── search/      # Custom search view
├── manage.py
└── requirements.txt
```

## Quick Start

### 1. Create a virtual environment and install dependencies

```bash
cd wagtail-site
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up the database

Development uses **SQLite** by default (no extra setup needed). Create the database schema by applying migrations:

```bash
python manage.py migrate
```

This creates `db.sqlite3` in the project root with all Django, Wagtail, and app tables.

If you change any models later, generate and apply new migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

#### Production database (PostgreSQL)

Production settings (`mysite/settings/production.py`) read the database from the `DATABASE_URL` environment variable:

```bash
export DJANGO_SETTINGS_MODULE=mysite.settings.production
export DATABASE_URL=postgres://USER:PASSWORD@HOST:5432/DBNAME
python manage.py migrate
```

### 3. Create an admin user

```bash
python manage.py createsuperuser
```

Follow the prompts for username, email, and password. This account logs in to the Wagtail admin.

### 4. Run the development server

```bash
python manage.py runserver
```

- Site: <http://localhost:8000/>
- Wagtail admin: <http://localhost:8000/admin/> (log in with the superuser you created)

## Other Useful Commands

```bash
python manage.py collectstatic      # Collect static files (needed for production)
python manage.py update_index       # Rebuild the Wagtail search index
python manage.py test               # Run tests
```

## Settings

Settings are layered in `mysite/settings/`:

| File | Purpose |
|---|---|
| `base.py` | Shared config for all environments |
| `dev.py` | `DEBUG=True`, console email backend, imports `local.py` for personal overrides |
| `production.py` | PostgreSQL via `DATABASE_URL`, proxy headers, `CSRF_TRUSTED_ORIGINS` |

`DJANGO_SETTINGS_MODULE` defaults to `mysite.settings.dev`.

## Production (Gunicorn)

```bash
gunicorn mysite.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 4 --worker-class gthread
```

## Docker

```bash
docker build --platform linux/amd64 -t wagtail-app:latest .
docker run -p 8000:8000 wagtail-app:latest
```

## References

### Wagtail official documentation

- [Wagtail documentation](https://docs.wagtail.org/en/stable/) — main reference
- [Getting started tutorial](https://docs.wagtail.org/en/stable/getting_started/tutorial.html)
- [Page models](https://docs.wagtail.org/en/stable/topics/pages.html)
- [Writing templates](https://docs.wagtail.org/en/stable/topics/writing_templates.html)
- [Snippets](https://docs.wagtail.org/en/stable/topics/snippets/index.html)
- [Search](https://docs.wagtail.org/en/stable/topics/search/index.html)
- [Images](https://docs.wagtail.org/en/stable/topics/images.html)
- [Documents](https://docs.wagtail.org/en/stable/advanced_topics/documents/index.html)
- [Hooks reference](https://docs.wagtail.org/en/stable/reference/hooks.html)
- [Deployment](https://docs.wagtail.org/en/stable/deployment/index.html)

### Django documentation

- [Django documentation](https://docs.djangoproject.com/en/6.0/)
- [Migrations](https://docs.djangoproject.com/en/6.0/topics/migrations/)
- [Settings](https://docs.djangoproject.com/en/6.0/topics/settings/)
