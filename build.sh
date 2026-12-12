#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py createsuperuser --no-input || true

# LÍNEA TEMPORAL: garantiza que el admin exista con la contraseña de la variable.
# BORRAR después de recuperar el acceso.
python manage.py shell -c "import os; from django.contrib.auth import get_user_model; U=get_user_model(); username=os.environ['DJANGO_SUPERUSER_USERNAME']; user, created = U.objects.get_or_create(username=username, defaults={'email': os.environ.get('DJANGO_SUPERUSER_EMAIL', '')}); user.set_password(os.environ['DJANGO_SUPERUSER_PASSWORD']); user.is_staff=True; user.is_superuser=True; user.save(); print(f'PASSWORD RESET OK for {username} (created={created})')"