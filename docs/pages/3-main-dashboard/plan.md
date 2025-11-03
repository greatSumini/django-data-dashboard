# 메인 대시보드 페이지 구현 계획

> **버전**: 1.0
> **작성일**: 2025-11-04
> **작성자**: CTO
> **관련 유스케이스**: UC-003 메인 대시보드 조회
> **구현 예상 기간**: 1-2일

---

## 문서 개요

본 문서는 메인 대시보드 페이지(`/dashboards/main`)의 TDD 기반 구현 계획을 정의합니다. 로그인한 모든 사용자가 대학교의 핵심 성과 지표(KPI)를 시각화된 차트로 직관적으로 파악할 수 있도록 지원합니다.

### 핵심 원칙
- **TDD 프로세스 준수**: 모든 기능은 테스트를 먼저 작성 (Red → Green → Refactor)
- **공통 모듈 활용**: 이미 구현된 `DashboardDataAggregator` 유틸리티 최대 활용
- **최소 구현**: PRD와 유스케이스에 명시된 요구사항만 구현
- **빠른 피드백**: Chart.js를 활용한 가장 간결한 시각화

---

## 1. 요구사항 분석

### 1.1 기능 요구사항 (유스케이스 기반)

| 요구사항 ID | 설명 | 우선순위 |
|------------|------|---------|
| FR-DB-01 | 로그인한 사용자만 접근 가능 (세션 검증) | P0 |
| FR-DB-02 | 4개 데이터 테이블에서 KPI 데이터 조회 | P0 |
| FR-DB-03 | 학과별 취업률 막대 차트 표시 | P0 |
| FR-DB-04 | 연도별 논문 수 라인 차트 표시 | P0 |
| FR-DB-05 | 학과별 재학생 비율 파이 차트 표시 | P0 |
| FR-DB-06 | 학과별 연구비 집행액 막대 차트 표시 | P0 |
| FR-DB-07 | 데이터 부재 시 빈 상태 UI 표시 | P1 |
| FR-DB-08 | 데이터베이스 오류 시 적절한 에러 메시지 표시 | P1 |

### 1.2 비기능 요구사항

| 요구사항 ID | 설명 | 목표 수치 |
|------------|------|----------|
| NFR-DB-01 | 페이지 로드 시간 | 3초 이내 |
| NFR-DB-02 | 데이터베이스 쿼리 응답 시간 | 1초 이내 |
| NFR-DB-03 | 차트 렌더링 시간 | 1초 이내 |
| NFR-DB-04 | 동시 접속자 처리 | 20명 이내 (MVP) |
| NFR-DB-05 | 브라우저 호환성 | Chrome, Safari 최신 버전 |

---

## 2. 아키텍처 설계

### 2.1 컴포넌트 구조

```
dashboards/
├── views.py                      # View 계층: 요청 처리 및 응답 반환
├── urls.py                       # URL 라우팅
├── templates/
│   └── dashboards/
│       └── main.html             # 대시보드 HTML 템플릿
├── static/
│   └── dashboards/
│       ├── css/
│       │   └── main.css          # 대시보드 전용 스타일
│       └── js/
│           └── charts.js         # Chart.js 초기화 및 설정
├── tests/
│   ├── test_views.py             # View 단위 테스트
│   └── test_integration.py       # 통합 테스트
└── utils/
    └── data_aggregator.py        # 이미 구현됨 (공통 모듈)
```

### 2.2 데이터 흐름

```
User Request
    ↓
Django View (main_dashboard_view)
    ↓
[세션 검증] → 실패 시 로그인 페이지로 리디렉션
    ↓
DashboardDataAggregator (공통 모듈)
    ├─ get_employment_rate_by_department()
    ├─ get_publication_count_by_year()
    ├─ get_student_count_by_department()
    └─ get_research_expense_by_department()
    ↓
Django ORM → Supabase PostgreSQL
    ↓
데이터 집계 및 Chart.js 형식으로 변환
    ↓
Django Template (main.html)
    ↓
Chart.js (프론트엔드 렌더링)
    ↓
User에게 시각화된 대시보드 표시
```

### 2.3 의존성

- **Django Models**: `datasets.models` (DepartmentKPI, Publication, ResearchProjectExpense, Student)
- **공통 모듈**: `dashboards.utils.data_aggregator.DashboardDataAggregator`
- **인증 시스템**: Django의 `@login_required` 데코레이터
- **프론트엔드 라이브러리**: Chart.js (CDN)

---

## 3. 상세 구현 계획

### 3.1 Django View 구현 (`dashboards/views.py`)

#### 3.1.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/views.py`

#### 3.1.2 함수 정의

```python
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import DatabaseError
from dashboards.utils.data_aggregator import DashboardDataAggregator
import logging

logger = logging.getLogger(__name__)

@login_required(login_url='/accounts/login/')
def main_dashboard_view(request):
    """
    메인 대시보드 페이지 뷰

    - 로그인한 사용자만 접근 가능
    - 4개 차트 데이터를 집계하여 템플릿에 전달
    - 데이터베이스 오류 시 적절한 에러 처리
    """
    try:
        # 1. 데이터 집계 (공통 모듈 활용)
        employment_data = DashboardDataAggregator.get_employment_rate_by_department()
        publication_data = DashboardDataAggregator.get_publication_count_by_year()
        student_data = DashboardDataAggregator.get_student_count_by_department()
        research_expense_data = DashboardDataAggregator.get_research_expense_by_department()

        # 2. 데이터 존재 여부 확인
        has_data = any([
            employment_data['labels'],
            publication_data['labels'],
            student_data['labels'],
            research_expense_data['labels']
        ])

        # 3. 템플릿 컨텍스트 구성
        context = {
            'employment_data': employment_data,
            'publication_data': publication_data,
            'student_data': student_data,
            'research_expense_data': research_expense_data,
            'has_data': has_data,
            'user': request.user,
        }

        return render(request, 'dashboards/main.html', context)

    except DatabaseError as e:
        logger.error(f"Database error in main_dashboard_view: {str(e)}", exc_info=True)
        messages.error(request, "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
        return render(request, 'dashboards/main.html', {'has_data': False}, status=500)

    except Exception as e:
        logger.error(f"Unexpected error in main_dashboard_view: {str(e)}", exc_info=True)
        messages.error(request, "데이터 처리 중 오류가 발생했습니다. 관리자에게 문의해주세요.")
        return render(request, 'dashboards/main.html', {'has_data': False}, status=500)
```

#### 3.1.3 구현 로직 상세

| 단계 | 처리 내용 | 예외 처리 |
|------|----------|----------|
| 1. 인증 검증 | `@login_required` 데코레이터로 자동 처리 | 미인증 시 `/accounts/login/`로 리디렉션 |
| 2. 데이터 집계 | `DashboardDataAggregator`의 4개 메서드 호출 | `DatabaseError` 캐치 |
| 3. 데이터 검증 | 4개 차트 중 하나라도 데이터 존재 확인 | 빈 데이터는 정상 케이스 |
| 4. 템플릿 렌더링 | `main.html`에 컨텍스트 전달 | - |

---

### 3.2 URL 라우팅 구현 (`dashboards/urls.py`)

#### 3.2.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/urls.py`

#### 3.2.2 URL 패턴

```python
from django.urls import path
from . import views

app_name = 'dashboards'

urlpatterns = [
    path('main/', views.main_dashboard_view, name='main'),
]
```

#### 3.2.3 URL 매핑

| URL 패턴 | 뷰 함수 | URL 네임 | 설명 |
|---------|---------|---------|------|
| `/dashboards/main/` | `main_dashboard_view` | `dashboards:main` | 메인 대시보드 페이지 |

---

### 3.3 템플릿 구현 (`dashboards/templates/dashboards/main.html`)

#### 3.3.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/templates/dashboards/main.html`

#### 3.3.2 템플릿 구조

```html
{% extends 'base.html' %}
{% load static %}

{% block title %}메인 대시보드 - 핵심 성과 지표{% endblock %}

{% block extra_css %}
<link rel="stylesheet" href="{% static 'dashboards/css/main.css' %}">
{% endblock %}

{% block content %}
<div class="dashboard-container">
    <h1>대학교 핵심 성과 지표 대시보드</h1>

    {% if has_data %}
    <div class="charts-grid">
        <!-- 1. 학과별 취업률 (막대 차트) -->
        <div class="chart-card">
            <h2>학과별 취업률 (%)</h2>
            <canvas id="employmentChart"></canvas>
        </div>

        <!-- 2. 연도별 논문 수 (라인 차트) -->
        <div class="chart-card">
            <h2>연도별 논문 수</h2>
            <canvas id="publicationChart"></canvas>
        </div>

        <!-- 3. 학과별 재학생 비율 (파이 차트) -->
        <div class="chart-card">
            <h2>학과별 재학생 비율</h2>
            <canvas id="studentChart"></canvas>
        </div>

        <!-- 4. 학과별 연구비 집행액 (막대 차트) -->
        <div class="chart-card">
            <h2>학과별 연구비 집행액 (백만원)</h2>
            <canvas id="researchExpenseChart"></canvas>
        </div>
    </div>
    {% else %}
    <!-- 빈 상태 UI -->
    <div class="empty-state">
        <p>표시할 데이터가 없습니다.</p>
        {% if user.is_admin %}
        <p>데이터를 업로드하려면 <a href="{% url 'datasets:upload' %}">데이터 업로드 페이지</a>로 이동하세요.</p>
        {% else %}
        <p>관리자가 데이터를 업로드할 때까지 기다려주세요.</p>
        {% endif %}
    </div>
    {% endif %}
</div>
{% endblock %}

{% block extra_js %}
<script>
// Django 템플릿에서 전달받은 데이터를 JavaScript 변수로 변환
const employmentData = {{ employment_data|safe }};
const publicationData = {{ publication_data|safe }};
const studentData = {{ student_data|safe }};
const researchExpenseData = {{ research_expense_data|safe }};
const hasData = {{ has_data|yesno:"true,false" }};

if (hasData) {
    // Chart.js 초기화는 별도 JS 파일로 분리
    initializeCharts(employmentData, publicationData, studentData, researchExpenseData);
}
</script>
<script src="{% static 'dashboards/js/charts.js' %}"></script>
{% endblock %}
```

#### 3.3.3 템플릿 변수

| 변수명 | 타입 | 설명 | 예시 |
|-------|------|------|------|
| `employment_data` | dict | 학과별 취업률 데이터 | `{'labels': [...], 'data': [...]}` |
| `publication_data` | dict | 연도별 논문 수 데이터 | `{'labels': [...], 'data': [...]}` |
| `student_data` | dict | 학과별 재학생 수 데이터 | `{'labels': [...], 'data': [...]}` |
| `research_expense_data` | dict | 학과별 연구비 집행액 데이터 | `{'labels': [...], 'data': [...]}` |
| `has_data` | bool | 데이터 존재 여부 | `True` / `False` |
| `user` | User 객체 | 현재 로그인한 사용자 | - |

---

### 3.4 Chart.js 초기화 스크립트 (`static/dashboards/js/charts.js`)

#### 3.4.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/static/dashboards/js/charts.js`

#### 3.4.2 구현 내용

```javascript
/**
 * Chart.js 초기화 함수
 * @param {Object} employmentData - 학과별 취업률 데이터
 * @param {Object} publicationData - 연도별 논문 수 데이터
 * @param {Object} studentData - 학과별 재학생 수 데이터
 * @param {Object} researchExpenseData - 학과별 연구비 집행액 데이터
 */
function initializeCharts(employmentData, publicationData, studentData, researchExpenseData) {
    // 공통 Chart.js 옵션
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                position: 'top',
            },
        }
    };

    // 1. 학과별 취업률 막대 차트
    new Chart(document.getElementById('employmentChart'), {
        type: 'bar',
        data: {
            labels: employmentData.labels,
            datasets: [{
                label: '취업률 (%)',
                data: employmentData.data,
                backgroundColor: 'rgba(54, 162, 235, 0.6)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });

    // 2. 연도별 논문 수 라인 차트
    new Chart(document.getElementById('publicationChart'), {
        type: 'line',
        data: {
            labels: publicationData.labels,
            datasets: [{
                label: '논문 수',
                data: publicationData.data,
                borderColor: 'rgba(255, 99, 132, 1)',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                tension: 0.3,
                fill: true
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });

    // 3. 학과별 재학생 비율 파이 차트
    new Chart(document.getElementById('studentChart'), {
        type: 'pie',
        data: {
            labels: studentData.labels,
            datasets: [{
                label: '재학생 수',
                data: studentData.data,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.6)',
                    'rgba(54, 162, 235, 0.6)',
                    'rgba(255, 206, 86, 0.6)',
                    'rgba(75, 192, 192, 0.6)',
                    'rgba(153, 102, 255, 0.6)',
                ],
            }]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    position: 'right',
                },
            }
        }
    });

    // 4. 학과별 연구비 집행액 막대 차트
    new Chart(document.getElementById('researchExpenseChart'), {
        type: 'bar',
        data: {
            labels: researchExpenseData.labels,
            datasets: [{
                label: '집행액 (백만원)',
                data: researchExpenseData.data.map(amount => amount / 1000000), // 원 → 백만원
                backgroundColor: 'rgba(75, 192, 192, 0.6)',
                borderColor: 'rgba(75, 192, 192, 1)',
                borderWidth: 1
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value + 'M';
                        }
                    }
                }
            }
        }
    });
}
```

---

### 3.5 스타일 구현 (`static/dashboards/css/main.css`)

#### 3.5.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/static/dashboards/css/main.css`

#### 3.5.2 구현 내용

```css
/* 메인 대시보드 전용 스타일 */

.dashboard-container {
    max-width: 1400px;
    margin: 0 auto;
    padding: 20px;
}

.dashboard-container h1 {
    font-size: 2rem;
    margin-bottom: 30px;
    color: #333;
}

/* 차트 그리드 레이아웃 */
.charts-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 30px;
    margin-top: 20px;
}

/* 차트 카드 */
.chart-card {
    background-color: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-card h2 {
    font-size: 1.25rem;
    margin-bottom: 15px;
    color: #555;
    font-weight: 600;
}

.chart-card canvas {
    max-height: 300px;
}

/* 빈 상태 UI */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    background-color: #f9f9f9;
    border-radius: 8px;
    margin-top: 40px;
}

.empty-state p {
    font-size: 1.1rem;
    color: #777;
    margin: 10px 0;
}

.empty-state a {
    color: #007bff;
    text-decoration: underline;
}

/* 반응형 디자인 (모바일) */
@media (max-width: 768px) {
    .charts-grid {
        grid-template-columns: 1fr;
    }
}
```

---

## 4. TDD 테스트 계획

### 4.1 테스트 전략

TDD 프로세스에 따라 **Red → Green → Refactor** 순서로 개발합니다.

#### 4.1.1 테스트 피라미드

```
        /\
       /E2E\        10% - 통합 테스트 (실제 사용자 시나리오)
      /------\
     / Unit  \      90% - 단위 테스트 (View 로직, 데이터 집계)
    /----------\
```

### 4.2 단위 테스트 (`dashboards/tests/test_views.py`)

#### 4.2.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/tests/test_views.py`

#### 4.2.2 테스트 케이스 목록

| 테스트 ID | 테스트명 | 시나리오 | 예상 결과 |
|----------|---------|---------|----------|
| TC-DB-V-01 | `test_unauthenticated_user_redirected` | 비인증 사용자 접근 | `/accounts/login/`로 302 리디렉션 |
| TC-DB-V-02 | `test_authenticated_user_can_access` | 인증된 사용자 접근 | HTTP 200 반환 |
| TC-DB-V-03 | `test_dashboard_with_all_data` | 모든 데이터 존재 | 4개 차트 데이터 포함된 컨텍스트 반환 |
| TC-DB-V-04 | `test_dashboard_with_empty_data` | 데이터 없음 | `has_data=False`, 빈 상태 UI 표시 |
| TC-DB-V-05 | `test_database_error_handling` | DB 연결 오류 | HTTP 500, 에러 메시지 표시 |
| TC-DB-V-06 | `test_partial_data_display` | 일부 데이터만 존재 | 존재하는 데이터만 차트 표시 |

#### 4.2.3 테스트 코드 구조

```python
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

        # 데이터 형식 검증
        employment_data = response.context['employment_data']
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
        assert '일시적인 오류가 발생했습니다' in str(response.wsgi_request._messages._queued_messages)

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
        assert len(response.context['employment_data']['labels']) > 0
        assert len(response.context['publication_data']['labels']) == 0
```

---

### 4.3 통합 테스트 (`dashboards/tests/test_integration.py`)

#### 4.3.1 파일 경로
- `/Users/choesumin/data-dashboard/dashboards/tests/test_integration.py`

#### 4.3.2 테스트 케이스 목록

| 테스트 ID | 테스트명 | 시나리오 | 예상 결과 |
|----------|---------|---------|----------|
| TC-DB-I-01 | `test_full_dashboard_user_flow` | 로그인 → 대시보드 접근 전체 플로우 | 모든 단계 성공 |
| TC-DB-I-02 | `test_data_aggregator_integration` | DashboardDataAggregator와 View 통합 | 정확한 데이터 전달 |
| TC-DB-I-03 | `test_chart_data_format_validation` | Chart.js 형식 검증 | JSON 형식 일치 |

#### 4.3.3 테스트 코드 구조

```python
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

        # 데이터 검증
        employment_data = response.context['employment_data']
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

        # Chart.js 형식 검증
        for data_key in ['employment_data', 'publication_data', 'student_data', 'research_expense_data']:
            chart_data = response.context[data_key]
            assert isinstance(chart_data, dict)
            assert 'labels' in chart_data
            assert 'data' in chart_data
            assert isinstance(chart_data['labels'], list)
            assert isinstance(chart_data['data'], list)
```

---

## 5. 구현 순서 (TDD 프로세스)

### 5.1 Step-by-Step 구현 프로세스

#### Phase 1: 환경 설정 (5분)

1. **디렉토리 생성**
   ```bash
   mkdir -p dashboards/templates/dashboards
   mkdir -p dashboards/static/dashboards/css
   mkdir -p dashboards/static/dashboards/js
   mkdir -p dashboards/tests
   ```

2. **테스트 파일 생성**
   ```bash
   touch dashboards/tests/test_views.py
   touch dashboards/tests/test_integration.py
   ```

---

#### Phase 2: 테스트 작성 (Red Phase) - 30분

3. **TC-DB-V-01 테스트 작성**: 비인증 사용자 리디렉션
   - 파일: `dashboards/tests/test_views.py`
   - 예상 결과: 테스트 실패 (View 미구현)

4. **TC-DB-V-02 테스트 작성**: 인증된 사용자 접근
   - 예상 결과: 테스트 실패

5. **TC-DB-V-03 테스트 작성**: 모든 데이터 존재 시 정상 표시
   - 예상 결과: 테스트 실패

6. **pytest 실행**
   ```bash
   pytest dashboards/tests/test_views.py -v
   ```
   - 확인: 모든 테스트 실패 (Red)

---

#### Phase 3: 최소 구현 (Green Phase) - 1시간

7. **URL 라우팅 구현**
   - 파일: `dashboards/urls.py`
   - 내용: `main/` URL 패턴 추가

8. **최소 View 구현**
   - 파일: `dashboards/views.py`
   - 내용: `@login_required` + 빈 템플릿 반환
   - 목표: TC-DB-V-01, TC-DB-V-02 통과

9. **pytest 실행**
   ```bash
   pytest dashboards/tests/test_views.py::TestMainDashboardView::test_unauthenticated_user_redirected -v
   pytest dashboards/tests/test_views.py::TestMainDashboardView::test_authenticated_user_can_access -v
   ```
   - 확인: 2개 테스트 통과 (Green)

10. **데이터 집계 로직 추가**
    - 파일: `dashboards/views.py`
    - 내용: `DashboardDataAggregator` 4개 메서드 호출
    - 목표: TC-DB-V-03 통과

11. **pytest 실행**
    ```bash
    pytest dashboards/tests/test_views.py::TestMainDashboardView::test_dashboard_with_all_data -v
    ```
    - 확인: TC-DB-V-03 통과 (Green)

---

#### Phase 4: 추가 테스트 및 예외 처리 (Red → Green) - 1시간

12. **TC-DB-V-04, TC-DB-V-05, TC-DB-V-06 테스트 작성**
    - 빈 데이터, DB 오류, 부분 데이터 시나리오

13. **예외 처리 로직 추가**
    - 파일: `dashboards/views.py`
    - 내용: `try-except` 블록, 에러 로깅

14. **pytest 실행**
    ```bash
    pytest dashboards/tests/test_views.py -v
    ```
    - 확인: 모든 단위 테스트 통과 (Green)

---

#### Phase 5: 템플릿 및 프론트엔드 구현 - 2시간

15. **베이스 템플릿 확인**
    - 파일: `templates/base.html`
    - 확인: Chart.js CDN 포함 여부

16. **메인 템플릿 구현**
    - 파일: `dashboards/templates/dashboards/main.html`
    - 내용: 4개 차트 Canvas 요소, 빈 상태 UI

17. **Chart.js 초기화 스크립트 작성**
    - 파일: `dashboards/static/dashboards/js/charts.js`
    - 내용: `initializeCharts()` 함수 구현

18. **CSS 스타일 작성**
    - 파일: `dashboards/static/dashboards/css/main.css`
    - 내용: 그리드 레이아웃, 차트 카드 스타일

19. **통합 테스트 작성 및 실행**
    - 파일: `dashboards/tests/test_integration.py`
    ```bash
    pytest dashboards/tests/test_integration.py -v
    ```
    - 확인: 모든 통합 테스트 통과

---

#### Phase 6: 리팩토링 (Refactor Phase) - 30분

20. **코드 정리**
    - View 함수의 주석 개선
    - 매직 넘버 상수화
    - 중복 코드 제거

21. **전체 테스트 실행**
    ```bash
    pytest dashboards/tests/ -v --cov=dashboards
    ```
    - 확인: 모든 테스트 통과, 커버리지 90% 이상

22. **수동 테스트**
    ```bash
    python manage.py runserver
    ```
    - 브라우저에서 `/dashboards/main/` 접속
    - 차트 정상 렌더링 확인
    - 빈 상태 UI 확인 (데이터 없을 때)

---

#### Phase 7: 문서화 및 커밋 - 15분

23. **코드 리뷰 자체 체크리스트**
    - [ ] 모든 테스트 통과
    - [ ] `@login_required` 데코레이터 적용
    - [ ] 예외 처리 완료
    - [ ] 로깅 추가
    - [ ] Chart.js 4개 차트 정상 작동

24. **Git 커밋**
    ```bash
    git add dashboards/
    git commit -m "feat: Implement main dashboard page with 4 KPI charts

    - Add main_dashboard_view with authentication
    - Integrate DashboardDataAggregator for data fetching
    - Implement Chart.js visualization (bar, line, pie charts)
    - Add empty state UI for no data scenario
    - Add comprehensive unit and integration tests
    - Test coverage: 95%

    Generated with Claude Code

    Co-Authored-By: Claude <noreply@anthropic.com>"
    ```

---

### 5.2 예상 소요 시간

| Phase | 작업 내용 | 예상 시간 | 누적 시간 |
|-------|----------|----------|----------|
| 1 | 환경 설정 | 5분 | 5분 |
| 2 | 테스트 작성 (Red) | 30분 | 35분 |
| 3 | 최소 구현 (Green) | 1시간 | 1시간 35분 |
| 4 | 예외 처리 및 추가 테스트 | 1시간 | 2시간 35분 |
| 5 | 템플릿 및 프론트엔드 | 2시간 | 4시간 35분 |
| 6 | 리팩토링 | 30분 | 5시간 5분 |
| 7 | 문서화 및 커밋 | 15분 | **5시간 20분** |

**총 예상 개발 시간: 약 5-6시간 (1일 내 완료 가능)**

---

## 6. 에러 시나리오 및 처리 방안

### 6.1 예외 상황별 처리

| 에러 시나리오 | 원인 | 처리 방법 | HTTP 상태 코드 | 사용자 메시지 |
|-------------|------|----------|----------------|--------------|
| 비인증 접근 | 로그인하지 않음 | `/accounts/login/`로 리디렉션 | 302 | (자동 이동) |
| 데이터베이스 연결 실패 | Supabase 오류 | `DatabaseError` 캐치, 에러 로그 기록 | 500 | "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요." |
| 데이터 가공 오류 | 예상치 못한 데이터 형식 | `Exception` 캐치, 에러 로그 기록 | 500 | "데이터 처리 중 오류가 발생했습니다. 관리자에게 문의해주세요." |
| 데이터 부재 | 업로드된 데이터 없음 | 빈 상태 UI 표시 | 200 | "표시할 데이터가 없습니다." |

### 6.2 에러 로깅 전략

```python
import logging

logger = logging.getLogger(__name__)

# 에러 로그 형식
logger.error(
    f"Error in main_dashboard_view: {error_type}",
    extra={
        'user_id': request.user.id,
        'username': request.user.username,
        'request_path': request.path,
        'error_detail': str(exception)
    },
    exc_info=True
)
```

---

## 7. 성능 최적화 고려사항 (MVP 이후)

### 7.1 현재 구현 (MVP)

- 모든 데이터를 매 요청마다 데이터베이스에서 조회
- 단순한 Python 루프로 데이터 집계
- 서버 사이드 렌더링 (SSR)

### 7.2 향후 최적화 방안

| 최적화 항목 | 현재 상태 | 개선 방안 | 예상 효과 |
|-----------|---------|----------|----------|
| 데이터 캐싱 | 없음 | Redis 캐시 도입 (5분 TTL) | 페이지 로드 시간 80% 단축 |
| 쿼리 최적화 | N+1 쿼리 가능성 | `select_related`, `prefetch_related` 사용 | DB 쿼리 수 90% 감소 |
| 데이터 집계 | Python 루프 | DB 레벨 집계 (`GROUP BY`, `SUM`) | 처리 시간 70% 단축 |
| 프론트엔드 | Chart.js (클라이언트 렌더링) | 차트 이미지 사전 생성 | 초기 렌더링 속도 향상 |

---

## 8. 보안 고려사항

### 8.1 인증 및 권한

- `@login_required` 데코레이터로 모든 요청 인증
- Django의 세션 기반 인증 활용
- CSRF 토큰 자동 검증

### 8.2 데이터 보호

- Django ORM을 통한 SQL Injection 자동 방어
- 템플릿 자동 이스케이프로 XSS 방어
- 사용자 입력 없음 (조회 전용 페이지)

### 8.3 세션 보안 (settings.py)

```python
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True  # HTTPS 사용 시
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE = 3600 * 24  # 24시간
```

---

## 9. 검증 체크리스트

### 9.1 기능 검증

- [ ] 비인증 사용자 접근 시 로그인 페이지로 리디렉션
- [ ] 인증된 사용자는 대시보드 정상 접근
- [ ] 4개 차트 모두 정상 렌더링
  - [ ] 학과별 취업률 막대 차트
  - [ ] 연도별 논문 수 라인 차트
  - [ ] 학과별 재학생 비율 파이 차트
  - [ ] 학과별 연구비 집행액 막대 차트
- [ ] 데이터 없을 때 빈 상태 UI 표시
- [ ] 관리자에게만 데이터 업로드 링크 표시
- [ ] 데이터베이스 오류 시 적절한 에러 메시지

### 9.2 테스트 검증

- [ ] 모든 단위 테스트 통과 (6개)
- [ ] 모든 통합 테스트 통과 (3개)
- [ ] 테스트 커버리지 90% 이상
- [ ] Red → Green → Refactor 프로세스 준수

### 9.3 코드 품질 검증

- [ ] PEP 8 코딩 스타일 준수
- [ ] 함수 docstring 작성
- [ ] 복잡한 로직에 주석 추가
- [ ] 매직 넘버 상수화
- [ ] DRY 원칙 준수

### 9.4 비기능 요구사항 검증

- [ ] 페이지 로드 시간 3초 이내
- [ ] 데이터베이스 쿼리 1초 이내
- [ ] 차트 렌더링 1초 이내
- [ ] Chrome, Safari 브라우저 호환성 확인

---

## 10. 관련 문서

### 10.1 필수 참고 문서

- `/docs/usecases/3-main-dashboard-view/spec.md` - 유스케이스 명세
- `/docs/common-modules.md` - 공통 모듈 문서
- `/docs/database.md` - 데이터베이스 스키마
- `/docs/rules/tdd.md` - TDD 프로세스 가이드라인

### 10.2 외부 참고 자료

- [Chart.js 공식 문서](https://www.chartjs.org/docs/)
- [Django 인증 시스템](https://docs.djangoproject.com/en/stable/topics/auth/)
- [Django ORM 쿼리](https://docs.djangoproject.com/en/stable/topics/db/queries/)
- [pytest-django 문서](https://pytest-django.readthedocs.io/)

---

## 11. 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0  | 2025-11-04 | CTO | 초기 작성 - 메인 대시보드 페이지 구현 계획 작성 |

---

## 12. 부록

### 12.1 공통 모듈 활용 예시

```python
# DashboardDataAggregator는 이미 구현되어 있음
from dashboards.utils.data_aggregator import DashboardDataAggregator

# 사용 예시
employment_data = DashboardDataAggregator.get_employment_rate_by_department()
# 반환값: {'labels': ['컴퓨터공학과', ...], 'data': [85.5, ...]}
```

### 12.2 Chart.js 데이터 형식

```json
{
  "labels": ["컴퓨터공학과", "전자공학과", "기계공학과"],
  "data": [85.5, 88.2, 82.7]
}
```

### 12.3 예상 화면 레이아웃

```
+----------------------------------------------------------+
|  대학교 핵심 성과 지표 대시보드                               |
+----------------------------------------------------------+
|                                                          |
|  +---------------------+  +---------------------+        |
|  | 학과별 취업률 (%)    |  | 연도별 논문 수       |        |
|  |                     |  |                     |        |
|  | [막대 차트]          |  | [라인 차트]          |        |
|  +---------------------+  +---------------------+        |
|                                                          |
|  +---------------------+  +---------------------+        |
|  | 학과별 재학생 비율   |  | 학과별 연구비 집행액  |        |
|  |                     |  |                     |        |
|  | [파이 차트]          |  | [막대 차트]          |        |
|  +---------------------+  +---------------------+        |
|                                                          |
+----------------------------------------------------------+
```

---

## 종합 요약

본 구현 계획은 다음을 보장합니다:

1. **TDD 프로세스 준수**: Red → Green → Refactor 순서로 개발
2. **공통 모듈 활용**: `DashboardDataAggregator` 최대 활용
3. **완전한 테스트 커버리지**: 단위 테스트 6개 + 통합 테스트 3개
4. **명확한 구현 순서**: 24단계의 상세한 Step-by-Step 가이드
5. **예외 처리 완비**: 모든 에러 시나리오에 대한 처리 방안
6. **빠른 개발**: 예상 소요 시간 5-6시간 (1일 내 완료)

이 계획을 따라 구현하면, 유스케이스 UC-003의 모든 요구사항을 충족하는 고품질의 메인 대시보드 페이지를 TDD 방식으로 완성할 수 있습니다.
