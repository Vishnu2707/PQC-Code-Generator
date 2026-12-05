from pathlib import Path
import os

# ---------------------------------------------------------
# BASE PATH
# ---------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------
# CORE SECURITY
# ---------------------------------------------------------

# SECRET KEY — secure in production
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "dev-unsafe-secret-key-change-me"
)

# DEBUG — disabled in production
DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() == "true"

# # Allowed hosts (Render provides YOUR-SITE.onrender.com)
# ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "*").split(",")

ALLOWED_HOSTS = [
    # 1. The root domain
    'pqcarcade.com',

    # 2. The www subdomain
    'www.pqcarcade.com',

    # 3. The original Render subdomain (optional, but good for health checks)
    'pqc-code-generator.onrender.com',

    '127.0.0.1',  # The specific IP address you are seeing in the browser
    'localhost'
]

# CSRF for Render domains
CSRF_TRUSTED_ORIGINS = [
    "https://*.onrender.com",
]


# ---------------------------------------------------------
# APPLICATIONS
# ---------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "core",
]


# ---------------------------------------------------------
# MIDDLEWARE
# ---------------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # MUST be here
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ---------------------------------------------------------
# URLS + WSGI
# ---------------------------------------------------------

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"


# ---------------------------------------------------------
# TEMPLATES
# ---------------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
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


# ---------------------------------------------------------
# DATABASE (SQLite is fine for Render)
# ---------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("PQC_DATABASE_PATH", BASE_DIR / "db.sqlite3"),
    }
}


# ---------------------------------------------------------
# PASSWORD VALIDATION
# ---------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ---------------------------------------------------------
# INTERNATIONALIZATION
# ---------------------------------------------------------

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------
# STATIC FILES (Render + WhiteNoise)
# ---------------------------------------------------------

STATIC_URL = "/static/"

# Your development static files
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

# Where static files will be collected for production
STATIC_ROOT = BASE_DIR / "staticfiles"

# WhiteNoise static file compression + hashing
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}



# ---------------------------------------------------------
# DEFAULT PRIMARY KEY FIELD TYPE
# ---------------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Set PQC_DATABASE_PATH to a database on a persistent disk before issuing public credentials.
LAB_CREDENTIALS_ENABLED = DEBUG or bool(os.environ.get("PQC_DATABASE_PATH"))
