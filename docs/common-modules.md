# 공통 모듈 작업 계획서 (Common Modules Implementation Plan)

> **버전**: 1.0
> **작성일**: 2025-11-04
> **작성자**: CTO
> **목적**: 페이지 단위 개발 이전에 완료해야 할 공통 모듈 및 기반 설정을 정의하여, 이후 모든 페이지 개발을 병렬로 진행할 수 있도록 함

---

## 문서 개요

이 문서는 대학교 데이터 시각화 대시보드 MVP 개발에 앞서 구축해야 할 공통 모듈, 인프라 설정, 테스트 환경을 정의합니다. 이 계획에 따라 공통 모듈을 먼저 완성하면, 이후 3개 페이지(로그인, 데이터 업로드, 메인 대시보드)를 병렬로 개발할 수 있습니다.

**핵심 원칙**:
- 오버엔지니어링 금지: PRD와 유스케이스 문서에 명시된 요구사항만 구현
- TDD 원칙 준수: 모든 모듈은 테스트와 함께 개발
- 간결함 우선: 가장 빠른 MVP 완성을 위해 최소한의 기능만 구현

---

## 1. 프로젝트 초기 설정

### 1.1 Django 프로젝트 구조 생성

#### 목적
- Django 프로젝트 뼈대 구성
- 3개 앱(accounts, datasets, dashboards) 생성 및 등록

#### 작업 상세
1. **Django 프로젝트 생성**
   - 프로젝트명: `data_dashboard`
   - `django-admin startproject data_dashboard .` 명령 실행

2. **앱 생성**
   ```
   accounts/      # 사용자 인증 담당
   datasets/      # 데이터 업로드 및 관리 담당
   dashboards/    # 데이터 시각화 담당
   ```
   - 각 앱별로 `python manage.py startapp <앱명>` 실행

3. **settings.py에 앱 등록**
   ```python
   INSTALLED_APPS = [
       # Django 기본 앱들
       'django.contrib.admin',
       'django.contrib.auth',
       'django.contrib.contenttypes',
       'django.contrib.sessions',
       'django.contrib.messages',
       'django.contrib.staticfiles',

       # 프로젝트 앱들
       'accounts',
       'datasets',
       'dashboards',
   ]
   ```

#### 테스트 기준
- `python manage.py check` 명령이 에러 없이 통과
- 각 앱의 기본 구조(models.py, views.py, urls.py 등)가 정상 생성됨

---

### 1.2 의존성 패키지 설치

#### 목적
- 프로젝트에 필요한 모든 Python 패키지를 사전 정의하고 설치

#### 필수 패키지 목록

**requirements.txt 파일 내용**:
```
# Core Framework
Django==5.0.1

# Database
psycopg2-binary==2.9.9    # PostgreSQL 어댑터

# Data Processing
pandas==2.1.4             # 엑셀 파싱 및 데이터 처리
openpyxl==3.1.2          # .xlsx 파일 읽기
xlrd==2.0.1              # .xls 파일 읽기

# Testing
pytest==7.4.3            # 테스트 프레임워크
pytest-django==4.7.0     # Django 통합 테스트
pytest-cov==4.1.0        # 코드 커버리지 측정

# Development
python-dotenv==1.0.0     # 환경 변수 관리
```

#### 작업 상세
1. 프로젝트 루트에 `requirements.txt` 파일 생성
2. 가상환경 생성 및 활성화
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # 또는 venv\Scripts\activate  # Windows
   ```
3. 패키지 설치
   ```bash
   pip install -r requirements.txt
   ```

#### 테스트 기준
- `pip list` 명령으로 모든 패키지가 정상 설치되었는지 확인
- `python -c "import django, pandas, psycopg2"` 명령이 에러 없이 실행됨

---

### 1.3 환경 변수 설정

#### 목적
- 민감한 정보(DB 연결 정보, SECRET_KEY 등)를 코드에서 분리
- 개발/운영 환경 분리

#### 작업 상세

1. **프로젝트 루트에 `.env.example` 파일 생성**
   ```
   # Django Settings
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1

   # Database (Supabase PostgreSQL)
   DB_NAME=postgres
   DB_USER=your-db-user
   DB_PASSWORD=your-db-password
   DB_HOST=your-supabase-host.supabase.co
   DB_PORT=5432
   ```

2. **실제 사용할 `.env` 파일 생성**
   - `.env.example`을 복사하여 실제 값으로 채움
   - `.gitignore`에 `.env` 추가 (이미 추가되어 있음)

3. **settings.py에서 환경 변수 로드**
   ```python
   from pathlib import Path
   import os
   from dotenv import load_dotenv

   # 환경 변수 로드
   load_dotenv()

   # 환경 변수 사용
   SECRET_KEY = os.getenv('SECRET_KEY')
   DEBUG = os.getenv('DEBUG', 'False') == 'True'
   ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '').split(',')
   ```

#### 테스트 기준
- `.env` 파일이 `.gitignore`에 포함되어 있는지 확인
- `python manage.py check` 실행 시 환경 변수가 정상 로드되는지 확인

---

## 2. 데이터베이스 연동 및 모델 정의

### 2.1 Supabase PostgreSQL 연결 설정

#### 목적
- Django와 Supabase PostgreSQL 데이터베이스를 연결

#### 작업 상세

**settings.py의 DATABASES 설정**:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'OPTIONS': {
            'sslmode': 'require',  # Supabase는 SSL 필수
        },
    }
}
```

#### 테스트 기준
- `python manage.py check --database default` 명령 성공
- `python manage.py dbshell` 명령으로 DB 접속 가능

---

### 2.2 데이터 모델 정의 (공통)

#### 목적
- 4개 데이터 테이블과 사용자 테이블의 Django 모델 정의
- 데이터베이스 스키마를 코드로 표현

#### 작업 상세

#### 2.2.1 사용자 모델 (accounts/models.py)

Django의 기본 User 모델을 활용하되, 역할(role) 필드를 추가하기 위해 커스텀 User 모델 정의:

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    사용자 모델
    - Django 기본 User를 확장하여 역할(role) 필드 추가
    """
    ROLE_CHOICES = [
        ('admin', '데이터 관리자'),
        ('viewer', '데이터 조회자'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='viewer',
        verbose_name='사용자 역할'
    )

    class Meta:
        db_table = 'users'
        verbose_name = '사용자'
        verbose_name_plural = '사용자 목록'

    def is_admin(self):
        """관리자 권한 확인"""
        return self.role == 'admin'
```

**settings.py에 커스텀 User 모델 등록**:
```python
AUTH_USER_MODEL = 'accounts.User'
```

#### 2.2.2 데이터 모델 (datasets/models.py)

4개의 데이터 테이블을 Django 모델로 정의:

```python
from django.db import models

class DepartmentKPI(models.Model):
    """학과별 KPI 데이터"""
    evaluation_year = models.IntegerField(verbose_name='평가년도')
    college = models.CharField(max_length=255, verbose_name='단과대학')
    department = models.CharField(max_length=255, verbose_name='학과')
    employment_rate = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name='졸업생 취업률 (%)'
    )
    full_time_faculty = models.IntegerField(
        null=True, blank=True,
        verbose_name='전임교원 수 (명)'
    )
    visiting_faculty = models.IntegerField(
        null=True, blank=True,
        verbose_name='초빙교원 수 (명)'
    )
    tech_transfer_income = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        verbose_name='연간 기술이전 수입액 (억원)'
    )
    conference_count = models.IntegerField(
        null=True, blank=True,
        verbose_name='국제학술대회 개최 횟수'
    )

    class Meta:
        db_table = 'department_kpis'
        unique_together = [['evaluation_year', 'department']]
        verbose_name = '학과 KPI'
        verbose_name_plural = '학과 KPI 목록'
        indexes = [
            models.Index(fields=['evaluation_year', 'department']),
        ]

class Publication(models.Model):
    """논문 게재 실적"""
    publication_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='논문ID'
    )
    published_date = models.DateField(
        null=True, blank=True,
        verbose_name='게재일'
    )
    college = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='단과대학'
    )
    department = models.CharField(
        max_length=255, verbose_name='학과'
    )
    title = models.TextField(
        null=True, blank=True,
        verbose_name='논문제목'
    )
    primary_author = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='주저자'
    )
    co_authors = models.TextField(
        null=True, blank=True,
        verbose_name='참여저자'
    )
    journal_name = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='학술지명'
    )
    journal_rank = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='저널등급'
    )
    impact_factor = models.DecimalField(
        max_digits=5, decimal_places=3,
        null=True, blank=True,
        verbose_name='Impact Factor'
    )
    is_project_linked = models.BooleanField(
        null=True, blank=True,
        verbose_name='과제연계여부'
    )

    class Meta:
        db_table = 'publications'
        verbose_name = '논문'
        verbose_name_plural = '논문 목록'
        indexes = [
            models.Index(fields=['department']),
        ]

class ResearchProjectExpense(models.Model):
    """연구 과제비 집행 내역"""
    STATUS_CHOICES = [
        ('집행완료', '집행완료'),
        ('처리중', '처리중'),
    ]

    execution_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='집행ID'
    )
    project_number = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='과제번호'
    )
    project_name = models.TextField(
        null=True, blank=True,
        verbose_name='과제명'
    )
    research_director = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='연구책임자'
    )
    department = models.CharField(
        max_length=255, verbose_name='소속학과'
    )
    funding_agency = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='지원기관'
    )
    total_research_fund = models.BigIntegerField(
        null=True, blank=True,
        verbose_name='총연구비'
    )
    execution_date = models.DateField(
        null=True, blank=True,
        verbose_name='집행일자'
    )
    expense_item = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='집행항목'
    )
    expense_amount = models.BigIntegerField(
        null=True, blank=True,
        verbose_name='집행금액'
    )
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES,
        null=True, blank=True,
        verbose_name='상태'
    )

    class Meta:
        db_table = 'research_project_expenses'
        verbose_name = '연구과제 집행'
        verbose_name_plural = '연구과제 집행 목록'
        indexes = [
            models.Index(fields=['department']),
        ]

class Student(models.Model):
    """학생 명부"""
    student_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='학번'
    )
    name = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='이름'
    )
    college = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='단과대학'
    )
    department = models.CharField(
        max_length=255, verbose_name='학과'
    )
    grade = models.IntegerField(
        null=True, blank=True,
        verbose_name='학년'
    )
    course = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='과정구분'
    )
    academic_status = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='학적상태'
    )
    gender = models.CharField(
        max_length=10, null=True, blank=True,
        verbose_name='성별'
    )
    admission_year = models.IntegerField(
        null=True, blank=True,
        verbose_name='입학년도'
    )

    class Meta:
        db_table = 'students'
        verbose_name = '학생'
        verbose_name_plural = '학생 목록'
        indexes = [
            models.Index(fields=['department']),
            models.Index(fields=['academic_status']),
        ]
```

#### 마이그레이션 파일 생성 및 실행

```bash
# 마이그레이션 파일 생성
python manage.py makemigrations

# 마이그레이션 실행 (데이터베이스에 테이블 생성)
python manage.py migrate
```

#### 테스트 기준
- `python manage.py makemigrations` 명령 성공
- `python manage.py migrate` 명령 성공
- `python manage.py dbshell`로 DB 접속 후 `\dt` 명령으로 테이블 생성 확인
- 단위 테스트: 각 모델 인스턴스 생성 및 저장 테스트

---

## 3. 인증 및 권한 공통 모듈

### 3.1 인증 데코레이터 및 헬퍼 함수

#### 목적
- 로그인 필수 페이지에 대한 접근 제어
- 관리자 권한 확인 기능 제공

#### 작업 상세

**accounts/decorators.py 파일 생성**:

```python
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def admin_required(view_func):
    """
    관리자 권한이 필요한 뷰에 적용하는 데코레이터
    - 로그인하지 않은 경우: 로그인 페이지로 리디렉션
    - 로그인했으나 viewer 권한인 경우: 403 에러 또는 메인 대시보드로 리디렉션
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, '로그인이 필요합니다.')
            return redirect('accounts:login')

        if not request.user.is_admin():
            messages.error(request, '이 페이지에 접근할 권한이 없습니다. 데이터 관리자 권한이 필요합니다.')
            return redirect('dashboards:main')

        return view_func(request, *args, **kwargs)
    return wrapper
```

**accounts/utils.py 파일 생성**:

```python
def get_user_display_name(user):
    """
    사용자의 표시 이름을 반환
    - 이름이 있으면 이름, 없으면 username 반환
    """
    return user.get_full_name() or user.username

def get_user_role_display(user):
    """
    사용자의 역할을 한글로 반환
    """
    return user.get_role_display()
```

#### 테스트 기준
- 단위 테스트: `admin_required` 데코레이터가 비인증 사용자를 차단하는지 확인
- 단위 테스트: viewer 권한 사용자가 admin 전용 페이지 접근 시 리디렉션되는지 확인
- 단위 테스트: admin 권한 사용자는 정상 접근 가능한지 확인

---

### 3.2 세션 설정

#### 목적
- 보안성 높은 세션 관리 설정

#### 작업 상세

**settings.py 세션 관련 설정**:

```python
# 세션 설정
SESSION_COOKIE_HTTPONLY = True  # JavaScript에서 세션 쿠키 접근 차단 (XSS 방지)
SESSION_COOKIE_SECURE = True    # HTTPS에서만 세션 쿠키 전송 (운영 환경)
SESSION_COOKIE_SAMESITE = 'Lax' # CSRF 공격 방지
SESSION_COOKIE_AGE = 3600 * 24  # 세션 유효 시간: 24시간

# HTTPS 설정 (운영 환경에서만 True로 변경)
SECURE_SSL_REDIRECT = False  # 개발 단계에서는 False
```

#### 테스트 기준
- 로그인 후 세션 쿠키가 정상 생성되는지 확인
- 브라우저 개발자 도구에서 쿠키 속성(HttpOnly, Secure 등) 확인

---

## 4. 데이터 처리 공통 모듈

### 4.1 엑셀 파일 파싱 유틸리티

#### 목적
- 엑셀 파일 읽기 및 검증 로직을 재사용 가능한 유틸리티로 분리
- 데이터 업로드 기능에서 사용

#### 작업 상세

**datasets/utils/file_parser.py 파일 생성**:

```python
import pandas as pd
from typing import Dict, List, Tuple

class ExcelParser:
    """
    엑셀 파일 파싱 및 검증 유틸리티
    """

    # 각 데이터 유형별 필수 컬럼 정의
    REQUIRED_COLUMNS = {
        'department_kpi': [
            '평가년도', '단과대학', '학과', '졸업생 취업률 (%)',
            '전임교원 수 (명)', '초빙교원 수 (명)',
            '연간 기술이전 수입액 (억원)', '국제학술대회 개최 횟수'
        ],
        'publication': [
            '논문ID', '게재일', '단과대학', '학과', '논문제목',
            '주저자', '참여저자', '학술지명', '저널등급',
            'Impact Factor', '과제연계여부'
        ],
        'research_project': [
            '집행ID', '과제번호', '과제명', '연구책임자', '소속학과',
            '지원기관', '총연구비', '집행일자', '집행항목',
            '집행금액', '상태'
        ],
        'student': [
            '학번', '이름', '단과대학', '학과', '학년',
            '과정구분', '학적상태', '성별', '입학년도'
        ]
    }

    @staticmethod
    def read_excel(file, data_type: str) -> Tuple[pd.DataFrame, str]:
        """
        엑셀 파일을 읽어 DataFrame으로 변환

        Args:
            file: 업로드된 파일 객체
            data_type: 데이터 유형 ('department_kpi', 'publication' 등)

        Returns:
            (DataFrame, error_message)
            - 성공 시: (DataFrame, None)
            - 실패 시: (None, 에러 메시지)
        """
        try:
            df = pd.read_excel(file)
            return df, None
        except Exception as e:
            return None, f"파일을 읽을 수 없습니다. 파일이 손상되었거나 올바른 엑셀 형식이 아닙니다. (상세: {str(e)})"

    @staticmethod
    def validate_schema(df: pd.DataFrame, data_type: str) -> Tuple[bool, str]:
        """
        DataFrame의 스키마(컬럼)가 요구사항과 일치하는지 검증

        Args:
            df: 검증할 DataFrame
            data_type: 데이터 유형

        Returns:
            (is_valid, error_message)
            - 성공 시: (True, None)
            - 실패 시: (False, 에러 메시지)
        """
        required_cols = ExcelParser.REQUIRED_COLUMNS.get(data_type)
        if not required_cols:
            return False, f"알 수 없는 데이터 유형입니다: {data_type}"

        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            return False, f"파일 형식이 올바르지 않습니다. 다음 컬럼이 필요합니다: {', '.join(missing_cols)}"

        return True, None

    @staticmethod
    def validate_file_extension(filename: str) -> Tuple[bool, str]:
        """
        파일 확장자 검증

        Returns:
            (is_valid, error_message)
        """
        allowed_extensions = ['.xlsx', '.xls']
        if not any(filename.lower().endswith(ext) for ext in allowed_extensions):
            return False, "지원하지 않는 파일 형식입니다. .xlsx 또는 .xls 파일만 업로드 가능합니다."
        return True, None
```

#### 테스트 기준
- 단위 테스트: 정상 엑셀 파일 읽기 성공
- 단위 테스트: 손상된 파일 읽기 실패 및 에러 메시지 확인
- 단위 테스트: 스키마 검증 성공 케이스
- 단위 테스트: 필수 컬럼 누락 시 검증 실패 및 구체적인 에러 메시지 확인
- 단위 테스트: 파일 확장자 검증 (허용/차단)

---

### 4.2 데이터 변환 유틸리티

#### 목적
- Pandas DataFrame을 Django 모델 객체로 변환하는 로직 제공

#### 작업 상세

**datasets/utils/data_converter.py 파일 생성**:

```python
from typing import List, Any
from django.db import models
import pandas as pd

class DataConverter:
    """
    DataFrame을 Django 모델 인스턴스로 변환하는 유틸리티
    """

    @staticmethod
    def df_to_model_instances(df: pd.DataFrame, model_class: models.Model,
                               column_mapping: dict) -> List[models.Model]:
        """
        DataFrame의 각 행을 Django 모델 인스턴스로 변환

        Args:
            df: 변환할 DataFrame
            model_class: Django 모델 클래스
            column_mapping: CSV 컬럼명 -> 모델 필드명 매핑 딕셔너리

        Returns:
            모델 인스턴스 리스트

        Raises:
            ValueError: 데이터 변환 실패 시
        """
        instances = []

        # NaN 값을 None으로 변환
        df = df.where(pd.notna(df), None)

        for idx, row in df.iterrows():
            try:
                # 컬럼 매핑에 따라 모델 필드 딕셔너리 생성
                field_values = {}
                for csv_col, model_field in column_mapping.items():
                    if csv_col in row:
                        value = row[csv_col]
                        # Y/N을 Boolean으로 변환 (과제연계여부 등)
                        if isinstance(value, str) and value.upper() in ['Y', 'N']:
                            value = value.upper() == 'Y'
                        field_values[model_field] = value

                instance = model_class(**field_values)
                instances.append(instance)

            except Exception as e:
                raise ValueError(
                    f"데이터 변환 중 오류가 발생했습니다. "
                    f"{idx + 2}행의 데이터를 확인해주세요. (상세: {str(e)})"
                )

        return instances

    @staticmethod
    def get_column_mapping(data_type: str) -> dict:
        """
        데이터 유형에 따른 컬럼 매핑 반환
        """
        mappings = {
            'department_kpi': {
                '평가년도': 'evaluation_year',
                '단과대학': 'college',
                '학과': 'department',
                '졸업생 취업률 (%)': 'employment_rate',
                '전임교원 수 (명)': 'full_time_faculty',
                '초빙교원 수 (명)': 'visiting_faculty',
                '연간 기술이전 수입액 (억원)': 'tech_transfer_income',
                '국제학술대회 개최 횟수': 'conference_count',
            },
            'publication': {
                '논문ID': 'publication_id',
                '게재일': 'published_date',
                '단과대학': 'college',
                '학과': 'department',
                '논문제목': 'title',
                '주저자': 'primary_author',
                '참여저자': 'co_authors',
                '학술지명': 'journal_name',
                '저널등급': 'journal_rank',
                'Impact Factor': 'impact_factor',
                '과제연계여부': 'is_project_linked',
            },
            'research_project': {
                '집행ID': 'execution_id',
                '과제번호': 'project_number',
                '과제명': 'project_name',
                '연구책임자': 'research_director',
                '소속학과': 'department',
                '지원기관': 'funding_agency',
                '총연구비': 'total_research_fund',
                '집행일자': 'execution_date',
                '집행항목': 'expense_item',
                '집행금액': 'expense_amount',
                '상태': 'status',
            },
            'student': {
                '학번': 'student_id',
                '이름': 'name',
                '단과대학': 'college',
                '학과': 'department',
                '학년': 'grade',
                '과정구분': 'course',
                '학적상태': 'academic_status',
                '성별': 'gender',
                '입학년도': 'admission_year',
            },
        }
        return mappings.get(data_type, {})
```

#### 테스트 기준
- 단위 테스트: DataFrame을 모델 인스턴스로 정상 변환
- 단위 테스트: Y/N 값이 Boolean으로 정상 변환
- 단위 테스트: 잘못된 데이터 타입 시 에러 발생 및 행 번호 포함 메시지 확인
- 단위 테스트: NaN 값이 None으로 변환되는지 확인

---

### 4.3 데이터 집계 유틸리티

#### 목적
- 대시보드 조회 시 사용할 데이터 집계 함수 제공
- Chart.js 형식으로 데이터 변환

#### 작업 상세

**dashboards/utils/data_aggregator.py 파일 생성**:

```python
from django.db.models import Count, Sum, Avg
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from typing import Dict, List

class DashboardDataAggregator:
    """
    대시보드 시각화를 위한 데이터 집계 유틸리티
    """

    @staticmethod
    def get_employment_rate_by_department(year: int = None) -> Dict:
        """
        학과별 취업률 데이터 (막대 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [85.5, 88.2, ...]
            }
        """
        query = DepartmentKPI.objects.all()
        if year:
            query = query.filter(evaluation_year=year)

        query = query.order_by('department')

        labels = [kpi.department for kpi in query]
        data = [float(kpi.employment_rate) if kpi.employment_rate else 0 for kpi in query]

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_publication_count_by_year() -> Dict:
        """
        연도별 논문 수 (라인 차트용)

        Returns:
            {
                'labels': [2023, 2024, 2025],
                'data': [10, 15, 20]
            }
        """
        publications = Publication.objects.filter(published_date__isnull=False)

        # 연도별 그룹핑 및 카운트
        year_counts = {}
        for pub in publications:
            year = pub.published_date.year
            year_counts[year] = year_counts.get(year, 0) + 1

        # 정렬
        sorted_years = sorted(year_counts.keys())
        labels = sorted_years
        data = [year_counts[year] for year in sorted_years]

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_student_count_by_department(status: str = '재학') -> Dict:
        """
        학과별 재학생 수 (파이 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [120, 95, ...]
            }
        """
        students = Student.objects.filter(academic_status=status)

        # 학과별 그룹핑
        dept_counts = {}
        for student in students:
            dept = student.department
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        labels = list(dept_counts.keys())
        data = list(dept_counts.values())

        return {'labels': labels, 'data': data}

    @staticmethod
    def get_research_expense_by_department() -> Dict:
        """
        학과별 연구비 집행액 (막대 차트용)

        Returns:
            {
                'labels': ['컴퓨터공학과', '전자공학과', ...],
                'data': [1500000000, 2000000000, ...]  # 단위: 원
            }
        """
        expenses = ResearchProjectExpense.objects.all()

        # 학과별 합산
        dept_expenses = {}
        for expense in expenses:
            dept = expense.department
            amount = expense.expense_amount or 0
            dept_expenses[dept] = dept_expenses.get(dept, 0) + amount

        labels = list(dept_expenses.keys())
        data = list(dept_expenses.values())

        return {'labels': labels, 'data': data}
```

#### 테스트 기준
- 단위 테스트: 각 집계 함수가 올바른 형식의 딕셔너리 반환
- 단위 테스트: 데이터가 없을 때 빈 labels와 data 반환
- 단위 테스트: 데이터 필터링 및 그룹핑이 정확한지 확인

---

## 5. 에러 처리 공통 모듈

### 5.1 커스텀 예외 클래스

#### 목적
- 프로젝트 전반에서 사용할 명확한 예외 클래스 정의

#### 작업 상세

**core/exceptions.py 파일 생성** (core 앱 생성 필요):

```python
class DataUploadError(Exception):
    """데이터 업로드 과정에서 발생하는 에러"""
    pass

class FileValidationError(DataUploadError):
    """파일 검증 실패 시 발생하는 에러"""
    pass

class SchemaValidationError(DataUploadError):
    """스키마 검증 실패 시 발생하는 에러"""
    pass

class DataConversionError(DataUploadError):
    """데이터 변환 실패 시 발생하는 에러"""
    pass

class AuthenticationError(Exception):
    """인증 관련 에러"""
    pass

class PermissionError(Exception):
    """권한 관련 에러"""
    pass
```

#### 테스트 기준
- 단위 테스트: 각 예외 클래스가 정상 생성 및 raise 가능

---

### 5.2 에러 핸들러 유틸리티

#### 목적
- 일관된 에러 응답 형식 제공

#### 작업 상세

**core/error_handlers.py 파일 생성**:

```python
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib import messages
import logging

logger = logging.getLogger(__name__)

def handle_upload_error(request, error_message: str, status_code: int = 400):
    """
    데이터 업로드 에러 처리
    - 에러 로그 기록
    - 사용자에게 에러 메시지 표시
    """
    logger.error(f"Data upload error: {error_message}")
    messages.error(request, error_message)
    return render(request, 'datasets/upload.html', status=status_code)

def handle_database_error(request, error: Exception):
    """
    데이터베이스 에러 처리
    """
    logger.error(f"Database error: {str(error)}", exc_info=True)
    messages.error(request, "일시적인 서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
    return render(request, 'error.html', {'error_code': 500}, status=503)
```

#### 테스트 기준
- 단위 테스트: 에러 핸들러가 올바른 HTTP 상태 코드 반환
- 단위 테스트: 에러 로그 기록 확인

---

## 6. 테스트 환경 설정

### 6.1 pytest 설정

#### 목적
- TDD 프로세스를 위한 테스트 프레임워크 설정
- Django와 pytest 통합

#### 작업 상세

**프로젝트 루트에 pytest.ini 파일 생성**:

```ini
[pytest]
DJANGO_SETTINGS_MODULE = data_dashboard.settings
python_files = tests.py test_*.py *_tests.py
python_classes = Test*
python_functions = test_*
addopts =
    --verbose
    --strict-markers
    --tb=short
    --cov=.
    --cov-report=html
    --cov-report=term-missing
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Tests that take a long time to run
```

**프로젝트 루트에 conftest.py 파일 생성**:

```python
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
```

#### 테스트 기준
- `pytest` 명령이 정상 실행되고 기본 테스트들이 통과
- 커버리지 리포트가 정상 생성됨

---

### 6.2 테스트 디렉토리 구조

#### 목적
- 체계적인 테스트 파일 구조 정의

#### 작업 상세

각 앱별로 `tests/` 디렉토리 생성:

```
accounts/
  tests/
    __init__.py
    test_models.py          # User 모델 테스트
    test_views.py           # 로그인 뷰 테스트
    test_decorators.py      # 데코레이터 테스트
    test_utils.py           # 유틸리티 함수 테스트

datasets/
  tests/
    __init__.py
    test_models.py          # 데이터 모델 테스트
    test_views.py           # 업로드 뷰 테스트
    test_file_parser.py     # 파일 파싱 유틸리티 테스트
    test_data_converter.py  # 데이터 변환 유틸리티 테스트

dashboards/
  tests/
    __init__.py
    test_views.py           # 대시보드 뷰 테스트
    test_data_aggregator.py # 데이터 집계 유틸리티 테스트
```

#### 테스트 기준
- 각 앱의 `tests/` 디렉토리가 정상 생성됨
- `pytest` 명령이 모든 테스트 파일을 인식

---

### 6.3 테스트 데이터 픽스처

#### 목적
- 테스트에 사용할 샘플 데이터 제공

#### 작업 상세

**datasets/tests/fixtures/ 디렉토리 생성 및 샘플 파일 추가**:

```
datasets/tests/fixtures/
  valid_department_kpi.xlsx      # 정상 학과 KPI 파일
  invalid_schema_kpi.xlsx         # 스키마 오류 파일
  corrupted_file.xlsx             # 손상된 파일 (테스트용)
  valid_publication.xlsx          # 정상 논문 데이터
  valid_research_project.xlsx     # 정상 연구과제 데이터
  valid_student.xlsx              # 정상 학생 명부
```

#### 테스트 기준
- 픽스처 파일들이 정상 생성되고 테스트에서 사용 가능

---

## 7. URL 라우팅 기본 구조

### 7.1 프로젝트 루트 URL 설정

#### 목적
- 3개 앱의 URL을 프로젝트 메인 URLs에 연결

#### 작업 상세

**data_dashboard/urls.py 수정**:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('datasets/', include('datasets.urls')),
    path('dashboards/', include('dashboards.urls')),
]
```

#### 테스트 기준
- `python manage.py check` 명령 성공
- URL 매핑이 정상 작동하는지 통합 테스트

---

### 7.2 각 앱별 URL 파일 생성

#### 목적
- 각 앱의 URL 패턴 정의

#### 작업 상세

**accounts/urls.py 생성**:
```python
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
```

**datasets/urls.py 생성**:
```python
from django.urls import path
from . import views

app_name = 'datasets'

urlpatterns = [
    path('upload/', views.upload_view, name='upload'),
]
```

**dashboards/urls.py 생성**:
```python
from django.urls import path
from . import views

app_name = 'dashboards'

urlpatterns = [
    path('main/', views.main_dashboard_view, name='main'),
]
```

#### 테스트 기준
- `python manage.py check` 명령 성공
- URL reverse 테스트 (예: `reverse('accounts:login')`)

---

## 8. 템플릿 기본 구조

### 8.1 베이스 템플릿

#### 목적
- 모든 페이지에서 공통으로 사용할 레이아웃 정의

#### 작업 상세

**templates/ 디렉토리 생성 및 base.html 작성**:

```html
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}대학교 데이터 시각화 대시보드{% endblock %}</title>

    <!-- CSS -->
    <style>
        /* 기본 스타일 */
        body {
            font-family: 'Noto Sans KR', sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        /* 메시지 스타일 */
        .messages {
            list-style: none;
            padding: 0;
        }

        .messages li {
            padding: 10px;
            margin: 10px 0;
            border-radius: 4px;
        }

        .messages .success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .messages .error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .messages .warning {
            background-color: #fff3cd;
            color: #856404;
            border: 1px solid #ffeeba;
        }
    </style>

    {% block extra_css %}{% endblock %}
</head>
<body>
    <!-- 네비게이션 바 -->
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

    <!-- 메시지 영역 -->
    {% if messages %}
    <div class="container">
        <ul class="messages">
            {% for message in messages %}
            <li class="{{ message.tags }}">{{ message }}</li>
            {% endfor %}
        </ul>
    </div>
    {% endif %}

    <!-- 컨텐츠 영역 -->
    <div class="container">
        {% block content %}{% endblock %}
    </div>

    <!-- Chart.js CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    {% block extra_js %}{% endblock %}
</body>
</html>
```

**settings.py에 템플릿 디렉토리 등록**:

```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # 프로젝트 루트의 templates 디렉토리
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
```

#### 테스트 기준
- 베이스 템플릿이 정상 렌더링되는지 확인
- 메시지 프레임워크가 정상 작동하는지 확인

---

## 9. 로깅 설정

### 9.1 로깅 구성

#### 목적
- 애플리케이션 실행 로그 및 에러 로그 기록

#### 작업 상세

**settings.py에 LOGGING 설정 추가**:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'logs/debug.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'accounts': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
        },
        'datasets': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
        },
        'dashboards': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
        },
    },
}
```

**logs/ 디렉토리 생성**:
```bash
mkdir logs
touch logs/.gitkeep
```

**.gitignore에 로그 파일 추가**:
```
logs/*.log
```

#### 테스트 기준
- 애플리케이션 실행 시 로그 파일이 정상 생성됨
- 에러 발생 시 로그에 기록되는지 확인

---

## 10. 관리자 페이지 설정

### 10.1 Django Admin 설정

#### 목적
- 개발 단계에서 데이터 확인 및 디버깅 지원

#### 작업 상세

**accounts/admin.py**:
```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_staff']
    list_filter = ['role', 'is_staff', 'is_superuser']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('추가 정보', {'fields': ('role',)}),
    )
```

**datasets/admin.py**:
```python
from django.contrib import admin
from .models import DepartmentKPI, Publication, ResearchProjectExpense, Student

@admin.register(DepartmentKPI)
class DepartmentKPIAdmin(admin.ModelAdmin):
    list_display = ['evaluation_year', 'college', 'department', 'employment_rate']
    list_filter = ['evaluation_year', 'college']
    search_fields = ['department']

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ['publication_id', 'title', 'department', 'published_date']
    list_filter = ['department', 'journal_rank']
    search_fields = ['title', 'primary_author']

@admin.register(ResearchProjectExpense)
class ResearchProjectExpenseAdmin(admin.ModelAdmin):
    list_display = ['execution_id', 'project_name', 'department', 'expense_amount']
    list_filter = ['department', 'status']
    search_fields = ['project_name', 'research_director']

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'name', 'department', 'grade', 'academic_status']
    list_filter = ['department', 'academic_status', 'course']
    search_fields = ['student_id', 'name']
```

#### 테스트 기준
- `/admin/` URL 접속 시 관리자 페이지 정상 표시
- 슈퍼유저로 로그인 후 모든 모델이 관리자 페이지에 등록되어 있는지 확인

---

## 11. 정적 파일 설정

### 11.1 Static 및 Media 파일 설정

#### 목적
- CSS, JavaScript, 업로드된 파일 관리

#### 작업 상세

**settings.py 설정**:

```python
# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Media files (사용자가 업로드한 파일)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

**디렉토리 생성**:
```bash
mkdir static
mkdir media
```

#### 테스트 기준
- `python manage.py collectstatic` 명령 성공
- 정적 파일 접근 테스트

---

## 12. 개발 서버 실행 확인

### 12.1 개발 서버 테스트

#### 목적
- 모든 설정이 완료된 후 개발 서버 정상 작동 확인

#### 작업 상세

```bash
# 마이그레이션 실행
python manage.py migrate

# 슈퍼유저 생성
python manage.py createsuperuser

# 개발 서버 실행
python manage.py runserver
```

#### 테스트 기준
- `http://localhost:8000/admin/` 접속 성공
- 관리자 로그인 성공
- 데이터베이스 연결 정상
- 모든 앱의 URL이 정상 매핑됨

---

## 공통 모듈 작업 순서 (권장)

이 문서에 정의된 공통 모듈들은 다음 순서로 작업하는 것을 권장합니다:

1. **프로젝트 초기 설정** (섹션 1)
   - Django 프로젝트 및 앱 생성
   - 의존성 패키지 설치
   - 환경 변수 설정

2. **데이터베이스 연동 및 모델 정의** (섹션 2)
   - Supabase 연결
   - 모델 정의 및 마이그레이션

3. **테스트 환경 설정** (섹션 6)
   - pytest 설정
   - 테스트 디렉토리 구조 생성
   - fixture 작성

4. **인증 및 권한 모듈** (섹션 3)
   - 데코레이터 작성 (TDD)
   - 세션 설정

5. **데이터 처리 모듈** (섹션 4)
   - 파일 파싱 유틸리티 (TDD)
   - 데이터 변환 유틸리티 (TDD)
   - 데이터 집계 유틸리티 (TDD)

6. **에러 처리 모듈** (섹션 5)
   - 커스텀 예외 클래스
   - 에러 핸들러

7. **URL 및 템플릿 기본 구조** (섹션 7, 8)
   - URL 라우팅
   - 베이스 템플릿

8. **로깅 및 관리자 페이지** (섹션 9, 10)
   - 로깅 설정
   - Django Admin 설정

9. **정적 파일 및 개발 서버 확인** (섹션 11, 12)
   - Static/Media 설정
   - 개발 서버 테스트

---

## 공통 모듈 완료 체크리스트

공통 모듈 작업이 완료되었는지 확인하기 위한 체크리스트:

- [ ] Django 프로젝트 및 3개 앱 생성 완료
- [ ] requirements.txt 작성 및 패키지 설치 완료
- [ ] .env 파일 설정 및 환경 변수 로드 확인
- [ ] Supabase PostgreSQL 연결 성공
- [ ] 5개 모델(User, DepartmentKPI, Publication, ResearchProjectExpense, Student) 정의 완료
- [ ] 마이그레이션 파일 생성 및 실행 완료
- [ ] pytest 설정 완료 및 기본 테스트 통과
- [ ] 각 앱별 tests/ 디렉토리 생성 완료
- [ ] admin_required 데코레이터 작성 및 테스트 통과
- [ ] ExcelParser 유틸리티 작성 및 테스트 통과
- [ ] DataConverter 유틸리티 작성 및 테스트 통과
- [ ] DashboardDataAggregator 유틸리티 작성 및 테스트 통과
- [ ] 커스텀 예외 클래스 정의 완료
- [ ] 에러 핸들러 작성 완료
- [ ] 프로젝트 루트 및 각 앱의 URL 파일 생성 완료
- [ ] base.html 템플릿 작성 완료
- [ ] 로깅 설정 완료 및 로그 파일 생성 확인
- [ ] Django Admin 모델 등록 완료
- [ ] 정적 파일 설정 완료
- [ ] 개발 서버 정상 실행 확인
- [ ] 슈퍼유저 생성 및 관리자 페이지 접속 확인

**모든 체크리스트 항목이 완료되면, 3개 페이지(로그인, 데이터 업로드, 메인 대시보드)의 병렬 개발을 시작할 수 있습니다.**

---

## 추가 고려 사항

### 성능 최적화 (MVP 이후 고려)
- 데이터베이스 쿼리 최적화 (select_related, prefetch_related)
- 캐싱 전략 (Redis)
- 대용량 파일 업로드 최적화 (청크 업로드)

### 보안 강화 (MVP 이후 고려)
- 로그인 시도 횟수 제한
- CAPTCHA 추가
- 파일 업로드 크기 제한 강화
- Content Security Policy 설정

### 운영 환경 준비 (MVP 이후 고려)
- Railway 배포 설정
- 환경별 설정 분리 (dev, staging, prod)
- 데이터베이스 백업 전략
- 모니터링 및 알림 설정

---

## 문서 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0  | 2025-11-04 | CTO | 초기 작성 - 공통 모듈 작업 계획 정의 |

---

## 참고 문서

- `/docs/prd.md` - 제품 요구사항 명세
- `/docs/database.md` - 데이터베이스 스키마 설계
- `/docs/techstack.md` - 기술 스택 상세
- `/docs/userflow.md` - 사용자 플로우 정의
- `/docs/rules/tdd.md` - TDD 프로세스 가이드라인
- `/docs/usecases/1-user-authentication/spec.md` - 사용자 인증 유스케이스
- `/docs/usecases/2-data-upload/spec.md` - 데이터 업로드 유스케이스
- `/docs/usecases/3-main-dashboard-view/spec.md` - 메인 대시보드 조회 유스케이스
