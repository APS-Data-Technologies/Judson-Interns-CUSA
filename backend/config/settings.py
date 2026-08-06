"""
Django settings for the CampusUSA Hackathon-to-Placement Pipeline Tracker.

Deliberately environment-driven throughout (Story 0.1 / Deliverable D3) —
the same settings module runs unmodified in local dev, CI, and Railway
staging. Nothing here should branch on "am I in production" via a Python
if-statement; every difference between environments is an env var.

See docs/01_Architecture_Overview.md for the rationale behind this
single-settings-file approach (no settings/local.py vs settings/prod.py
split) and the Token Auth decision that Story 1.1 wires up on top of this.
"""

from pathlib import Path

import environ

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
)
# .env is read locally; on Railway, real env vars are injected directly and
# this call is a harmless no-op if no .env file is present there.
environ.Env.read_env(BASE_DIR / ".env")

# SECURITY WARNING: keep the secret key used in production secret!
# No fallback default here on purpose — a missing SECRET_KEY should fail
# loudly at startup, never silently run with a known, insecure value.
SECRET_KEY = env("SECRET_KEY")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env("DEBUG")

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
# Staging note (Story 0.3): Railway assigns your subdomain only after first
# deploy, so it can't be hardcoded ahead of time. Use Django's leading-dot
# wildcard syntax in the Railway env var instead, e.g.:
#   ALLOWED_HOSTS=.up.railway.app
# — this matches any *.up.railway.app subdomain. Switch to the exact
# hostname once you attach a custom domain.


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",
    "django_filters",
    # Local apps — added story-by-story as each domain is implemented.
    "accounts",  # Story 1.1/1.2: auth, roles, Profile
    "universities",  # Epic 2: University/MoU, HackathonCohort
    "students",  # Epic 3: Student, StageEvent, StageTransitionService
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise serves static files (incl. Django admin's own CSS/JS) with
    # DEBUG=False — without it, /admin/ renders completely unstyled on
    # Railway staging. Sits directly after SecurityMiddleware per WhiteNoise's
    # own placement guidance.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # CorsMiddleware must sit as high as practical, and before CommonMiddleware.
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases
# A single DATABASE_URL env var drives this in every environment —
# local dev, CI, and Railway staging all just set that one variable.
DATABASES = {
    "default": env.db("DATABASE_URL"),
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"  # noqa: E501
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = "static/"
# collectstatic (run on every deploy — see bin/start.sh) writes here;
# WhiteNoise serves directly from this directory in production.
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        # Compressed + hashed filenames for cache-busting, with a manifest
        # so WhiteNoise doesn't need to touch the filesystem per-request.
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# CORS
# Comma-separated list via env; defaults to the local Vite dev server only.
# Story 1.1 revisits this once real authenticated requests are in play.
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:5173"],
)

# Staging convenience only (Story 0.3): the frontend's Railway subdomain
# isn't known until it's first deployed, so CORS_ALLOWED_ORIGINS' exact-match
# list can't be pre-filled with it. CORS_ALLOWED_ORIGIN_REGEXES lets staging
# temporarily allow any *.up.railway.app origin. Empty by default (no effect
# on local dev or CI). Once the frontend's real staging URL is known, prefer
# adding it to CORS_ALLOWED_ORIGINS exactly and dropping this regex —
# tracked in docs/07_Railway_Deployment_Runbook.md, step 6.
CORS_ALLOWED_ORIGIN_REGEXES = env.list("CORS_ALLOWED_ORIGIN_REGEXES", default=[])


# Django REST Framework
# TokenAuthentication added in Story 1.1 — this is the locked auth decision
# (see docs/01_Architecture_Overview.md). Pagination added in Epic 2,
# alongside the first real list endpoints (University/Cohort).
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
}
