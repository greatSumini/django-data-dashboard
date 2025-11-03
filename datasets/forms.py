"""
Django Forms for CRUD operations
"""
from django import forms
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student


class DepartmentKPIForm(forms.ModelForm):
    """학과 KPI 생성/수정 폼"""

    class Meta:
        model = DepartmentKPI
        fields = [
            'evaluation_year',
            'college',
            'department',
            'employment_rate',
            'full_time_faculty',
            'visiting_faculty',
            'tech_transfer_income',
            'conference_count',
        ]
        widgets = {
            'evaluation_year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2024'}),
            'college': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '공과대학'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '컴퓨터공학과'}),
            'employment_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '85.5'}),
            'full_time_faculty': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '10'}),
            'visiting_faculty': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5'}),
            'tech_transfer_income': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '10.5'}),
            'conference_count': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '3'}),
        }


class PublicationForm(forms.ModelForm):
    """논문 생성/수정 폼"""

    class Meta:
        model = Publication
        fields = [
            'publication_id',
            'published_date',
            'college',
            'department',
            'title',
            'primary_author',
            'co_authors',
            'journal_name',
            'journal_rank',
            'impact_factor',
            'is_project_linked',
        ]
        widgets = {
            'publication_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'PUB-001'}),
            'published_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'college': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '공과대학'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '컴퓨터공학과'}),
            'title': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '논문 제목'}),
            'primary_author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '홍길동'}),
            'co_authors': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': '김철수, 이영희'}),
            'journal_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nature'}),
            'journal_rank': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SCIE'}),
            'impact_factor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'placeholder': '10.500'}),
            'is_project_linked': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ResearchProjectExpenseForm(forms.ModelForm):
    """연구과제 집행 생성/수정 폼"""

    class Meta:
        model = ResearchProjectExpense
        fields = [
            'execution_id',
            'project_number',
            'project_name',
            'research_director',
            'department',
            'funding_agency',
            'total_research_fund',
            'execution_date',
            'expense_item',
            'expense_amount',
            'status',
        ]
        widgets = {
            'execution_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'EXE-001'}),
            'project_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'PRJ-001'}),
            'project_name': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': '과제명'}),
            'research_director': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '홍길동'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '컴퓨터공학과'}),
            'funding_agency': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '한국연구재단'}),
            'total_research_fund': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '10000000'}),
            'execution_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expense_item': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '연구재료비'}),
            'expense_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5000000'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class StudentForm(forms.ModelForm):
    """학생 생성/수정 폼"""

    class Meta:
        model = Student
        fields = [
            'student_id',
            'name',
            'college',
            'department',
            'grade',
            'course',
            'academic_status',
            'gender',
            'admission_year',
        ]
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2024001'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '홍길동'}),
            'college': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '공과대학'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '컴퓨터공학과'}),
            'grade': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1'}),
            'course': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '학사'}),
            'academic_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '재학'}),
            'gender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '남'}),
            'admission_year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2024'}),
        }
