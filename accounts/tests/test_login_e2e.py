"""
로그인 E2E 테스트
실제 사용자 관점에서 전체 로그인 플로우를 테스트합니다
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestLoginE2E:
    """로그인 E2E 테스트"""

    def test_full_login_flow(self, client):
        """E2E-001: 신규 사용자의 전체 로그인 플로우"""
        # 1. 테스트 사용자 생성
        user = User.objects.create_user(
            username='e2e_user',
            password='E2EPass123!',
            role='viewer'
        )

        # 2. 로그인 페이지 접근
        login_url = reverse('accounts:login')
        response = client.get(login_url)
        assert response.status_code == 200

        # 3. 로그인 폼 제출
        data = {
            'username': 'e2e_user',
            'password': 'E2EPass123!'
        }
        response = client.post(login_url, data, follow=True)

        # 4. 메인 대시보드로 리디렉션 확인
        assert response.status_code == 200
        dashboard_url = reverse('dashboards:main')
        assert response.redirect_chain[-1][0] == dashboard_url

        # 5. 인증 상태 확인
        assert response.wsgi_request.user.is_authenticated
        assert response.wsgi_request.user.username == 'e2e_user'

        # 6. 네비게이션 바에 사용자명 표시 확인
        assert 'e2e_user' in response.content.decode('utf-8')

    def test_login_failure_and_retry(self, client):
        """E2E-002: 로그인 실패 후 재시도"""
        # 1. 테스트 사용자 생성
        user = User.objects.create_user(
            username='retry_user',
            password='CorrectPass123!',
            role='viewer'
        )

        # 2. 잘못된 비밀번호로 로그인 시도
        login_url = reverse('accounts:login')
        data = {
            'username': 'retry_user',
            'password': 'WrongPass'
        }
        response = client.post(login_url, data)

        # 3. 에러 메시지 확인
        assert response.status_code == 200
        assert '아이디 또는 비밀번호가 일치하지 않습니다.' in response.content.decode('utf-8')
        assert not client.session.get('_auth_user_id')

        # 4. 올바른 비밀번호로 재시도
        data = {
            'username': 'retry_user',
            'password': 'CorrectPass123!'
        }
        response = client.post(login_url, data, follow=True)

        # 5. 로그인 성공 확인
        assert response.status_code == 200
        assert response.redirect_chain[-1][0] == reverse('dashboards:main')
        assert response.wsgi_request.user.is_authenticated
