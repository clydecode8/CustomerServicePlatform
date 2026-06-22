#!/bin/sh

# Run database migrations
python manage.py makemigrations
python manage.py migrate

# Execute the command passed to the container
exec "$@"