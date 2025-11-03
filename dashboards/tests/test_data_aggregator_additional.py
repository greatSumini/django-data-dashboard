"""
추가 통계 함수 테스트

TDD Green Phase: 추가 통계 함수의 정확한 데이터 집계 검증
"""
import pytest
from django.utils import timezone
from datetime import datetime
from datasets.models import Publication, Student, ResearchProjectExpense, DepartmentKPI
from dashboards.utils.data_aggregator import DashboardDataAggregator


@pytest.mark.django_db
class TestPublicationCountByJournalRank:
    """저널 등급별 논문 수 집계 테스트"""

    def test_get_publication_count_by_journal_rank_with_data(self):
        """저널 등급별 논문 수를 정확히 집계"""
        # Arrange
        Publication.objects.create(
            publication_id='PUB-001',
            published_date=timezone.now(),
            college='공과대학',
            department='컴퓨터공학과',
            title='Test Paper 1',
            journal_rank='SCIE'
        )
        Publication.objects.create(
            publication_id='PUB-002',
            published_date=timezone.now(),
            college='공과대학',
            department='전자공학과',
            title='Test Paper 2',
            journal_rank='SCIE'
        )
        Publication.objects.create(
            publication_id='PUB-003',
            published_date=timezone.now(),
            college='인문대학',
            department='국문학과',
            title='Test Paper 3',
            journal_rank='KCI'
        )

        # Act
        result = DashboardDataAggregator.get_publication_count_by_journal_rank()

        # Assert
        assert 'SCIE' in result['labels']
        assert 'KCI' in result['labels']
        scie_index = result['labels'].index('SCIE')
        kci_index = result['labels'].index('KCI')
        assert result['data'][scie_index] == 2
        assert result['data'][kci_index] == 1

    def test_get_publication_count_by_journal_rank_empty(self):
        """데이터가 없을 때 빈 결과 반환"""
        # Act
        result = DashboardDataAggregator.get_publication_count_by_journal_rank()

        # Assert
        assert result['labels'] == []
        assert result['data'] == []


@pytest.mark.django_db
class TestPublicationCountByDepartment:
    """학과별 논문 수 집계 테스트"""

    def test_get_publication_count_by_department_sorted(self):
        """학과별 논문 수를 내림차순으로 정렬"""
        # Arrange
        Publication.objects.create(
            publication_id='PUB-001',
            published_date=timezone.now(),
            college='공과대학',
            department='컴퓨터공학과',
            title='Test Paper 1'
        )
        Publication.objects.create(
            publication_id='PUB-002',
            published_date=timezone.now(),
            college='공과대학',
            department='컴퓨터공학과',
            title='Test Paper 2'
        )
        Publication.objects.create(
            publication_id='PUB-003',
            published_date=timezone.now(),
            college='공과대학',
            department='전자공학과',
            title='Test Paper 3'
        )

        # Act
        result = DashboardDataAggregator.get_publication_count_by_department()

        # Assert
        assert result['labels'][0] == '컴퓨터공학과'  # 가장 많은 논문
        assert result['data'][0] == 2
        assert result['labels'][1] == '전자공학과'
        assert result['data'][1] == 1


@pytest.mark.django_db
class TestStudentCountByCourse:
    """과정별 학생 수 집계 테스트"""

    def test_get_student_count_by_course_with_data(self):
        """과정별 학생 수를 정확히 집계"""
        # Arrange
        Student.objects.create(
            student_id='2024001',
            name='학생1',
            college='공과대학',
            department='컴퓨터공학과',
            course='학사',
            academic_status='재학'
        )
        Student.objects.create(
            student_id='2024002',
            name='학생2',
            college='공과대학',
            department='전자공학과',
            course='석사',
            academic_status='재학'
        )
        Student.objects.create(
            student_id='2024003',
            name='학생3',
            college='공과대학',
            department='전자공학과',
            course='석사',
            academic_status='재학'
        )

        # Act
        result = DashboardDataAggregator.get_student_count_by_course()

        # Assert
        assert '학사' in result['labels']
        assert '석사' in result['labels']
        bachelor_index = result['labels'].index('학사')
        master_index = result['labels'].index('석사')
        assert result['data'][bachelor_index] == 1
        assert result['data'][master_index] == 2

    def test_get_student_count_by_course_only_enrolled(self):
        """재학생만 집계 (졸업생 제외)"""
        # Arrange
        Student.objects.create(
            student_id='2024001',
            name='재학생',
            college='공과대학',
            department='컴퓨터공학과',
            course='학사',
            academic_status='재학'
        )
        Student.objects.create(
            student_id='2024002',
            name='졸업생',
            college='공과대학',
            department='전자공학과',
            course='학사',
            academic_status='졸업'
        )

        # Act
        result = DashboardDataAggregator.get_student_count_by_course()

        # Assert
        assert result['data'][0] == 1  # 재학생만 카운트


@pytest.mark.django_db
class TestResearchBudgetExecutionRate:
    """연구비 집행률 집계 테스트"""

    def test_get_research_budget_execution_rate_with_data(self):
        """학과별 연구비 집행률을 정확히 계산"""
        # Arrange
        ResearchProjectExpense.objects.create(
            execution_id='EXE-001',
            project_number='PRJ-001',
            department='컴퓨터공학과',
            total_research_fund=10000000,
            expense_amount=8500000
        )
        ResearchProjectExpense.objects.create(
            execution_id='EXE-002',
            project_number='PRJ-002',
            department='전자공학과',
            total_research_fund=5000000,
            expense_amount=4000000
        )

        # Act
        result = DashboardDataAggregator.get_research_budget_execution_rate()

        # Assert
        assert '컴퓨터공학과' in result['labels']
        assert '전자공학과' in result['labels']
        cs_index = result['labels'].index('컴퓨터공학과')
        ee_index = result['labels'].index('전자공학과')
        assert result['data'][cs_index] == 85.0  # (8500000 / 10000000) * 100
        assert result['data'][ee_index] == 80.0  # (4000000 / 5000000) * 100


@pytest.mark.django_db
class TestTopImpactFactorPublications:
    """높은 Impact Factor 논문 목록 테스트"""

    def test_get_top_impact_factor_publications_limit(self):
        """상위 N개 논문만 반환"""
        # Arrange
        for i in range(10):
            Publication.objects.create(
                publication_id=f'PUB-{i:03d}',
                published_date=timezone.now(),
                college='공과대학',
                department='컴퓨터공학과',
                title=f'Test Paper {i}',
                impact_factor=i + 1.0,
                journal_name=f'Journal {i}',
                primary_author=f'Author {i}'
            )

        # Act
        result = DashboardDataAggregator.get_top_impact_factor_publications(limit=5)

        # Assert
        assert len(result) == 5
        assert result[0]['impact_factor'] == 10.0  # 가장 높은 IF
        assert result[4]['impact_factor'] == 6.0   # 5번째로 높은 IF

    def test_get_top_impact_factor_publications_structure(self):
        """반환 데이터 구조 검증"""
        # Arrange
        Publication.objects.create(
            publication_id='PUB-001',
            published_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
            college='공과대학',
            department='컴퓨터공학과',
            title='Test Paper',
            impact_factor=5.5,
            journal_name='Test Journal',
            primary_author='홍길동'
        )

        # Act
        result = DashboardDataAggregator.get_top_impact_factor_publications()

        # Assert
        assert len(result) == 1
        paper = result[0]
        assert paper['title'] == 'Test Paper'
        assert paper['impact_factor'] == 5.5
        assert paper['journal'] == 'Test Journal'
        assert paper['author'] == '홍길동'
        assert paper['year'] == 2024


@pytest.mark.django_db
class TestCollegeSummaryStats:
    """단과대학별 종합 통계 테스트"""

    def test_get_college_summary_stats_with_data(self):
        """단과대학별 종합 통계를 정확히 집계"""
        # Arrange - KPI 데이터
        DepartmentKPI.objects.create(
            evaluation_year=2024,
            college='공과대학',
            department='컴퓨터공학과',
            employment_rate=85.5
        )
        DepartmentKPI.objects.create(
            evaluation_year=2024,
            college='공과대학',
            department='전자공학과',
            employment_rate=88.2
        )

        # Arrange - 학생 데이터
        Student.objects.create(
            student_id='2024001',
            name='학생1',
            college='공과대학',
            department='컴퓨터공학과',
            academic_status='재학'
        )
        Student.objects.create(
            student_id='2024002',
            name='학생2',
            college='공과대학',
            department='전자공학과',
            academic_status='재학'
        )

        # Arrange - 논문 데이터
        Publication.objects.create(
            publication_id='PUB-001',
            published_date=timezone.now(),
            college='공과대학',
            department='컴퓨터공학과',
            title='Test Paper'
        )

        # Act
        result = DashboardDataAggregator.get_college_summary_stats()

        # Assert
        assert '공과대학' in result
        stats = result['공과대학']
        assert stats['departments'] == 2
        assert stats['students'] == 2
        assert stats['publications'] == 1
        assert stats['avg_employment_rate'] == 86.8  # (85.5 + 88.2) / 2 = 86.85 -> 86.8 (rounded)

    def test_get_college_summary_stats_empty(self):
        """데이터가 없을 때 빈 결과 반환"""
        # Act
        result = DashboardDataAggregator.get_college_summary_stats()

        # Assert
        assert result == {}
