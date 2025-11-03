release: python manage.py migrate && python manage.py collectstatic --noinput
web: mkdir -p staticfiles && gunicorn data_dashboard.wsgi --log-file -
