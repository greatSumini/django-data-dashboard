from django.contrib import admin
from .models import DepartmentKPI, Publication, ResearchProjectExpense, Student


@admin.register(DepartmentKPI)
class DepartmentKPIAdmin(admin.ModelAdmin):
    list_display = ['evaluation_year', 'college', 'department', 'employment_rate']
    list_filter = ['evaluation_year', 'college']
    search_fields = ['department']


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ['publication_id', 'title', 'department', 'published_date']
    list_filter = ['department', 'journal_rank']
    search_fields = ['title', 'primary_author']


@admin.register(ResearchProjectExpense)
class ResearchProjectExpenseAdmin(admin.ModelAdmin):
    list_display = ['execution_id', 'project_name', 'department', 'expense_amount']
    list_filter = ['department', 'status']
    search_fields = ['project_name', 'research_director']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'name', 'department', 'grade', 'academic_status']
    list_filter = ['department', 'academic_status', 'course']
    search_fields = ['student_id', 'name']
