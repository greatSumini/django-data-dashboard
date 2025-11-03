import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def admin_user(db):
    """관리자 권한 사용자 fixture"""
    return User.objects.create_user(
        username='admin_test',
        password='testpass123!',
        role='admin'
    )


@pytest.fixture
def viewer_user(db):
    """조회자 권한 사용자 fixture"""
    return User.objects.create_user(
        username='viewer_test',
        password='testpass123!',
        role='viewer'
    )


@pytest.fixture
def authenticated_client(client, admin_user):
    """인증된 클라이언트 fixture"""
    client.login(username='admin_test', password='testpass123!')
    return client
