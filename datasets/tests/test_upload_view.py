import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from pathlib import Path

User = get_user_model()
FIXTURES_DIR = Path(__file__).parent / 'fixtures'


@pytest.mark.django_db
class TestUploadViewAccess:
    """데이터 업로드 페이지 접근 권한 테스트"""

    def test_upload_page_requires_authentication(self, client):
        """비인증 사용자는 로그인 페이지로 리디렉션되어야 함"""
        url = reverse('datasets:upload')
        response = client.get(url)

        assert response.status_code == 302
        assert '/accounts/login' in response.url

    def test_upload_page_requires_admin_permission(self, client, viewer_user):
        """viewer 권한 사용자는 접근 불가"""
        client.force_login(viewer_user)
        url = reverse('datasets:upload')
        response = client.get(url)

        # admin_required 데코레이터가 dashboards:main으로 리다이렉트
        assert response.status_code == 302

    def test_upload_page_allows_admin_access(self, client, admin_user):
        """admin 권한 사용자는 접근 가능"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')
        response = client.get(url)

        assert response.status_code == 200
        assert 'datasets/upload.html' in [t.name for t in response.templates]


@pytest.mark.django_db
class TestUploadViewSuccess:
    """파일 업로드 성공 케이스 테스트"""

    def test_upload_department_kpi_success(self, client, admin_user):
        """RED: 학과 KPI 파일 업로드 성공"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 200
        assert 'success' in str(response.content, 'utf-8').lower() or 'upload.html' in [t.name for t in response.templates]
        assert DepartmentKPI.objects.count() == 2  # fixture에 2개 데이터 포함

    def test_upload_publication_success(self, client, admin_user):
        """RED: 논문 목록 파일 업로드 성공"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'valid_publication.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'publication',
                'file': f,
            })

        assert response.status_code == 200
        assert Publication.objects.count() == 3  # fixture에 3개 데이터 포함

    def test_upload_overwrites_existing_data(self, client, admin_user):
        """RED: 재업로드 시 기존 데이터를 덮어써야 함"""
        # 1차 업로드
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            client.post(url, {'data_type': 'department_kpi', 'file': f})

        first_count = DepartmentKPI.objects.count()
        assert first_count == 2

        # 2차 업로드 (같은 파일)
        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {'data_type': 'department_kpi', 'file': f})

        assert response.status_code == 200
        assert DepartmentKPI.objects.count() == first_count  # 덮어쓰기 확인


@pytest.mark.django_db
class TestUploadViewErrors:
    """파일 업로드 에러 케이스 테스트"""

    def test_upload_without_file(self, client, admin_user):
        """RED: 파일 미선택 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        response = client.post(url, {'data_type': 'department_kpi'})

        assert response.status_code == 400
        assert '파일을 선택' in str(response.content, 'utf-8')

    def test_upload_invalid_file_extension(self, client, admin_user):
        """RED: 잘못된 파일 형식 업로드 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'invalid_extension.pdf', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 400
        assert '지원하지 않는 파일 형식' in str(response.content, 'utf-8')

    def test_upload_corrupted_file(self, client, admin_user):
        """RED: 손상된 파일 업로드 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'corrupted_file.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 400
        assert '파일을 읽을 수 없습니다' in str(response.content, 'utf-8')

    def test_upload_schema_mismatch(self, client, admin_user):
        """RED: 스키마 불일치 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'invalid_schema_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 400
        assert '필요합니다' in str(response.content, 'utf-8')

    def test_upload_data_conversion_error(self, client, admin_user):
        """RED: 데이터 타입 변환 오류 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        # 숫자 필드에 문자열이 포함된 파일
        with open(FIXTURES_DIR / 'invalid_data_type_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 400
        # 트랜잭션 롤백 확인 - 기존 데이터가 유지되어야 함
        assert DepartmentKPI.objects.count() == 0  # 초기 상태 유지

    def test_upload_without_data_type(self, client, admin_user):
        """RED: 데이터 유형 미선택 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open(FIXTURES_DIR / 'valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {'file': f})

        assert response.status_code == 400
        assert '데이터 유형' in str(response.content, 'utf-8')
