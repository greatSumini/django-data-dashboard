release: python manage.py migrate && python manage.py collectstatic --noinput
web: gunicorn data_dashboard.wsgi --log-file -
