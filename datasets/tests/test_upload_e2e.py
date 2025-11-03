import pytest
from django.urls import reverse
from datasets.models import DepartmentKPI, Publication
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / 'fixtures'


@pytest.mark.django_db
class TestUploadE2E:
    """엔드투엔드 업로드 테스트"""

    def test_complete_upload_workflow(self, client, admin_user):
        """전체 업로드 워크플로우 테스트"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        # 1. 페이지 접근
        response = client.get(url)
        assert response.status_code == 200

        # 2. 파일 업로드
        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        # 3. 성공 확인
        assert response.status_code == 200
        assert 'success' in str(response.content, 'utf-8').lower()

        # 4. 데이터베이스 확인
        assert DepartmentKPI.objects.count() > 0
        first_record = DepartmentKPI.objects.first()
        assert first_record.evaluation_year is not None
        assert first_record.department is not None

    def test_multiple_data_types_upload(self, client, admin_user):
        """여러 데이터 유형 연속 업로드 테스트"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        # 1. 학과 KPI 업로드
        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })
        assert response.status_code == 200
        kpi_count = DepartmentKPI.objects.count()
        assert kpi_count > 0

        # 2. 논문 목록 업로드
        with open(FIXTURES_DIR / 'valid_publication.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'publication',
                'file': f,
            })
        assert response.status_code == 200
        pub_count = Publication.objects.count()
        assert pub_count > 0

        # 3. 학과 KPI가 여전히 유지되는지 확인 (다른 테이블이므로)
        assert DepartmentKPI.objects.count() == kpi_count
