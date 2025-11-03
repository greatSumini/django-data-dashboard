"""
CRUD Views for all models
"""
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.db.models import Q
from accounts.decorators import admin_required
from django.utils.decorators import method_decorator
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from datasets.forms import DepartmentKPIForm, PublicationForm, ResearchProjectExpenseForm, StudentForm


# =====================================
# DepartmentKPI CRUD Views
# =====================================

@method_decorator(admin_required, name='dispatch')
class DepartmentKPIListView(ListView):
    """학과 KPI 목록 조회"""
    model = DepartmentKPI
    template_name = 'datasets/department_kpi_list.html'
    context_object_name = 'kpis'
    paginate_by = 20
    ordering = ['-evaluation_year', 'department']

    def get_queryset(self):
        queryset = super().get_queryset()

        # 검색 기능
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(department__icontains=search_query) |
                Q(college__icontains=search_query)
            )

        # 연도 필터
        year = self.request.GET.get('year', '')
        if year:
            queryset = queryset.filter(evaluation_year=year)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['year_filter'] = self.request.GET.get('year', '')
        # 연도 목록 for 필터
        context['available_years'] = DepartmentKPI.objects.values_list(
            'evaluation_year', flat=True
        ).distinct().order_by('-evaluation_year')
        return context


@method_decorator(admin_required, name='dispatch')
class DepartmentKPICreateView(CreateView):
    """학과 KPI 생성"""
    model = DepartmentKPI
    form_class = DepartmentKPIForm
    template_name = 'datasets/department_kpi_form.html'
    success_url = reverse_lazy('datasets:department_kpi_list')

    def form_valid(self, form):
        messages.success(self.request, '학과 KPI가 성공적으로 생성되었습니다.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '입력 데이터를 확인해주세요.')
        return super().form_invalid(form)


@method_decorator(admin_required, name='dispatch')
class DepartmentKPIUpdateView(UpdateView):
    """학과 KPI 수정"""
    model = DepartmentKPI
    form_class = DepartmentKPIForm
    template_name = 'datasets/department_kpi_form.html'
    success_url = reverse_lazy('datasets:department_kpi_list')

    def form_valid(self, form):
        messages.success(self.request, '학과 KPI가 성공적으로 수정되었습니다.')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class DepartmentKPIDeleteView(DeleteView):
    """학과 KPI 삭제"""
    model = DepartmentKPI
    template_name = 'datasets/confirm_delete.html'
    success_url = reverse_lazy('datasets:department_kpi_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = '학과 KPI'
        context['cancel_url'] = 'datasets:department_kpi_list'
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(request, '학과 KPI가 성공적으로 삭제되었습니다.')
        return super().delete(request, *args, **kwargs)


# =====================================
# Publication CRUD Views
# =====================================

@method_decorator(admin_required, name='dispatch')
class PublicationListView(ListView):
    """논문 목록 조회"""
    model = Publication
    template_name = 'datasets/publication_list.html'
    context_object_name = 'publications'
    paginate_by = 20
    ordering = ['-published_date']

    def get_queryset(self):
        queryset = super().get_queryset()

        # 검색 기능
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(primary_author__icontains=search_query) |
                Q(department__icontains=search_query)
            )

        # 저널 등급 필터
        journal_rank = self.request.GET.get('journal_rank', '')
        if journal_rank:
            queryset = queryset.filter(journal_rank=journal_rank)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['journal_rank_filter'] = self.request.GET.get('journal_rank', '')
        # 저널 등급 목록 for 필터
        context['available_ranks'] = Publication.objects.values_list(
            'journal_rank', flat=True
        ).distinct().exclude(journal_rank__isnull=True)
        return context


@method_decorator(admin_required, name='dispatch')
class PublicationCreateView(CreateView):
    """논문 생성"""
    model = Publication
    form_class = PublicationForm
    template_name = 'datasets/publication_form.html'
    success_url = reverse_lazy('datasets:publication_list')

    def form_valid(self, form):
        messages.success(self.request, '논문이 성공적으로 생성되었습니다.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '입력 데이터를 확인해주세요.')
        return super().form_invalid(form)


@method_decorator(admin_required, name='dispatch')
class PublicationUpdateView(UpdateView):
    """논문 수정"""
    model = Publication
    form_class = PublicationForm
    template_name = 'datasets/publication_form.html'
    success_url = reverse_lazy('datasets:publication_list')

    def form_valid(self, form):
        messages.success(self.request, '논문이 성공적으로 수정되었습니다.')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class PublicationDeleteView(DeleteView):
    """논문 삭제"""
    model = Publication
    template_name = 'datasets/confirm_delete.html'
    success_url = reverse_lazy('datasets:publication_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = '논문'
        context['cancel_url'] = 'datasets:publication_list'
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(request, '논문이 성공적으로 삭제되었습니다.')
        return super().delete(request, *args, **kwargs)


# =====================================
# ResearchProjectExpense CRUD Views
# =====================================

@method_decorator(admin_required, name='dispatch')
class ResearchExpenseListView(ListView):
    """연구과제 집행 목록 조회"""
    model = ResearchProjectExpense
    template_name = 'datasets/research_expense_list.html'
    context_object_name = 'expenses'
    paginate_by = 20
    ordering = ['-execution_date']

    def get_queryset(self):
        queryset = super().get_queryset()

        # 검색 기능
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(project_name__icontains=search_query) |
                Q(research_director__icontains=search_query) |
                Q(department__icontains=search_query)
            )

        # 상태 필터
        status = self.request.GET.get('status', '')
        if status:
            queryset = queryset.filter(status=status)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['status_choices'] = ResearchProjectExpense.STATUS_CHOICES
        return context


@method_decorator(admin_required, name='dispatch')
class ResearchExpenseCreateView(CreateView):
    """연구과제 집행 생성"""
    model = ResearchProjectExpense
    form_class = ResearchProjectExpenseForm
    template_name = 'datasets/research_expense_form.html'
    success_url = reverse_lazy('datasets:research_expense_list')

    def form_valid(self, form):
        messages.success(self.request, '연구과제 집행이 성공적으로 생성되었습니다.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '입력 데이터를 확인해주세요.')
        return super().form_invalid(form)


@method_decorator(admin_required, name='dispatch')
class ResearchExpenseUpdateView(UpdateView):
    """연구과제 집행 수정"""
    model = ResearchProjectExpense
    form_class = ResearchProjectExpenseForm
    template_name = 'datasets/research_expense_form.html'
    success_url = reverse_lazy('datasets:research_expense_list')

    def form_valid(self, form):
        messages.success(self.request, '연구과제 집행이 성공적으로 수정되었습니다.')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class ResearchExpenseDeleteView(DeleteView):
    """연구과제 집행 삭제"""
    model = ResearchProjectExpense
    template_name = 'datasets/confirm_delete.html'
    success_url = reverse_lazy('datasets:research_expense_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = '연구과제 집행'
        context['cancel_url'] = 'datasets:research_expense_list'
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(request, '연구과제 집행이 성공적으로 삭제되었습니다.')
        return super().delete(request, *args, **kwargs)


# =====================================
# Student CRUD Views
# =====================================

@method_decorator(admin_required, name='dispatch')
class StudentListView(ListView):
    """학생 목록 조회"""
    model = Student
    template_name = 'datasets/student_list.html'
    context_object_name = 'students'
    paginate_by = 20
    ordering = ['student_id']

    def get_queryset(self):
        queryset = super().get_queryset()

        # 검색 기능
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(student_id__icontains=search_query) |
                Q(department__icontains=search_query)
            )

        # 학적상태 필터
        status = self.request.GET.get('status', '')
        if status:
            queryset = queryset.filter(academic_status=status)

        # 과정 필터
        course = self.request.GET.get('course', '')
        if course:
            queryset = queryset.filter(course=course)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['course_filter'] = self.request.GET.get('course', '')
        # 학적상태 목록 for 필터
        context['available_statuses'] = Student.objects.values_list(
            'academic_status', flat=True
        ).distinct().exclude(academic_status__isnull=True)
        # 과정 목록 for 필터
        context['available_courses'] = Student.objects.values_list(
            'course', flat=True
        ).distinct().exclude(course__isnull=True)
        return context


@method_decorator(admin_required, name='dispatch')
class StudentCreateView(CreateView):
    """학생 생성"""
    model = Student
    form_class = StudentForm
    template_name = 'datasets/student_form.html'
    success_url = reverse_lazy('datasets:student_list')

    def form_valid(self, form):
        messages.success(self.request, '학생이 성공적으로 생성되었습니다.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '입력 데이터를 확인해주세요.')
        return super().form_invalid(form)


@method_decorator(admin_required, name='dispatch')
class StudentUpdateView(UpdateView):
    """학생 수정"""
    model = Student
    form_class = StudentForm
    template_name = 'datasets/student_form.html'
    success_url = reverse_lazy('datasets:student_list')

    def form_valid(self, form):
        messages.success(self.request, '학생 정보가 성공적으로 수정되었습니다.')
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class StudentDeleteView(DeleteView):
    """학생 삭제"""
    model = Student
    template_name = 'datasets/confirm_delete.html'
    success_url = reverse_lazy('datasets:student_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_type'] = '학생'
        context['cancel_url'] = 'datasets:student_list'
        return context

    def delete(self, request, *args, **kwargs):
        messages.success(request, '학생이 성공적으로 삭제되었습니다.')
        return super().delete(request, *args, **kwargs)
