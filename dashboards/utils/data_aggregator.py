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
        여러 연도 데이터가 있을 경우 최신 연도 데이터 사용

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [85.5, 88.2, ...]
            }
        """
        if year:
            query = DepartmentKPI.objects.filter(evaluation_year=year)
        else:
            # 최신 연도 찾기
            latest_year = DepartmentKPI.objects.order_by('-evaluation_year').first()
            if latest_year:
                query = DepartmentKPI.objects.filter(evaluation_year=latest_year.evaluation_year)
            else:
                query = DepartmentKPI.objects.none()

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

    @staticmethod
    def get_publication_count_by_journal_rank() -> Dict:
        """
        저널 등급별 논문 수 (파이 차트용)

        Returns:
            {
                'labels': ['SCIE', 'KCI', ...],
                'data': [15, 8, ...]
            }
        """
        publications = Publication.objects.filter(journal_rank__isnull=False)

        rank_counts = {}
        for pub in publications:
            rank = pub.journal_rank or 'Unknown'
            rank_counts[rank] = rank_counts.get(rank, 0) + 1

        labels = list(rank_counts.keys())
        data = list(rank_counts.values())

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_publication_count_by_department() -> Dict:
        """
        학과별 논문 수 (막대 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [5, 3, ...]
            }
        """
        publications = Publication.objects.all()

        dept_counts = {}
        for pub in publications:
            dept = pub.department
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        # 논문 수 기준 내림차순 정렬
        sorted_items = sorted(dept_counts.items(), key=lambda x: x[1], reverse=True)
        labels = [item[0] for item in sorted_items]
        data = [item[1] for item in sorted_items]

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_student_count_by_course() -> Dict:
        """
        과정별 학생 수 (도넛 차트용)

        Returns:
            {
                'labels': ['학사', '석사', '박사'],
                'data': [150, 80, 30]
            }
        """
        students = Student.objects.filter(academic_status='재학')

        course_counts = {}
        for student in students:
            course = student.course or 'Unknown'
            course_counts[course] = course_counts.get(course, 0) + 1

        labels = list(course_counts.keys())
        data = list(course_counts.values())

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_research_budget_execution_rate() -> Dict:
        """
        학과별 연구비 집행률 (막대 차트용)
        집행률 = (집행금액 / 총연구비) * 100

        Returns:
            {
                'labels': ['컴퓨터공학과', ...],
                'data': [85.5, 92.3, ...]  # 퍼센트
            }
        """
        expenses = ResearchProjectExpense.objects.all()

        # 학과별 총연구비와 집행액 집계
        dept_data = {}
        for expense in expenses:
            dept = expense.department
            if dept not in dept_data:
                dept_data[dept] = {'total': 0, 'executed': 0}

            # 총연구비는 프로젝트 단위이므로 중복 제거 필요
            # 간단하게 각 expense의 총연구비를 더하지 말고, 집행률만 계산
            total = expense.total_research_fund or 0
            executed = expense.expense_amount or 0

            # 각 집행 건마다 총연구비가 있다면 그것을 기준으로
            if total > 0:
                dept_data[dept]['total'] += total
                dept_data[dept]['executed'] += executed

        # 집행률 계산
        labels = []
        data = []
        for dept, amounts in dept_data.items():
            if amounts['total'] > 0:
                rate = (amounts['executed'] / amounts['total']) * 100
                labels.append(dept)
                data.append(round(rate, 1))

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_top_impact_factor_publications(limit: int = 5) -> List[Dict]:
        """
        Impact Factor 상위 논문 목록

        Returns:
            [
                {
                    'title': '논문제목',
                    'impact_factor': 10.5,
                    'journal': '학술지명',
                    'author': '저자명',
                    'year': 2024
                },
                ...
            ]
        """
        publications = Publication.objects.filter(
            impact_factor__isnull=False
        ).order_by('-impact_factor')[:limit]

        result = []
        for pub in publications:
            result.append({
                'title': pub.title or 'N/A',
                'impact_factor': float(pub.impact_factor) if pub.impact_factor else 0,
                'journal': pub.journal_name or 'N/A',
                'author': pub.primary_author or 'N/A',
                'year': pub.published_date.year if pub.published_date else 'N/A'
            })

        return result

    @staticmethod
    def get_college_summary_stats() -> Dict:
        """
        단과대학별 종합 통계

        Returns:
            {
                '공과대학': {
                    'departments': 3,
                    'students': 450,
                    'publications': 25,
                    'avg_employment_rate': 88.5
                },
                ...
            }
        """
        # 최신 연도의 KPI 데이터
        latest_year = DepartmentKPI.objects.order_by('-evaluation_year').first()
        if not latest_year:
            return {}

        kpis = DepartmentKPI.objects.filter(evaluation_year=latest_year.evaluation_year)

        college_stats = {}
        for kpi in kpis:
            college = kpi.college
            if college not in college_stats:
                college_stats[college] = {
                    'departments': 0,
                    'students': 0,
                    'publications': 0,
                    'employment_rates': []
                }

            college_stats[college]['departments'] += 1
            if kpi.employment_rate:
                college_stats[college]['employment_rates'].append(float(kpi.employment_rate))

        # 학생 수 집계
        students = Student.objects.filter(academic_status='재학')
        for student in students:
            college = student.college
            if college and college in college_stats:
                college_stats[college]['students'] += 1

        # 논문 수 집계
        publications = Publication.objects.all()
        for pub in publications:
            college = pub.college
            if college and college in college_stats:
                college_stats[college]['publications'] += 1

        # 평균 취업률 계산
        result = {}
        for college, stats in college_stats.items():
            avg_employment = sum(stats['employment_rates']) / len(stats['employment_rates']) if stats['employment_rates'] else 0
            result[college] = {
                'departments': stats['departments'],
                'students': stats['students'],
                'publications': stats['publications'],
                'avg_employment_rate': round(avg_employment, 1)
            }

        return result
