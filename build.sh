#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py createsuperuser --no-input || true

# ⚠️ LÍNEA TEMPORAL: resetea la contraseña del admin en cada deploy.
# BORRAR después de recuperar el acceso.
python manage.py shell -c "import os; from django.contrib.auth import get_user_model; U=get_user_model(); u=U.objects.get(username=os.environ['DJANGO_SUPERUSER_USERNAME']); u.set_password(os.environ['DJANGO_SUPERUSER_PASSWORD']); u.save(); print('PASSWORD RESET OK')"