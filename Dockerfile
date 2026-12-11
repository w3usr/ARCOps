# One image for the web server and the scheduled jobs (#25). The web server is the default
# command; a job runs as `python manage.py <job>`, and a release runs `python manage.py migrate`
# before the new web servers start. A new installation then runs `python manage.py club_import`
# once, for its access levels, credentials and agreements (technical addendum A36); never on an
# installation that has its club, whose settings it would write over. Everything variable comes
# from the environment (TR-19): SECRET_KEY, FIELD_ENCRYPTION_KEY, ALLOWED_HOSTS, the mail relay
# (EMAIL_HOST, EMAIL_PORT, EMAIL_USE_TLS=1, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD) and the rest, as
# config/settings/ reads them. Behind a proxy that overwrites a header with the visitor's
# address, CLIENT_IP_HEADER names it; until then the connection's own address is used, as a
# visitor could forge any header. Uploads and the SQLite file live under VAR_DIR, which must be
# a volume to outlive the container.
FROM python:3.13-slim

# WeasyPrint's libraries and a font for the agreement PDFs (TR-10), as on a server.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b libharfbuzz-subset0 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=config.settings.prod \
    VAR_DIR=/app/var \
    PORT=8000 \
    CLIENT_IP_HEADER=

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Static files and the club's words for a dependency's strings (TR-45) are built into the image.
# The production settings refuse to load without a secret key and a Fernet key, so this step
# gets throwaway ones that end with it.
RUN SECRET_KEY=build-only \
    FIELD_ENCRYPTION_KEY="$(python -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')" \
    sh -c 'python manage.py collectstatic --noinput && python manage.py compile_locale'

# A home, so fontconfig has a cache directory it can write to.
RUN useradd --system --create-home arcops && install -d -o arcops "$VAR_DIR"
USER arcops

EXPOSE 8000
# gunicorn binds to 0.0.0.0:$PORT when PORT is set; the options are a server's (TR-3).
CMD ["gunicorn", "config.wsgi:application", "--workers", "2", "--timeout", "60", \
     "--graceful-timeout", "20", "--error-logfile", "-", "--capture-output", \
     "--no-control-socket"]
