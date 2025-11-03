import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from datasets.models import DepartmentKPI, Publication, Student, ResearchProjectExpense
from unittest.mock import patch

User = get_user_model()


@pytest.mark.django_db
class TestMainDashboardView:
    """메인 대시보드 뷰 단위 테스트"""

    @pytest.fixture
    def authenticated_client(self, client, django_user_model):
        """인증된 클라이언트 fixture"""
        user = django_user_model.objects.create_user(
            username='test_user',
            password='testpass123',
            role='viewer'
        )
        client.login(username='test_user', password='testpass123')
        return client

    @pytest.fixture
    def sample_data(self, db):
        """테스트용 샘플 데이터 생성"""
        # 학과 KPI 데이터
        DepartmentKPI.objects.create(
            evaluation_year=2023,
            college='공과대학',
            department='컴퓨터공학과',
            employment_rate=85.5
        )

        # 논문 데이터
        Publication.objects.create(
            publication_id='PUB-001',
            department='컴퓨터공학과',
            published_date='2023-05-15'
        )

        # 학생 데이터
        Student.objects.create(
            student_id='2023001',
            department='컴퓨터공학과',
            academic_status='재학'
        )

        # 연구비 데이터
        ResearchProjectExpense.objects.create(
            execution_id='EXP-001',
            department='컴퓨터공학과',
            expense_amount=5000000
        )

    def test_unauthenticated_user_redirected(self, client):
        """TC-DB-V-01: 비인증 사용자는 로그인 페이지로 리디렉션"""
        url = reverse('dashboards:main')
        response = client.get(url)

        assert response.status_code == 302
        assert '/accounts/login/' in response.url

    def test_authenticated_user_can_access(self, authenticated_client):
        """TC-DB-V-02: 인증된 사용자는 대시보드 접근 가능"""
        url = reverse('dashboards:main')
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert 'dashboards/main.html' in [t.name for t in response.templates]

    def test_dashboard_with_all_data(self, authenticated_client, sample_data):
        """TC-DB-V-03: 모든 데이터 존재 시 정상 표시"""
        url = reverse('dashboards:main')
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert response.context['has_data'] is True
        assert 'employment_data' in response.context
        assert 'publication_data' in response.context
        assert 'student_data' in response.context
        assert 'research_expense_data' in response.context

        # 데이터 형식 검증 (JSON 문자열이므로 파싱 필요)
        import json
        employment_data = json.loads(response.context['employment_data'])
        assert 'labels' in employment_data
        assert 'data' in employment_data
        assert len(employment_data['labels']) > 0

    def test_dashboard_with_empty_data(self, authenticated_client):
        """TC-DB-V-04: 데이터 없을 때 빈 상태 표시"""
        url = reverse('dashboards:main')
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert response.context['has_data'] is False
        assert '표시할 데이터가 없습니다' in response.content.decode()

    @patch('dashboards.views.DashboardDataAggregator.get_employment_rate_by_department')
    def test_database_error_handling(self, mock_aggregator, authenticated_client):
        """TC-DB-V-05: 데이터베이스 오류 시 적절한 에러 처리"""
        from django.db import DatabaseError
        mock_aggregator.side_effect = DatabaseError("Connection failed")

        url = reverse('dashboards:main')
        response = authenticated_client.get(url)

        assert response.status_code == 500
        # 메시지 검증
        messages = list(response.wsgi_request._messages)
        assert len(messages) > 0
        assert '일시적인 오류가 발생했습니다' in str(messages[0])

    def test_partial_data_display(self, authenticated_client, db):
        """TC-DB-V-06: 일부 데이터만 존재할 때 정상 표시"""
        # 학과 KPI 데이터만 생성
        DepartmentKPI.objects.create(
            evaluation_year=2023,
            college='공과대학',
            department='전자공학과',
            employment_rate=90.0
        )

        url = reverse('dashboards:main')
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert response.context['has_data'] is True

        # JSON 문자열 파싱
        import json
        employment_data = json.loads(response.context['employment_data'])
        publication_data = json.loads(response.context['publication_data'])
        assert len(employment_data['labels']) > 0
        assert len(publication_data['labels']) == 0
