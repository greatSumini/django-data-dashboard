from django.db.models import Count, Sum, Avg
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from typing import Dict, List


class DashboardDataAggregator:
    """
    대시보드 시각화를 위한 데이터 집계 유틸리티
    """

    @staticmethod
    def get_employment_rate_by_department(year: int = None) -> Dict:
        """
        학과별 취업률 데이터 (막대 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [85.5, 88.2, ...]
            }
        """
        query = DepartmentKPI.objects.all()
        if year:
            query = query.filter(evaluation_year=year)

        query = query.order_by('department')

        labels = [kpi.department for kpi in query]
        data = [float(kpi.employment_rate) if kpi.employment_rate else 0 for kpi in query]

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_publication_count_by_year() -> Dict:
        """
        연도별 논문 수 (라인 차트용)

        Returns:
            {
                'labels': [2023, 2024, 2025],
                'data': [10, 15, 20]
            }
        """
        publications = Publication.objects.filter(published_date__isnull=False)

        # 연도별 그룹핑 및 카운트
        year_counts = {}
        for pub in publications:
            year = pub.published_date.year
            year_counts[year] = year_counts.get(year, 0) + 1

        # 정렬
        sorted_years = sorted(year_counts.keys())
        labels = sorted_years
        data = [year_counts[year] for year in sorted_years]

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_student_count_by_department(status: str = '재학') -> Dict:
        """
        학과별 재학생 수 (파이 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [120, 95, ...]
            }
        """
        students = Student.objects.filter(academic_status=status)

        # 학과별 그룹핑
        dept_counts = {}
        for student in students:
            dept = student.department
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        labels = list(dept_counts.keys())
        data = list(dept_counts.values())

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_research_expense_by_department() -> Dict:
        """
        학과별 연구비 집행액 (막대 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [1500000000, 2000000000, ...]  # 단위: 원
            }
        """
        expenses = ResearchProjectExpense.objects.all()

        # 학과별 합산
        dept_expenses = {}
        for expense in expenses:
            dept = expense.department
            amount = expense.expense_amount or 0
            dept_expenses[dept] = dept_expenses.get(dept, 0) + amount

        labels = list(dept_expenses.keys())
        data = list(dept_expenses.values())

        return {'labels': labels, 'data': data}
