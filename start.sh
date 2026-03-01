#!/bin/bash
echo "🚀 Starting Hireon AI Interview Platform..."

# Load .env if it exists
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

# Run migrations
echo "📦 Running migrations..."
python manage.py makemigrations 2>/dev/null
python manage.py migrate

# Setup initial data
echo "⚙️  Setting up initial data..."
python manage.py setup_hireon

# Collect static files (optional for dev)
# python manage.py collectstatic --noinput

echo "✅ Ready! Starting server at http://127.0.0.1:8000"
echo "   Admin: admin@hireon.com / admin123"
python manage.py runserver
