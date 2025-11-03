# 데이터 업로드 페이지 구현 계획서

> **버전**: 1.0
> **작성일**: 2025-11-04
> **작성자**: CTO
> **유스케이스**: UC-002 (데이터 업로드)

---

## 문서 개요

이 문서는 데이터 관리자가 Ecount 시스템에서 추출한 엑셀 파일을 웹 인터페이스를 통해 시스템에 업로드하는 페이지의 상세 구현 계획을 정의합니다. TDD(Test-Driven Development) 원칙에 따라 테스트 우선 개발 프로세스를 명확히 정의하고, 공통 모듈을 최대한 활용하여 DRY 원칙을 준수합니다.

**핵심 원칙**:
- TDD: 테스트 작성 → 실패 확인 → 구현 → 성공 확인 → 리팩토링
- DRY: 공통 모듈(ExcelParser, DataConverter 등) 적극 활용
- 간결함: MVP 단계에 필요한 최소 기능만 구현

---

## 1. 구현 개요

### 1.1 페이지 정보
- **URL**: `/datasets/upload`
- **권한**: admin 권한 사용자만 접근 가능
- **HTTP 메서드**: GET (페이지 표시), POST (파일 업로드 처리)

### 1.2 핵심 기능
1. 4가지 데이터 유형 선택 (학과 KPI, 논문 목록, 연구과제 데이터, 학생 명부)
2. 엑셀 파일(.xlsx, .xls) 업로드
3. 파일 형식 및 스키마 검증
4. 데이터베이스 트랜잭션 기반 덮어쓰기 (TRUNCATE 후 INSERT)
5. 성공/실패 피드백 메시지 표시

### 1.3 사용할 공통 모듈
- `datasets/utils/file_parser.py` - ExcelParser 클래스
- `datasets/utils/data_converter.py` - DataConverter 클래스
- `core/exceptions.py` - 커스텀 예외 클래스
- `accounts/decorators.py` - admin_required 데코레이터

---

## 2. 데이터베이스 모델 (이미 구현 완료)

### 2.1 관련 모델
- `datasets.models.DepartmentKPI` - 학과 KPI 데이터
- `datasets.models.Publication` - 논문 목록
- `datasets.models.ResearchProjectExpense` - 연구과제 집행 데이터
- `datasets.models.Student` - 학생 명부

### 2.2 데이터 유형별 모델 매핑
```python
DATA_TYPE_MODEL_MAP = {
    'department_kpi': DepartmentKPI,
    'publication': Publication,
    'research_project': ResearchProjectExpense,
    'student': Student,
}
```

---

## 3. TDD 구현 프로세스

### 3.1 전체 개발 순서 (Red-Green-Refactor)

이 페이지는 다음 순서로 TDD 사이클을 따라 개발합니다:

1. **테스트 환경 설정 및 Fixture 준비**
2. **Phase 1: 페이지 접근 권한 테스트 및 구현**
3. **Phase 2: 파일 업로드 처리 로직 테스트 및 구현**
4. **Phase 3: 에러 처리 테스트 및 구현**
5. **Phase 4: UI 템플릿 구현 및 통합 테스트**
6. **Phase 5: E2E 테스트**
7. **Phase 6: 리팩토링 및 최적화**

---

## 4. Phase 1: 테스트 환경 설정 및 Fixture 준비

### 4.1 테스트 파일 생성
**파일 경로**: `datasets/tests/test_upload_view.py`

### 4.2 테스트 Fixture 준비
**디렉토리**: `datasets/tests/fixtures/`

필요한 샘플 파일:
- `valid_department_kpi.xlsx` - 정상적인 학과 KPI 데이터
- `valid_publication.xlsx` - 정상적인 논문 데이터
- `valid_research_project.xlsx` - 정상적인 연구과제 데이터
- `valid_student.xlsx` - 정상적인 학생 명부
- `invalid_schema_kpi.xlsx` - 필수 컬럼이 누락된 파일
- `invalid_extension.pdf` - 잘못된 확장자 파일
- `corrupted_file.xlsx` - 손상된 엑셀 파일

### 4.3 Fixture 생성 스크립트
**파일 경로**: `datasets/tests/create_fixtures.py`

```python
import pandas as pd
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / 'fixtures'
FIXTURES_DIR.mkdir(exist_ok=True)

# 정상적인 학과 KPI 파일 생성
def create_valid_department_kpi():
    data = {
        '평가년도': [2023, 2024],
        '단과대학': ['공과대학', '공과대학'],
        '학과': ['컴퓨터공학과', '전자공학과'],
        '졸업생 취업률 (%)': [85.5, 88.2],
        '전임교원 수 (명)': [15, 18],
        '초빙교원 수 (명)': [4, 3],
        '연간 기술이전 수입액 (억원)': [8.5, 12.1],
        '국제학술대회 개최 횟수': [2, 3],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'valid_department_kpi.xlsx', index=False)

# ... 나머지 fixture 생성 함수들
```

**실행**:
```bash
pytest datasets/tests/create_fixtures.py::test_create_all_fixtures
```

---

## 5. Phase 2: 페이지 접근 권한 테스트 및 구현

### 5.1 RED: 테스트 작성

**파일**: `datasets/tests/test_upload_view.py`

```python
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
class TestUploadViewAccess:
    """데이터 업로드 페이지 접근 권한 테스트"""

    def test_upload_page_requires_authentication(self, client):
        """RED: 비인증 사용자는 로그인 페이지로 리디렉션되어야 함"""
        url = reverse('datasets:upload')
        response = client.get(url)

        assert response.status_code == 302
        assert '/accounts/login' in response.url

    def test_upload_page_requires_admin_permission(self, client, viewer_user):
        """RED: viewer 권한 사용자는 접근 불가"""
        client.force_login(viewer_user)
        url = reverse('datasets:upload')
        response = client.get(url)

        assert response.status_code == 403 or response.status_code == 302

    def test_upload_page_allows_admin_access(self, client, admin_user):
        """RED: admin 권한 사용자는 접근 가능"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')
        response = client.get(url)

        assert response.status_code == 200
        assert 'datasets/upload.html' in [t.name for t in response.templates]
```

### 5.2 GREEN: 최소 구현

**파일**: `datasets/urls.py`

```python
from django.urls import path
from . import views

app_name = 'datasets'

urlpatterns = [
    path('upload/', views.upload_view, name='upload'),
]
```

**파일**: `datasets/views.py`

```python
from django.shortcuts import render
from accounts.decorators import admin_required

@admin_required
def upload_view(request):
    """
    데이터 업로드 페이지
    - GET: 업로드 폼 표시
    - POST: 파일 업로드 처리
    """
    if request.method == 'POST':
        # TODO: Phase 3에서 구현
        pass

    return render(request, 'datasets/upload.html')
```

### 5.3 테스트 실행 및 확인
```bash
pytest datasets/tests/test_upload_view.py::TestUploadViewAccess -v
```

---

## 6. Phase 3: 파일 업로드 처리 로직 테스트 및 구현

### 6.1 RED: 성공 케이스 테스트 작성

**파일**: `datasets/tests/test_upload_view.py`

```python
@pytest.mark.django_db
class TestUploadViewSuccess:
    """파일 업로드 성공 케이스 테스트"""

    def test_upload_department_kpi_success(self, client, admin_user):
        """RED: 학과 KPI 파일 업로드 성공"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 200
        assert 'success' in str(response.content, 'utf-8').lower()
        assert DepartmentKPI.objects.count() == 2  # fixture에 2개 데이터 포함

    def test_upload_publication_success(self, client, admin_user):
        """RED: 논문 목록 파일 업로드 성공"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open('datasets/tests/fixtures/valid_publication.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'publication',
                'file': f,
            })

        assert response.status_code == 200
        assert Publication.objects.count() > 0

    def test_upload_overwrites_existing_data(self, client, admin_user):
        """RED: 재업로드 시 기존 데이터를 덮어써야 함"""
        # 1차 업로드
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
            client.post(url, {'data_type': 'department_kpi', 'file': f})

        first_count = DepartmentKPI.objects.count()

        # 2차 업로드 (같은 파일)
        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {'data_type': 'department_kpi', 'file': f})

        assert response.status_code == 200
        assert DepartmentKPI.objects.count() == first_count  # 덮어쓰기 확인
```

### 6.2 GREEN: 업로드 처리 로직 구현

**파일**: `datasets/views.py`

```python
from django.shortcuts import render
from django.contrib import messages
from django.db import transaction
from accounts.decorators import admin_required
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from datasets.utils.file_parser import ExcelParser
from datasets.utils.data_converter import DataConverter
from core.exceptions import FileValidationError, SchemaValidationError, DataConversionError
import logging

logger = logging.getLogger(__name__)

# 데이터 유형별 모델 매핑
DATA_TYPE_MODEL_MAP = {
    'department_kpi': DepartmentKPI,
    'publication': Publication,
    'research_project': ResearchProjectExpense,
    'student': Student,
}

@admin_required
def upload_view(request):
    """
    데이터 업로드 페이지
    - GET: 업로드 폼 표시
    - POST: 파일 업로드 처리
    """
    if request.method == 'POST':
        return handle_file_upload(request)

    return render(request, 'datasets/upload.html')


def handle_file_upload(request):
    """
    파일 업로드 처리 로직
    """
    try:
        # 1. 요청 데이터 검증
        data_type = request.POST.get('data_type')
        uploaded_file = request.FILES.get('file')

        if not uploaded_file:
            raise FileValidationError("업로드할 파일을 선택해주세요.")

        if not data_type or data_type not in DATA_TYPE_MODEL_MAP:
            raise FileValidationError("올바른 데이터 유형을 선택해주세요.")

        # 2. 파일 확장자 검증
        is_valid, error_msg = ExcelParser.validate_file_extension(uploaded_file.name)
        if not is_valid:
            raise FileValidationError(error_msg)

        # 3. 엑셀 파일 읽기
        df, error_msg = ExcelParser.read_excel(uploaded_file, data_type)
        if df is None:
            raise FileValidationError(error_msg)

        # 4. 스키마 검증
        is_valid, error_msg = ExcelParser.validate_schema(df, data_type)
        if not is_valid:
            raise SchemaValidationError(error_msg)

        # 5. 데이터 변환 및 저장
        model_class = DATA_TYPE_MODEL_MAP[data_type]
        column_mapping = DataConverter.get_column_mapping(data_type)

        with transaction.atomic():
            # 기존 데이터 삭제
            model_class.objects.all().delete()
            logger.info(f"Deleted all existing {data_type} data")

            # 새 데이터 변환
            instances = DataConverter.df_to_model_instances(df, model_class, column_mapping)

            # 일괄 삽입
            model_class.objects.bulk_create(instances)
            logger.info(f"Inserted {len(instances)} {data_type} records")

        # 6. 성공 메시지
        messages.success(request, f"{len(instances)}건의 데이터가 성공적으로 업로드되었습니다.")
        return render(request, 'datasets/upload.html')

    except FileValidationError as e:
        messages.error(request, str(e))
        return render(request, 'datasets/upload.html', status=400)

    except SchemaValidationError as e:
        messages.error(request, str(e))
        return render(request, 'datasets/upload.html', status=400)

    except ValueError as e:
        # DataConverter에서 발생하는 ValueError (데이터 변환 오류)
        messages.error(request, str(e))
        return render(request, 'datasets/upload.html', status=400)

    except Exception as e:
        logger.error(f"Unexpected error during file upload: {str(e)}", exc_info=True)
        messages.error(request, "일시적인 서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
        return render(request, 'datasets/upload.html', status=503)
```

### 6.3 테스트 실행 및 확인
```bash
pytest datasets/tests/test_upload_view.py::TestUploadViewSuccess -v
```

### 6.4 REFACTOR: 코드 개선

현재 `handle_file_upload` 함수가 길어질 수 있으므로, 필요시 헬퍼 함수로 분리:

```python
def validate_upload_request(request):
    """업로드 요청 유효성 검증"""
    data_type = request.POST.get('data_type')
    uploaded_file = request.FILES.get('file')

    if not uploaded_file:
        raise FileValidationError("업로드할 파일을 선택해주세요.")

    if not data_type or data_type not in DATA_TYPE_MODEL_MAP:
        raise FileValidationError("올바른 데이터 유형을 선택해주세요.")

    return data_type, uploaded_file
```

---

## 7. Phase 4: 에러 처리 테스트 및 구현

### 7.1 RED: 에러 케이스 테스트 작성

**파일**: `datasets/tests/test_upload_view.py`

```python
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

        with open('datasets/tests/fixtures/invalid_extension.pdf', 'rb') as f:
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

        with open('datasets/tests/fixtures/corrupted_file.xlsx', 'rb') as f:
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

        with open('datasets/tests/fixtures/invalid_schema_kpi.xlsx', 'rb') as f:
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
        with open('datasets/tests/fixtures/invalid_data_type_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })

        assert response.status_code == 400
        assert '데이터 변환 중 오류' in str(response.content, 'utf-8')

        # 트랜잭션 롤백 확인 - 기존 데이터가 유지되어야 함
        assert DepartmentKPI.objects.count() == 0  # 초기 상태 유지

    def test_upload_without_data_type(self, client, admin_user):
        """RED: 데이터 유형 미선택 시 에러"""
        client.force_login(admin_user)
        url = reverse('datasets:upload')

        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {'file': f})

        assert response.status_code == 400
        assert '데이터 유형' in str(response.content, 'utf-8')
```

### 7.2 GREEN: 에러 처리 구현

에러 처리는 Phase 3의 `handle_file_upload` 함수에 이미 구현되어 있습니다.
추가적인 예외 케이스가 필요하면 try-except 블록에 추가합니다.

### 7.3 테스트 실행 및 확인
```bash
pytest datasets/tests/test_upload_view.py::TestUploadViewErrors -v
```

---

## 8. Phase 5: UI 템플릿 구현

### 8.1 템플릿 파일 생성
**파일 경로**: `datasets/templates/datasets/upload.html`

```html
{% extends "base.html" %}

{% block title %}데이터 업로드{% endblock %}

{% block content %}
<div class="upload-container">
    <h1>데이터 업로드</h1>

    <div class="upload-guide">
        <h3>업로드 안내</h3>
        <p>Ecount 시스템에서 추출한 엑셀 파일(.xlsx, .xls)을 업로드하여 대시보드 데이터를 업데이트할 수 있습니다.</p>
        <p><strong>주의:</strong> 업로드 시 기존 데이터가 새로운 데이터로 완전히 교체됩니다.</p>
    </div>

    <form method="post" enctype="multipart/form-data" id="upload-form">
        {% csrf_token %}

        <!-- 데이터 유형 선택 -->
        <div class="form-group">
            <label for="data_type">데이터 유형 선택 *</label>
            <select name="data_type" id="data_type" required>
                <option value="">-- 데이터 유형을 선택하세요 --</option>
                <option value="department_kpi">학과 KPI</option>
                <option value="publication">논문 목록</option>
                <option value="research_project">연구과제 데이터</option>
                <option value="student">학생 명부</option>
            </select>
        </div>

        <!-- 안내 메시지 (동적 표시) -->
        <div class="data-type-info" id="data-type-info" style="display: none;">
            <h4>필수 컬럼 정보</h4>
            <div id="info-department_kpi" class="info-content" style="display: none;">
                <p><strong>학과 KPI 파일에는 다음 컬럼이 필요합니다:</strong></p>
                <ul>
                    <li>평가년도</li>
                    <li>단과대학</li>
                    <li>학과</li>
                    <li>졸업생 취업률 (%)</li>
                    <li>전임교원 수 (명)</li>
                    <li>초빙교원 수 (명)</li>
                    <li>연간 기술이전 수입액 (억원)</li>
                    <li>국제학술대회 개최 횟수</li>
                </ul>
            </div>
            <div id="info-publication" class="info-content" style="display: none;">
                <p><strong>논문 목록 파일에는 다음 컬럼이 필요합니다:</strong></p>
                <ul>
                    <li>논문ID</li>
                    <li>게재일</li>
                    <li>단과대학</li>
                    <li>학과</li>
                    <li>논문제목</li>
                    <li>주저자</li>
                    <li>참여저자</li>
                    <li>학술지명</li>
                    <li>저널등급</li>
                    <li>Impact Factor</li>
                    <li>과제연계여부</li>
                </ul>
            </div>
            <div id="info-research_project" class="info-content" style="display: none;">
                <p><strong>연구과제 데이터 파일에는 다음 컬럼이 필요합니다:</strong></p>
                <ul>
                    <li>집행ID</li>
                    <li>과제번호</li>
                    <li>과제명</li>
                    <li>연구책임자</li>
                    <li>소속학과</li>
                    <li>지원기관</li>
                    <li>총연구비</li>
                    <li>집행일자</li>
                    <li>집행항목</li>
                    <li>집행금액</li>
                    <li>상태</li>
                </ul>
            </div>
            <div id="info-student" class="info-content" style="display: none;">
                <p><strong>학생 명부 파일에는 다음 컬럼이 필요합니다:</strong></p>
                <ul>
                    <li>학번</li>
                    <li>이름</li>
                    <li>단과대학</li>
                    <li>학과</li>
                    <li>학년</li>
                    <li>과정구분</li>
                    <li>학적상태</li>
                    <li>성별</li>
                    <li>입학년도</li>
                </ul>
            </div>
        </div>

        <!-- 파일 선택 -->
        <div class="form-group">
            <label for="file">파일 선택 *</label>
            <input type="file" name="file" id="file" accept=".xlsx,.xls" required>
            <small>허용 형식: .xlsx, .xls (최대 10MB)</small>
        </div>

        <!-- 업로드 버튼 -->
        <div class="form-actions">
            <button type="submit" id="upload-btn">업로드</button>
            <span id="loading-indicator" style="display: none;">업로드 중...</span>
        </div>
    </form>
</div>

<style>
.upload-container {
    max-width: 700px;
    margin: 40px auto;
    padding: 30px;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.upload-guide {
    padding: 15px;
    background-color: #f0f8ff;
    border-left: 4px solid #0066cc;
    margin-bottom: 30px;
}

.form-group {
    margin-bottom: 20px;
}

.form-group label {
    display: block;
    font-weight: bold;
    margin-bottom: 8px;
}

.form-group select,
.form-group input[type="file"] {
    width: 100%;
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
}

.form-group small {
    display: block;
    color: #666;
    margin-top: 5px;
}

.data-type-info {
    padding: 15px;
    background-color: #fff8dc;
    border: 1px solid #f0e68c;
    border-radius: 4px;
    margin-bottom: 20px;
}

.data-type-info h4 {
    margin-top: 0;
}

.data-type-info ul {
    margin: 10px 0;
    padding-left: 20px;
}

.form-actions {
    display: flex;
    align-items: center;
    gap: 15px;
}

.form-actions button {
    padding: 12px 30px;
    background-color: #0066cc;
    color: white;
    border: none;
    border-radius: 4px;
    font-size: 16px;
    cursor: pointer;
}

.form-actions button:hover {
    background-color: #0052a3;
}

.form-actions button:disabled {
    background-color: #cccccc;
    cursor: not-allowed;
}

#loading-indicator {
    color: #0066cc;
    font-weight: bold;
}
</style>

<script>
// 데이터 유형 선택 시 안내 메시지 표시
document.getElementById('data_type').addEventListener('change', function() {
    const selectedType = this.value;
    const infoContainer = document.getElementById('data-type-info');
    const allInfoContents = document.querySelectorAll('.info-content');

    // 모든 안내 메시지 숨기기
    allInfoContents.forEach(content => content.style.display = 'none');

    if (selectedType) {
        infoContainer.style.display = 'block';
        const targetInfo = document.getElementById('info-' + selectedType);
        if (targetInfo) {
            targetInfo.style.display = 'block';
        }
    } else {
        infoContainer.style.display = 'none';
    }
});

// 폼 제출 시 로딩 표시
document.getElementById('upload-form').addEventListener('submit', function() {
    const uploadBtn = document.getElementById('upload-btn');
    const loadingIndicator = document.getElementById('loading-indicator');

    uploadBtn.disabled = true;
    uploadBtn.textContent = '업로드 중...';
    loadingIndicator.style.display = 'inline';
});
</script>
{% endblock %}
```

### 8.2 URL 등록 확인
**파일**: `datasets/urls.py` (이미 Phase 2에서 생성)

### 8.3 네비게이션 메뉴 추가
**파일**: `templates/base.html`

```html
{% if user.is_authenticated %}
<nav>
    <div class="container">
        <a href="{% url 'dashboards:main' %}">메인 대시보드</a>
        {% if user.is_admin %}
        <a href="{% url 'datasets:upload' %}">데이터 업로드</a>
        {% endif %}
        <a href="{% url 'accounts:logout' %}">로그아웃 ({{ user.username }})</a>
    </div>
</nav>
{% endif %}
```

---

## 9. Phase 6: E2E 테스트

### 9.1 통합 테스트 작성

**파일**: `datasets/tests/test_upload_e2e.py`

```python
import pytest
from django.urls import reverse
from datasets.models import DepartmentKPI, Publication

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
        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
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
        with open('datasets/tests/fixtures/valid_department_kpi.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'department_kpi',
                'file': f,
            })
        assert response.status_code == 200
        kpi_count = DepartmentKPI.objects.count()
        assert kpi_count > 0

        # 2. 논문 목록 업로드
        with open('datasets/tests/fixtures/valid_publication.xlsx', 'rb') as f:
            response = client.post(url, {
                'data_type': 'publication',
                'file': f,
            })
        assert response.status_code == 200
        pub_count = Publication.objects.count()
        assert pub_count > 0

        # 3. 학과 KPI가 여전히 유지되는지 확인 (다른 테이블이므로)
        assert DepartmentKPI.objects.count() == kpi_count
```

### 9.2 테스트 실행
```bash
pytest datasets/tests/test_upload_e2e.py -v
```

---

## 10. Phase 7: 리팩토링 및 최적화

### 10.1 코드 구조 개선 (필요시)

현재 구현이 충분히 간결하지만, 향후 확장을 위해 다음과 같은 리팩토링을 고려할 수 있습니다:

**옵션 1**: 업로드 서비스 클래스 분리 (현재는 불필요)

```python
# datasets/services.py (향후 필요시 생성)
class DataUploadService:
    """데이터 업로드 비즈니스 로직"""

    @staticmethod
    def process_upload(data_type, uploaded_file):
        """업로드 처리 로직을 뷰에서 분리"""
        # ... 구현
        pass
```

**현재 판단**: MVP 단계에서는 `views.py`에 통합된 형태가 더 직관적이므로 리팩토링 보류

### 10.2 성능 최적화

**대용량 파일 처리 (향후 고려사항)**:
- bulk_create 배치 크기 조정
- 청크 단위 처리
- 비동기 업로드 (Celery)

**현재 판단**: MVP에서는 1,000건 이하 데이터만 처리하므로 현재 구현으로 충분

---

## 11. 테스트 커버리지 확인

### 11.1 전체 테스트 실행
```bash
pytest datasets/tests/ -v --cov=datasets --cov-report=html
```

### 11.2 커버리지 목표
- **최소 목표**: 80% 이상
- **이상적**: 90% 이상

### 11.3 커버리지 리포트 확인
```bash
open htmlcov/index.html
```

---

## 12. 구현 체크리스트

### 12.1 백엔드
- [ ] URL 라우팅 설정 완료 (`datasets/urls.py`)
- [ ] View 함수 구현 완료 (`datasets/views.py`)
- [ ] admin_required 데코레이터 적용
- [ ] ExcelParser 유틸리티 활용
- [ ] DataConverter 유틸리티 활용
- [ ] 커스텀 예외 처리 구현
- [ ] 트랜잭션 기반 덮어쓰기 로직 구현
- [ ] 로깅 구현

### 12.2 프론트엔드
- [ ] upload.html 템플릿 생성
- [ ] 데이터 유형 선택 드롭다운 구현
- [ ] 동적 안내 메시지 표시 (JavaScript)
- [ ] 파일 선택 UI 구현
- [ ] 업로드 버튼 및 로딩 인디케이터 구현
- [ ] 반응형 디자인 (모바일 호환)

### 12.3 테스트
- [ ] 테스트 Fixture 생성
- [ ] 접근 권한 테스트 (3개)
- [ ] 성공 케이스 테스트 (3개)
- [ ] 에러 케이스 테스트 (6개)
- [ ] E2E 테스트 (2개)
- [ ] 테스트 커버리지 80% 이상 달성

### 12.4 문서화
- [ ] 코드 주석 작성
- [ ] Docstring 작성
- [ ] 구현 계획서 작성 (이 문서)

---

## 13. 개발 소요 시간 추정

| Phase | 작업 내용 | 예상 시간 |
|-------|----------|-----------|
| Phase 1 | 테스트 환경 설정 및 Fixture 준비 | 1시간 |
| Phase 2 | 페이지 접근 권한 테스트 및 구현 | 30분 |
| Phase 3 | 파일 업로드 처리 로직 테스트 및 구현 | 2시간 |
| Phase 4 | 에러 처리 테스트 및 구현 | 1시간 |
| Phase 5 | UI 템플릿 구현 | 1.5시간 |
| Phase 6 | E2E 테스트 | 30분 |
| Phase 7 | 리팩토링 및 최적화 | 30분 |
| **합계** | | **7시간** |

---

## 14. 위험 요소 및 대응 방안

### 14.1 위험 요소
1. **대용량 파일 업로드 시 타임아웃**
   - 현재 구현: 동기 처리
   - 위험도: 중간
   - 대응: MVP에서는 10MB, 1,000건 이하로 제한, 향후 비동기 처리 도입

2. **잘못된 데이터 타입으로 인한 변환 오류**
   - 현재 구현: try-except로 처리
   - 위험도: 낮음
   - 대응: 명확한 에러 메시지 제공, 샘플 파일 제공

3. **트랜잭션 롤백 실패**
   - 현재 구현: Django의 transaction.atomic() 사용
   - 위험도: 매우 낮음
   - 대응: 데이터베이스 레벨에서 보장됨

### 14.2 추가 고려 사항
- **보안**: 파일 크기 제한, MIME 타입 검증 (향후 추가)
- **사용성**: 업로드 진행 상태 표시 (향후 추가)
- **모니터링**: 업로드 실패 로그 집계 (향후 추가)

---

## 15. 관련 문서

- `/docs/usecases/2-data-upload/spec.md` - 데이터 업로드 유스케이스
- `/docs/common-modules.md` - 공통 모듈 설명
- `/docs/database.md` - 데이터베이스 스키마
- `/docs/rules/tdd.md` - TDD 프로세스 가이드라인
- `/docs/prd.md` - 제품 요구사항 명세

---

## 16. 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0  | 2025-11-04 | CTO | 초기 작성 - 데이터 업로드 페이지 구현 계획 정의 |

---

## 부록 A: 입력 데이터 샘플 경로

- `/docs/input-data/department_kpi.csv` - 학과 KPI 샘플
- `/docs/input-data/publication_list.csv` - 논문 목록 샘플
- `/docs/input-data/research_project_data.csv` - 연구과제 샘플
- `/docs/input-data/student_roster.csv` - 학생 명부 샘플

---

## 부록 B: 핵심 테스트 시나리오 요약

| ID | 시나리오 | 기대 결과 |
|----|---------|----------|
| TC-001 | 비인증 사용자 접근 | 로그인 페이지로 리디렉션 |
| TC-002 | viewer 권한 사용자 접근 | 403 또는 리디렉션 |
| TC-003 | admin 권한 사용자 접근 | 페이지 정상 표시 (200) |
| TC-004 | 정상 파일 업로드 | 성공 메시지, 데이터 저장 |
| TC-005 | 파일 미선택 업로드 | 400 에러, 명확한 메시지 |
| TC-006 | 잘못된 확장자 업로드 | 400 에러, 형식 안내 |
| TC-007 | 손상된 파일 업로드 | 400 에러, 읽기 실패 메시지 |
| TC-008 | 스키마 불일치 파일 업로드 | 400 에러, 누락 컬럼 표시 |
| TC-009 | 데이터 타입 오류 파일 업로드 | 400 에러, 행 번호 표시, 롤백 |
| TC-010 | 재업로드 | 기존 데이터 덮어쓰기 |
| TC-011 | 여러 데이터 유형 연속 업로드 | 각 테이블에 독립적으로 저장 |

---

## 부록 C: 공통 모듈 활용 예시

### ExcelParser 사용 예시
```python
from datasets.utils.file_parser import ExcelParser

# 파일 확장자 검증
is_valid, error = ExcelParser.validate_file_extension('data.xlsx')

# 파일 읽기
df, error = ExcelParser.read_excel(uploaded_file, 'department_kpi')

# 스키마 검증
is_valid, error = ExcelParser.validate_schema(df, 'department_kpi')
```

### DataConverter 사용 예시
```python
from datasets.utils.data_converter import DataConverter
from datasets.models import DepartmentKPI

# 컬럼 매핑 가져오기
column_mapping = DataConverter.get_column_mapping('department_kpi')

# DataFrame을 모델 인스턴스로 변환
instances = DataConverter.df_to_model_instances(df, DepartmentKPI, column_mapping)

# 일괄 삽입
DepartmentKPI.objects.bulk_create(instances)
```

---

**이 계획서에 따라 TDD 프로세스를 엄격히 준수하여 데이터 업로드 페이지를 구현합니다.**
