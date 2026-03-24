#!/bin/bash
set -e

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   LSTM Market Predictor — Docker Startup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Wait for the DB to be reachable (useful if switching to Postgres later)
if [ -n "$DB_HOST" ] && [ -n "$DB_PORT" ]; then
    echo "→ Waiting for database at $DB_HOST:$DB_PORT ..."
    while ! nc -z "$DB_HOST" "$DB_PORT"; do
        sleep 0.5
    done
    echo "✓ Database reachable"
fi

# Apply migrations
echo "→ Running migrations..."
python manage.py makemigrations predictor --noinput
python manage.py migrate --noinput
echo "✓ Migrations done"

# Create a default superuser if env vars are provided
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    python manage.py createsuperuser \
        --noinput \
        --username "$DJANGO_SUPERUSER_USERNAME" \
        --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" 2>/dev/null || true
    echo "✓ Superuser ready"
fi

echo ""
echo "✅  Starting server on http://0.0.0.0:8000"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

exec python manage.py runserver 0.0.0.0:8000
