import pytest
from django.http import HttpRequest
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from accounts.decorators import admin_required

User = get_user_model()


@pytest.mark.django_db
class TestAdminRequiredDecorator:
    """admin_required 데코레이터 테스트"""

    def test_unauthenticated_user_redirects_to_login(self, client):
        """비인증 사용자는 로그인 페이지로 리디렉션"""
        @admin_required
        def dummy_view(request):
            return "success"

        request = HttpRequest()
        request.user = User()  # 비인증 사용자
        request.user.is_authenticated = False
        request.method = 'GET'

        response = dummy_view(request)
        assert response.status_code == 302
        assert '/accounts/login' in response.url

    def test_viewer_user_redirects_to_dashboard(self, client, viewer_user):
        """viewer 권한 사용자는 대시보드로 리디렉션"""
        @admin_required
        def dummy_view(request):
            return "success"

        request = HttpRequest()
        request.user = viewer_user
        request.user.is_authenticated = True
        request.method = 'GET'

        response = dummy_view(request)
        assert response.status_code == 302
        assert '/dashboards/main' in response.url

    def test_admin_user_accesses_view(self, client, admin_user):
        """admin 권한 사용자는 정상 접근"""
        @admin_required
        def dummy_view(request):
            from django.http import HttpResponse
            return HttpResponse("success")

        request = HttpRequest()
        request.user = admin_user
        request.user.is_authenticated = True
        request.method = 'GET'

        response = dummy_view(request)
        assert response.status_code == 200
        assert response.content == b"success"
