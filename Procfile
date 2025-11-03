release: python manage.py migrate && python manage.py collectstatic --noinput
web: mkdir -p static staticfiles && gunicorn data_dashboard.wsgi --log-file -
