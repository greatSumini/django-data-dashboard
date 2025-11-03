from django.urls import path
from . import views

app_name = 'dashboards'

urlpatterns = [
    path('main/', views.main_dashboard_view, name='main'),
]
