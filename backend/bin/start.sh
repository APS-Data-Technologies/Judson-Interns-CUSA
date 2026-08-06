#!/usr/bin/env bash
# Production start command for Railway (Story 0.3).
#
# Runs on every deploy, in order:
#   1. collectstatic — WhiteNoise needs this to have already run once per
#      deploy; safe to re-run (idempotent).
#   2. migrate — safe to re-run against an already-migrated DB (idempotent);
#      this is how schema changes actually reach staging on every deploy.
#   3. gunicorn — the actual app server. $PORT is injected by Railway.
#
# set -e: if collectstatic or migrate fails, the deploy should fail loudly,
# not silently start serving a broken/un-migrated app.
set -e

python manage.py collectstatic --noinput
python manage.py migrate --noinput

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers 2 \
  --log-file -
