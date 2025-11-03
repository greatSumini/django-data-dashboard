# 로그인 페이지 구현 계획

> **문서 버전**: 1.0
> **작성일**: 2025-11-04
> **참조 유스케이스**: UC-001 - 사용자 인증 (로그인)
> **페이지 URL**: `/accounts/login`

---

## 1. 개요

### 1.1 목적
허가된 사용자가 아이디와 비밀번호를 통해 대학교 데이터 시각화 대시보드 시스템에 안전하게 접근하고, 인증 세션을 생성하여 이후 요청에서 인증된 상태를 유지할 수 있도록 로그인 페이지를 구현합니다.

### 1.2 범위
- 아이디/비밀번호 입력 폼 제공
- Django Authentication System을 활용한 사용자 인증 처리
- 세션 생성 및 쿠키 발급
- 로그인 성공 시 메인 대시보드로 리디렉션
- 로그인 실패 시 에러 메시지 표시
- 이미 로그인된 사용자 처리

### 1.3 선행 조건
- 공통 모듈이 모두 완성되어 있어야 함
  - `accounts.models.User` 모델 정의 완료
  - `accounts.decorators.admin_required` 데코레이터 완료
  - `templates/base.html` 베이스 템플릿 완료
  - Django 세션 설정 완료
- Supabase PostgreSQL 데이터베이스 연결 완료
- `users` 테이블에 테스트용 사용자 계정이 사전 등록되어 있어야 함

---

## 2. 구현 아키텍처

### 2.1 전체 구조

```
accounts/
├── views.py              # 로그인 뷰 로직 구현 (GET/POST 처리)
├── urls.py               # URL 라우팅 (이미 설정 완료)
├── models.py             # User 모델 (이미 정의 완료)
├── templates/
│   └── accounts/
│       └── login.html    # 로그인 페이지 템플릿 (신규 작성)
└── tests/
    ├── test_views.py     # 로그인 뷰 테스트 (신규 작성)
    └── test_models.py    # User 모델 테스트 (기존에 작성되었을 수 있음)
```

### 2.2 데이터 플로우

```
[사용자]
   ↓
[로그인 페이지 접근: GET /accounts/login]
   ↓
[accounts/views.py::login_view]
   ↓
[이미 로그인? → Yes: 메인 대시보드로 리디렉션]
[이미 로그인? → No: 로그인 폼 렌더링]
   ↓
[사용자가 아이디/비밀번호 입력 후 제출: POST /accounts/login]
   ↓
[accounts/views.py::login_view]
   ↓
[입력값 유효성 검증]
   ↓ (실패 시)
[에러 메시지와 함께 로그인 폼 재렌더링]
   ↓ (성공 시)
[Django authenticate() 호출]
   ↓
[사용자 인증 성공? → No: 에러 메시지와 함께 로그인 폼 재렌더링]
[사용자 인증 성공? → Yes: 세션 생성 및 로그인 처리]
   ↓
[메인 대시보드(/dashboards/main)로 302 리디렉션]
```

---

## 3. 상세 구현 계획

### 3.1 Phase 1: 테스트 작성 (TDD Red Phase)

**목표**: 로그인 기능에 대한 실패하는 테스트를 먼저 작성

#### 3.1.1 단위 테스트 작성

**파일**: `accounts/tests/test_views.py`

**테스트 시나리오**:

1. **TC-001-01: GET 요청 시 로그인 페이지 렌더링**
   - Given: 비인증 사용자가 로그인 페이지에 접근
   - When: GET /accounts/login 요청
   - Then:
     - HTTP 200 응답
     - `accounts/login.html` 템플릿 사용
     - 아이디/비밀번호 입력 폼이 포함된 HTML 반환

2. **TC-001-02: 이미 로그인된 사용자의 재접근**
   - Given: 이미 인증된 사용자
   - When: GET /accounts/login 요청
   - Then:
     - HTTP 302 리디렉션
     - Location: /dashboards/main
     - 로그인 폼 표시 없음

3. **TC-001-03: 정상 로그인 성공**
   - Given: 유효한 아이디/비밀번호 입력
   - When: POST /accounts/login (username: "admin", password: "ValidPass123!")
   - Then:
     - HTTP 302 리디렉션
     - Location: /dashboards/main
     - 세션 쿠키 발급 확인
     - `request.user.is_authenticated` == True

4. **TC-001-04: 아이디 또는 비밀번호 미입력**
   - Given: 아이디 또는 비밀번호가 빈 문자열
   - When: POST /accounts/login (username: "", password: "pass")
   - Then:
     - HTTP 200 응답
     - 에러 메시지: "아이디와 비밀번호를 모두 입력해주세요."
     - 로그인 폼 재렌더링
     - 세션 생성 안 됨

5. **TC-001-05: 존재하지 않는 아이디**
   - Given: 데이터베이스에 존재하지 않는 아이디
   - When: POST /accounts/login (username: "nonexistent", password: "anypass")
   - Then:
     - HTTP 200 응답
     - 에러 메시지: "아이디 또는 비밀번호가 일치하지 않습니다."
     - 로그인 폼 재렌더링

6. **TC-001-06: 비밀번호 불일치**
   - Given: 올바른 아이디, 잘못된 비밀번호
   - When: POST /accounts/login (username: "admin", password: "WrongPassword")
   - Then:
     - HTTP 200 응답
     - 에러 메시지: "아이디 또는 비밀번호가 일치하지 않습니다."
     - 로그인 폼 재렌더링

**구현 예시**:

```python
# accounts/tests/test_views.py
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
```

**실행 명령어**:
```bash
pytest accounts/tests/test_views.py::TestLoginView -v
```

**예상 결과**: 모든 테스트 실패 (Red Phase) - 아직 구현이 안 되어 있으므로

---

### 3.2 Phase 2: 최소 구현 (TDD Green Phase)

**목표**: 테스트를 통과시키는 최소한의 코드 작성

#### 3.2.1 로그인 뷰 구현

**파일**: `accounts/views.py`

**구현 내용**:

```python
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.urls import reverse


def login_view(request):
    """
    로그인 뷰
    - GET: 로그인 폼 렌더링
    - POST: 인증 처리 및 세션 생성
    """
    # 이미 로그인된 사용자는 메인 대시보드로 리디렉션
    if request.user.is_authenticated:
        return redirect('dashboards:main')

    if request.method == 'POST':
        # 폼 데이터 추출
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # 입력값 유효성 검증
        if not username or not password:
            messages.error(request, '아이디와 비밀번호를 모두 입력해주세요.')
            return render(request, 'accounts/login.html')

        # Django Authentication System을 통한 인증
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # 인증 성공: 세션 생성 및 로그인 처리
            login(request, user)

            # 메인 대시보드로 리디렉션
            return redirect('dashboards:main')
        else:
            # 인증 실패: 에러 메시지 표시
            messages.error(request, '아이디 또는 비밀번호가 일치하지 않습니다.')
            return render(request, 'accounts/login.html')

    # GET 요청: 로그인 폼 렌더링
    return render(request, 'accounts/login.html')


def logout_view(request):
    """로그아웃 뷰 (향후 구현)"""
    from django.contrib.auth import logout
    logout(request)
    return redirect('accounts:login')
```

**주요 로직 설명**:

1. **이미 로그인된 사용자 처리** (대안 플로우 5.1):
   - `request.user.is_authenticated` 체크
   - True인 경우 즉시 메인 대시보드로 리디렉션

2. **GET 요청 처리**:
   - 로그인 폼이 포함된 `accounts/login.html` 템플릿 렌더링

3. **POST 요청 처리**:
   - 입력값 추출 및 공백 제거 (`strip()`)
   - 빈 값 검증 (예외 상황 6.1)
   - Django `authenticate()` 함수 호출로 사용자 인증
   - 인증 성공 시:
     - `login()` 함수 호출로 세션 생성
     - 메인 대시보드로 리디렉션 (기본 플로우 4.5~4.6)
   - 인증 실패 시:
     - 에러 메시지 설정 (예외 상황 6.2~6.3)
     - 로그인 폼 재렌더링

#### 3.2.2 로그인 템플릿 작성

**파일**: `accounts/templates/accounts/login.html`

**디렉토리 생성**:
```bash
mkdir -p accounts/templates/accounts
```

**템플릿 구현**:

```html
{% extends 'base.html' %}

{% block title %}로그인 - 대학교 데이터 시각화 대시보드{% endblock %}

{% block extra_css %}
<style>
    /* 로그인 페이지 전용 스타일 */
    .login-container {
        max-width: 400px;
        margin: 100px auto;
        padding: 40px;
        background-color: white;
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }

    .login-header {
        text-align: center;
        margin-bottom: 30px;
    }

    .login-header h1 {
        font-size: 24px;
        color: #333;
        margin-bottom: 10px;
    }

    .login-header p {
        font-size: 14px;
        color: #666;
    }

    .form-group {
        margin-bottom: 20px;
    }

    .form-group label {
        display: block;
        font-size: 14px;
        font-weight: 500;
        color: #333;
        margin-bottom: 8px;
    }

    .form-group input {
        width: 100%;
        padding: 12px;
        font-size: 14px;
        border: 1px solid #ddd;
        border-radius: 4px;
        box-sizing: border-box;
    }

    .form-group input:focus {
        outline: none;
        border-color: #4CAF50;
    }

    .login-button {
        width: 100%;
        padding: 12px;
        font-size: 16px;
        font-weight: 500;
        color: white;
        background-color: #4CAF50;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        transition: background-color 0.3s;
    }

    .login-button:hover {
        background-color: #45a049;
    }

    .login-button:active {
        background-color: #3d8b40;
    }
</style>
{% endblock %}

{% block content %}
<div class="login-container">
    <div class="login-header">
        <h1>대학교 데이터 시각화 대시보드</h1>
        <p>로그인하여 시스템에 접근하세요</p>
    </div>

    <form method="post" action="{% url 'accounts:login' %}">
        {% csrf_token %}

        <div class="form-group">
            <label for="username">아이디</label>
            <input
                type="text"
                id="username"
                name="username"
                placeholder="아이디를 입력하세요"
                required
                autofocus
            >
        </div>

        <div class="form-group">
            <label for="password">비밀번호</label>
            <input
                type="password"
                id="password"
                name="password"
                placeholder="비밀번호를 입력하세요"
                required
            >
        </div>

        <button type="submit" class="login-button">로그인</button>
    </form>
</div>
{% endblock %}

{% block extra_js %}
<script>
    // 엔터 키로 로그인 가능하도록 (폼 기본 동작이므로 추가 코드 불필요)
    // 키보드 접근성 자동 지원 (탭 키로 필드 간 이동)
</script>
{% endblock %}
```

**템플릿 주요 요소**:

1. **UI/UX 요구사항 반영** (유스케이스 섹션 9):
   - 페이지 제목: "대학교 데이터 시각화 대시보드"
   - 아이디 입력 필드 (type="text", required, autofocus)
   - 비밀번호 입력 필드 (type="password", required)
   - 로그인 버튼 (type="submit")
   - placeholder로 사용자 안내
   - 자동 포커스 (autofocus 속성)

2. **보안 요소**:
   - `{% csrf_token %}`: Django CSRF 보호
   - POST 메서드 사용
   - 비밀번호 필드 마스킹 (type="password")

3. **반응형 디자인**:
   - `max-width: 400px`로 모바일/데스크톱 모두 대응
   - `box-sizing: border-box`로 레이아웃 안정성 확보

4. **접근성**:
   - `<label>` 태그와 `for` 속성 연결
   - 키보드 네비게이션 지원 (HTML 기본 동작)
   - 엔터 키로 제출 가능 (폼 기본 동작)

#### 3.2.3 테스트 실행 및 검증

**실행 명령어**:
```bash
pytest accounts/tests/test_views.py::TestLoginView -v
```

**예상 결과**: 모든 테스트 통과 (Green Phase)

---

### 3.3 Phase 3: 코드 리팩토링 (TDD Refactor Phase)

**목표**: 테스트를 통과시킨 상태에서 코드 품질 개선

#### 3.3.1 리팩토링 항목

1. **중복 코드 제거**:
   - 현재 구조에서는 중복이 거의 없음
   - 필요 시 헬퍼 함수 추가 고려 (예: `validate_login_input()`)

2. **변수명 명확화**:
   - 현재 변수명이 이미 충분히 명확함 (username, password, user)

3. **에러 메시지 상수화** (선택적):
   - 에러 메시지를 별도 파일로 분리할 수 있으나, MVP 단계에서는 불필요

**리팩토링 후에도 테스트 통과 확인**:
```bash
pytest accounts/tests/test_views.py::TestLoginView -v
```

---

### 3.4 Phase 4: E2E 테스트 작성

**목표**: 실제 사용자 관점에서 로그인 플로우 테스트

#### 3.4.1 E2E 테스트 시나리오

**파일**: `accounts/tests/test_login_e2e.py`

**시나리오**:

1. **E2E-001: 신규 사용자의 전체 로그인 플로우**
   - 사용자가 로그인 페이지에 접근
   - 유효한 아이디/비밀번호 입력
   - 로그인 버튼 클릭
   - 메인 대시보드로 이동 확인
   - 네비게이션 바에 사용자 이름 표시 확인

2. **E2E-002: 로그인 실패 후 재시도**
   - 사용자가 잘못된 비밀번호 입력
   - 에러 메시지 확인
   - 올바른 비밀번호로 재시도
   - 로그인 성공 및 대시보드 이동 확인

**구현 예시**:

```python
# accounts/tests/test_login_e2e.py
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
```

**실행 명령어**:
```bash
pytest accounts/tests/test_login_e2e.py -v
```

---

## 4. 데이터베이스 연동

### 4.1 사용자 테이블 확인

**테이블**: `users` (이미 마이그레이션 완료)

**컬럼**:
- `id`: BIGINT (Primary Key)
- `username`: VARCHAR(255) (Unique, Not Null)
- `password`: VARCHAR(255) (Not Null) - Django가 자동으로 해시 처리
- `role`: VARCHAR(10) ('admin', 'viewer')
- `first_name`, `last_name`, `email` 등 Django 기본 필드

### 4.2 테스트 사용자 생성

**방법 1: Django Admin을 통한 생성**
```bash
python manage.py createsuperuser
```

**방법 2: Django Shell을 통한 생성**
```bash
python manage.py shell
```
```python
from django.contrib.auth import get_user_model
User = get_user_model()

# 관리자 사용자 생성
admin_user = User.objects.create_user(
    username='admin',
    password='AdminPass123!',
    role='admin'
)

# 조회자 사용자 생성
viewer_user = User.objects.create_user(
    username='viewer',
    password='ViewerPass123!',
    role='viewer'
)
```

**방법 3: 마이그레이션 스크립트로 자동 생성** (권장)

**파일**: `accounts/migrations/0002_create_test_users.py`

```python
from django.db import migrations
from django.contrib.auth.hashers import make_password


def create_test_users(apps, schema_editor):
    """테스트용 사용자 생성"""
    User = apps.get_model('accounts', 'User')

    # 관리자 사용자
    User.objects.get_or_create(
        username='admin',
        defaults={
            'password': make_password('AdminPass123!'),
            'role': 'admin',
            'is_staff': True,
        }
    )

    # 조회자 사용자
    User.objects.get_or_create(
        username='viewer',
        defaults={
            'password': make_password('ViewerPass123!'),
            'role': 'viewer',
        }
    )


def remove_test_users(apps, schema_editor):
    """테스트 사용자 삭제 (롤백용)"""
    User = apps.get_model('accounts', 'User')
    User.objects.filter(username__in=['admin', 'viewer']).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_test_users, remove_test_users),
    ]
```

**실행**:
```bash
python manage.py makemigrations accounts --name create_test_users
python manage.py migrate accounts
```

---

## 5. 보안 고려사항

### 5.1 Django 설정 확인

**파일**: `data_dashboard/settings.py`

**필수 설정**:

```python
# 세션 보안
SESSION_COOKIE_HTTPONLY = True  # JavaScript로 쿠키 접근 차단 (XSS 방지)
SESSION_COOKIE_SECURE = True    # HTTPS에서만 쿠키 전송 (운영 환경)
SESSION_COOKIE_SAMESITE = 'Lax' # CSRF 공격 방지
SESSION_COOKIE_AGE = 3600 * 24  # 세션 유효 시간: 24시간

# CSRF 보호 (Django 기본 활성화)
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True  # 운영 환경

# 비밀번호 해싱 (Django 기본 설정 확인)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]
```

### 5.2 보안 취약점 대응

1. **비밀번호 평문 저장 금지**:
   - Django가 자동으로 PBKDF2 알고리즘으로 해시 처리
   - `User.objects.create_user()`는 자동으로 해시 처리
   - 직접 `User()` 생성 시 `set_password()` 메서드 사용 필수

2. **SQL Injection 방지**:
   - Django ORM 사용으로 자동 방어
   - Raw SQL 사용 금지

3. **XSS 공격 방지**:
   - Django 템플릿 엔진이 자동으로 HTML 이스케이프 처리
   - `SESSION_COOKIE_HTTPONLY = True` 설정

4. **CSRF 공격 방지**:
   - 모든 POST 폼에 `{% csrf_token %}` 포함
   - Django CSRF 미들웨어 활성화 (기본값)

5. **브루트 포스 공격 방지** (MVP 단계에서는 미구현):
   - 향후 고려사항: django-axes 라이브러리 도입
   - 로그인 시도 횟수 제한 기능

6. **정보 노출 제한** (유스케이스 섹션 8.2):
   - 아이디 존재 여부를 유추할 수 없도록 통합 에러 메시지 사용
   - "아이디 또는 비밀번호가 일치하지 않습니다." (아이디/비밀번호 구분 안 함)

---

## 6. 성능 고려사항

### 6.1 데이터베이스 쿼리 최적화

1. **인덱스 활용**:
   - `username` 필드는 `UNIQUE` 제약으로 자동 인덱스 생성
   - 로그인 시 `WHERE username = ?` 쿼리는 인덱스 스캔으로 빠른 조회 보장

2. **쿼리 횟수 최소화**:
   - Django `authenticate()` 함수는 단일 쿼리로 사용자 조회
   - 비밀번호 해시 비교는 메모리에서 처리 (DB 접근 없음)

3. **세션 저장소**:
   - Django 기본 세션 저장소: 데이터베이스 (`django_session` 테이블)
   - MVP 단계에서는 충분, 향후 Redis 캐시로 전환 고려

### 6.2 응답 시간 목표 (유스케이스 섹션 8.1)

- **로그인 요청의 평균 응답 시간**: 1초 이내
- **데이터베이스 조회 시간**: 100ms 이내
- **동시 로그인 처리**: 최소 10명 이상

**성능 테스트** (추후 진행 가능):
```bash
# Apache Bench를 활용한 부하 테스트
ab -n 100 -c 10 http://localhost:8000/accounts/login
```

---

## 7. 에러 처리

### 7.1 예외 상황 처리

| 예외 상황 | HTTP 상태 코드 | 에러 메시지 | 처리 방법 |
|-----------|---------------|------------|-----------|
| 아이디 또는 비밀번호 미입력 | 200 | "아이디와 비밀번호를 모두 입력해주세요." | 로그인 폼 재렌더링 |
| 존재하지 않는 아이디 | 200 | "아이디 또는 비밀번호가 일치하지 않습니다." | 로그인 폼 재렌더링 |
| 비밀번호 불일치 | 200 | "아이디 또는 비밀번호가 일치하지 않습니다." | 로그인 폼 재렌더링 |
| 데이터베이스 연결 실패 | 500 | "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요." | 500 에러 페이지 표시 |

### 7.2 데이터베이스 오류 처리

**추가 구현** (선택적):

```python
from django.db import OperationalError
import logging

logger = logging.getLogger(__name__)

def login_view(request):
    """로그인 뷰 (DB 오류 처리 추가)"""
    if request.user.is_authenticated:
        return redirect('dashboards:main')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username or not password:
            messages.error(request, '아이디와 비밀번호를 모두 입력해주세요.')
            return render(request, 'accounts/login.html')

        try:
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return redirect('dashboards:main')
            else:
                messages.error(request, '아이디 또는 비밀번호가 일치하지 않습니다.')
                return render(request, 'accounts/login.html')

        except OperationalError as e:
            # 데이터베이스 연결 오류 처리
            logger.error(f"Database connection error during login: {str(e)}")
            messages.error(request, '일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.')
            return render(request, 'accounts/login.html', status=500)

    return render(request, 'accounts/login.html')
```

---

## 8. 테스트 실행 계획

### 8.1 TDD 프로세스 흐름

```
1. RED Phase:
   - 테스트 작성 (test_views.py)
   - 테스트 실행 → 실패 확인

2. GREEN Phase:
   - views.py 구현
   - login.html 작성
   - 테스트 실행 → 성공 확인

3. REFACTOR Phase:
   - 코드 품질 개선
   - 테스트 실행 → 여전히 성공 확인

4. E2E Phase:
   - E2E 테스트 작성 (test_login_e2e.py)
   - 테스트 실행 → 성공 확인
```

### 8.2 테스트 커버리지 목표

- **단위 테스트 커버리지**: 90% 이상
- **E2E 테스트 커버리지**: 주요 사용자 플로우 100%

**커버리지 측정**:
```bash
pytest --cov=accounts --cov-report=html
```

**결과 확인**:
```bash
open htmlcov/index.html
```

---

## 9. 배포 전 체크리스트

### 9.1 기능 검증

- [ ] 로그인 폼이 정상적으로 렌더링되는가?
- [ ] 유효한 아이디/비밀번호로 로그인 성공하는가?
- [ ] 로그인 성공 시 메인 대시보드로 리디렉션되는가?
- [ ] 잘못된 아이디/비밀번호로 로그인 실패하는가?
- [ ] 에러 메시지가 명확하게 표시되는가?
- [ ] 이미 로그인된 사용자는 로그인 페이지를 건너뛰는가?
- [ ] 세션 쿠키가 정상적으로 발급되는가?

### 9.2 보안 검증

- [ ] CSRF 토큰이 모든 POST 요청에 포함되는가?
- [ ] 비밀번호가 평문으로 저장되지 않는가?
- [ ] 세션 쿠키에 `HttpOnly` 플래그가 설정되어 있는가?
- [ ] 에러 메시지가 정보를 노출하지 않는가?

### 9.3 성능 검증

- [ ] 로그인 요청이 1초 이내에 완료되는가?
- [ ] 동시 로그인 요청을 처리할 수 있는가?

### 9.4 테스트 검증

- [ ] 모든 단위 테스트가 통과하는가?
- [ ] 모든 E2E 테스트가 통과하는가?
- [ ] 테스트 커버리지가 90% 이상인가?

### 9.5 문서화 검증

- [ ] 이 구현 계획 문서가 최신 상태인가?
- [ ] 코드에 적절한 주석이 달려 있는가?
- [ ] 유스케이스 문서와 일치하는가?

---

## 10. 구현 순서 요약

**전체 소요 시간**: 약 4시간

| 단계 | 작업 내용 | 소요 시간 | 완료 표시 |
|------|-----------|-----------|----------|
| 1 | 단위 테스트 작성 (test_views.py) | 30분 | [ ] |
| 2 | 테스트 실행 및 실패 확인 (Red) | 5분 | [ ] |
| 3 | 로그인 뷰 구현 (views.py) | 30분 | [ ] |
| 4 | 로그인 템플릿 작성 (login.html) | 45분 | [ ] |
| 5 | 테스트 실행 및 성공 확인 (Green) | 10분 | [ ] |
| 6 | 코드 리팩토링 (Refactor) | 20분 | [ ] |
| 7 | E2E 테스트 작성 (test_login_e2e.py) | 30분 | [ ] |
| 8 | 테스트 사용자 생성 (마이그레이션) | 15분 | [ ] |
| 9 | 통합 테스트 실행 | 15분 | [ ] |
| 10 | 수동 테스트 및 UI 확인 | 30분 | [ ] |
| 11 | 문서 업데이트 | 10분 | [ ] |

---

## 11. 참고 자료

### 11.1 내부 문서
- `/docs/usecases/1-user-authentication/spec.md` - 사용자 인증 유스케이스
- `/docs/common-modules.md` - 공통 모듈 (User 모델, 데코레이터, 세션 설정)
- `/docs/prd.md` - 제품 요구사항 정의서
- `/docs/database.md` - 데이터베이스 스키마 (users 테이블)
- `/docs/userflow.md` - Flow 1: 사용자 인증 플로우
- `/docs/rules/tdd.md` - TDD 프로세스 가이드라인

### 11.2 외부 문서
- [Django Authentication System 공식 문서](https://docs.djangoproject.com/en/stable/topics/auth/)
- [Django Session Framework 공식 문서](https://docs.djangoproject.com/en/stable/topics/http/sessions/)
- [Django CSRF Protection 공식 문서](https://docs.djangoproject.com/en/stable/ref/csrf/)
- [OWASP 인증 보안 가이드](https://owasp.org/www-project-web-security-testing-guide/)

---

## 12. 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0 | 2025-11-04 | CTO | 초기 작성 - 로그인 페이지 구현 계획 정의 |

---

## 부록 A: 주요 파일 경로 정리

```
accounts/
├── views.py                          # 로그인 뷰 구현
├── urls.py                           # URL 라우팅 (이미 설정 완료)
├── models.py                         # User 모델 (이미 정의 완료)
├── decorators.py                     # admin_required 데코레이터 (이미 구현 완료)
├── utils.py                          # 헬퍼 함수 (이미 구현 완료)
├── templates/
│   └── accounts/
│       └── login.html                # 로그인 페이지 템플릿 (신규 작성)
├── tests/
│   ├── test_views.py                 # 로그인 뷰 단위 테스트 (신규 작성)
│   └── test_login_e2e.py             # 로그인 E2E 테스트 (신규 작성)
└── migrations/
    └── 0002_create_test_users.py     # 테스트 사용자 생성 마이그레이션 (신규 작성)

templates/
└── base.html                         # 베이스 템플릿 (이미 작성 완료)

data_dashboard/
├── settings.py                       # Django 설정 (세션 보안 설정 확인)
└── urls.py                           # 프로젝트 URL 라우팅 (이미 설정 완료)
```

---

## 부록 B: 테스트 실행 명령어 정리

```bash
# 단위 테스트만 실행
pytest accounts/tests/test_views.py::TestLoginView -v

# E2E 테스트만 실행
pytest accounts/tests/test_login_e2e.py -v

# accounts 앱 전체 테스트 실행
pytest accounts/ -v

# 커버리지 포함 실행
pytest accounts/ --cov=accounts --cov-report=html --cov-report=term-missing

# 특정 테스트만 실행
pytest accounts/tests/test_views.py::TestLoginView::test_successful_login_with_valid_credentials -v

# 병렬 실행 (속도 향상)
pytest accounts/ -n auto
```

---

## 부록 C: 개발 서버 실행 및 수동 테스트

```bash
# 개발 서버 실행
python manage.py runserver

# 브라우저에서 접속
# http://localhost:8000/accounts/login

# 테스트 계정:
# - 관리자: admin / AdminPass123!
# - 조회자: viewer / ViewerPass123!
```

**수동 테스트 시나리오**:
1. 로그인 페이지 접근 → 폼 정상 표시 확인
2. 빈 아이디로 로그인 시도 → 에러 메시지 확인
3. 잘못된 비밀번호로 로그인 시도 → 에러 메시지 확인
4. 올바른 아이디/비밀번호로 로그인 → 대시보드로 리디렉션 확인
5. 이미 로그인된 상태에서 로그인 페이지 접근 → 대시보드로 리디렉션 확인
6. 브라우저 쿠키 확인 → 세션 쿠키 발급 확인

---

## 결론

이 구현 계획을 따라 TDD 프로세스를 엄격히 준수하여 로그인 페이지를 개발하면, 높은 코드 품질과 테스트 커버리지를 보장하면서도 빠른 속도로 MVP를 완성할 수 있습니다.

**핵심 원칙**:
1. **테스트 우선**: 코드를 작성하기 전에 항상 테스트를 먼저 작성
2. **최소 구현**: 테스트를 통과시키는 최소한의 코드만 작성
3. **점진적 개선**: 작은 단위로 구현하고 지속적으로 리팩토링
4. **DRY 원칙**: 공통 모듈(User 모델, 데코레이터 등)을 최대한 활용
5. **보안 우선**: 모든 보안 요구사항을 구현 단계에서 반영

**다음 단계**:
- 로그인 페이지 구현 완료 후 → **데이터 업로드 페이지 (Page 2)** 구현 시작
- 병렬 개발 가능: 다른 개발자가 **메인 대시보드 (Page 3)** 동시 개발 가능