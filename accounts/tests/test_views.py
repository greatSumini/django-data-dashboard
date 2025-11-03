"""
로그인 뷰 단위 테스트
TDD Red Phase: 먼저 실패하는 테스트를 작성합니다
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestLoginView:
    """로그인 뷰 테스트"""

    def test_get_login_page_renders_form(self, client):
        """TC-001-01: GET 요청 시 로그인 페이지 렌더링"""
        url = reverse('accounts:login')
        response = client.get(url)

        assert response.status_code == 200
        assert 'accounts/login.html' in [t.name for t in response.templates]
        assert b'<form' in response.content
        assert b'type="text"' in response.content or b'type="email"' in response.content
        assert b'type="password"' in response.content

    def test_already_authenticated_user_redirects_to_dashboard(self, client, admin_user):
        """TC-001-02: 이미 로그인된 사용자의 재접근"""
        client.force_login(admin_user)
        url = reverse('accounts:login')
        response = client.get(url)

        assert response.status_code == 302
        assert response.url == reverse('dashboards:main')

    def test_successful_login_with_valid_credentials(self, client, db):
        """TC-001-03: 정상 로그인 성공"""
        # 테스트용 사용자 생성
        user = User.objects.create_user(
            username='testuser',
            password='TestPass123!',
            role='viewer'
        )

        url = reverse('accounts:login')
        data = {
            'username': 'testuser',
            'password': 'TestPass123!'
        }
        response = client.post(url, data)

        assert response.status_code == 302
        assert response.url == reverse('dashboards:main')

        # 세션 확인
        assert '_auth_user_id' in client.session
        assert int(client.session['_auth_user_id']) == user.id

    def test_login_fails_with_empty_username(self, client):
        """TC-001-04: 아이디 미입력"""
        url = reverse('accounts:login')
        data = {
            'username': '',
            'password': 'anypass'
        }
        response = client.post(url, data)

        assert response.status_code == 200
        assert '아이디와 비밀번호를 모두 입력해주세요.' in response.content.decode('utf-8')

    def test_login_fails_with_nonexistent_username(self, client):
        """TC-001-05: 존재하지 않는 아이디"""
        url = reverse('accounts:login')
        data = {
            'username': 'nonexistent',
            'password': 'anypass'
        }
        response = client.post(url, data)

        assert response.status_code == 200
        assert '아이디 또는 비밀번호가 일치하지 않습니다.' in response.content.decode('utf-8')

    def test_login_fails_with_wrong_password(self, client, db):
        """TC-001-06: 비밀번호 불일치"""
        User.objects.create_user(
            username='testuser',
            password='CorrectPass123!',
            role='viewer'
        )

        url = reverse('accounts:login')
        data = {
            'username': 'testuser',
            'password': 'WrongPassword'
        }
        response = client.post(url, data)

        assert response.status_code == 200
        assert '아이디 또는 비밀번호가 일치하지 않습니다.' in response.content.decode('utf-8')
