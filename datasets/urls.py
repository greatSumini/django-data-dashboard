from django.urls import path
from . import views
from . import views_crud

app_name = 'datasets'

urlpatterns = [
    # 데이터 업로드
    path('upload/', views.upload_view, name='upload'),

    # DepartmentKPI CRUD
    path('department-kpi/', views_crud.DepartmentKPIListView.as_view(), name='department_kpi_list'),
    path('department-kpi/create/', views_crud.DepartmentKPICreateView.as_view(), name='department_kpi_create'),
    path('department-kpi/<int:pk>/edit/', views_crud.DepartmentKPIUpdateView.as_view(), name='department_kpi_edit'),
    path('department-kpi/<int:pk>/delete/', views_crud.DepartmentKPIDeleteView.as_view(), name='department_kpi_delete'),

    # Publication CRUD
    path('publications/', views_crud.PublicationListView.as_view(), name='publication_list'),
    path('publications/create/', views_crud.PublicationCreateView.as_view(), name='publication_create'),
    path('publications/<str:pk>/edit/', views_crud.PublicationUpdateView.as_view(), name='publication_edit'),
    path('publications/<str:pk>/delete/', views_crud.PublicationDeleteView.as_view(), name='publication_delete'),

    # ResearchProjectExpense CRUD
    path('research-expenses/', views_crud.ResearchExpenseListView.as_view(), name='research_expense_list'),
    path('research-expenses/create/', views_crud.ResearchExpenseCreateView.as_view(), name='research_expense_create'),
    path('research-expenses/<str:pk>/edit/', views_crud.ResearchExpenseUpdateView.as_view(), name='research_expense_edit'),
    path('research-expenses/<str:pk>/delete/', views_crud.ResearchExpenseDeleteView.as_view(), name='research_expense_delete'),

    # Student CRUD
    path('students/', views_crud.StudentListView.as_view(), name='student_list'),
    path('students/create/', views_crud.StudentCreateView.as_view(), name='student_create'),
    path('students/<str:pk>/edit/', views_crud.StudentUpdateView.as_view(), name='student_edit'),
    path('students/<str:pk>/delete/', views_crud.StudentDeleteView.as_view(), name='student_delete'),
]
