import pytest
import json
from django.urls import reverse
from django.contrib.auth import get_user_model
from datasets.models import DepartmentKPI, Publication

User = get_user_model()


@pytest.mark.django_db
class TestDashboardIntegration:
    """메인 대시보드 통합 테스트"""

    def test_full_dashboard_user_flow(self, client):
        """TC-DB-I-01: 전체 사용자 플로우 테스트"""
        # 1. 사용자 생성
        user = User.objects.create_user(
            username='integration_test',
            password='testpass123',
            role='viewer'
        )

        # 2. 로그인 시도
        login_success = client.login(username='integration_test', password='testpass123')
        assert login_success is True

        # 3. 대시보드 접근
        url = reverse('dashboards:main')
        response = client.get(url)

        assert response.status_code == 200
        assert 'user' in response.context
        assert response.context['user'].username == 'integration_test'

    def test_data_aggregator_integration(self, client, django_user_model):
        """TC-DB-I-02: DashboardDataAggregator 통합 검증"""
        # 샘플 데이터 생성
        DepartmentKPI.objects.create(
            evaluation_year=2023,
            college='공과대학',
            department='소프트웨어학과',
            employment_rate=88.3
        )

        # 로그인
        user = django_user_model.objects.create_user(
            username='test_aggregator',
            password='testpass123'
        )
        client.login(username='test_aggregator', password='testpass123')

        # 대시보드 접근
        url = reverse('dashboards:main')
        response = client.get(url)

        # 데이터 검증 (JSON 문자열 파싱 필요)
        import json
        employment_data = json.loads(response.context['employment_data'])
        assert '소프트웨어학과' in employment_data['labels']
        assert 88.3 in employment_data['data']

    def test_chart_data_format_validation(self, client, django_user_model):
        """TC-DB-I-03: Chart.js 데이터 형식 검증"""
        # 로그인
        user = django_user_model.objects.create_user(
            username='test_chart_format',
            password='testpass123'
        )
        client.login(username='test_chart_format', password='testpass123')

        # 대시보드 접근
        url = reverse('dashboards:main')
        response = client.get(url)

        # Chart.js 형식 검증 (JSON 문자열이므로 파싱 필요)
        import json
        for data_key in ['employment_data', 'publication_data', 'student_data', 'research_expense_data']:
            chart_data_str = response.context[data_key]
            assert isinstance(chart_data_str, str)  # JSON 문자열
            chart_data = json.loads(chart_data_str)
            assert isinstance(chart_data, dict)
            assert 'labels' in chart_data
            assert 'data' in chart_data
            assert isinstance(chart_data['labels'], list)
            assert isinstance(chart_data['data'], list)
