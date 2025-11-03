# Railway 배포 가이드

이 문서는 Django 데이터 대시보드를 Railway에 배포하기 위해 **당신이 직접 수행해야 할 작업**을 정리한 것입니다.

## 현재 상태

다음 작업들은 이미 완료되었습니다:
- ✅ `Procfile` 생성 (Railway 실행 명령어)
- ✅ `runtime.txt` 생성 (Python 버전 지정)
- ✅ `requirements.txt` 업데이트 (gunicorn, whitenoise, dj-database-url 추가)
- ✅ `settings.py` 프로덕션 설정 추가
- ✅ WhiteNoise 정적 파일 서빙 설정
- ✅ DATABASE_URL 지원 추가
- ✅ Railway 환경 자동 감지 설정
- ✅ `.dockerignore` 생성

---

## 당신이 해야 할 작업

### 1단계: SECRET_KEY 생성 (2분)

프로덕션용 새로운 SECRET_KEY를 생성하세요.

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

생성된 키를 복사해두세요. 다음 단계에서 사용합니다.

---

### 2단계: Supabase 데이터베이스 정보 확인 (3분)

Supabase 대시보드에서 데이터베이스 연결 정보를 확인하세요:

1. https://supabase.com 접속 및 로그인
2. 프로젝트 선택
3. Settings → Database로 이동
4. "Connection string" 섹션에서 다음 정보 확인:
   - **Host**: `xxx.supabase.co` 형식
   - **Database name**: 보통 `postgres`
   - **Port**: `5432`
   - **User**: 보통 `postgres`
   - **Password**: 프로젝트 생성 시 설정한 비밀번호

또는 **DATABASE_URL** (Connection pooling 사용 권장):
```
postgresql://postgres.[project-id]:[password]@aws-0-ap-northeast-2.pooler.supabase.com:6543/postgres
```

---

### 3단계: Git Commit & Push (2분)

변경사항을 커밋하고 GitHub에 푸시하세요:

```bash
git add .
git commit -m "Add Railway deployment configuration"
git push origin main
```

---

### 4단계: Railway 프로젝트 생성 (5분)

#### 4-1. Railway 계정 생성/로그인
1. https://railway.app 접속
2. "Login" 클릭 → GitHub 계정으로 로그인

#### 4-2. 새 프로젝트 생성
1. "New Project" 버튼 클릭
2. "Deploy from GitHub repo" 선택
3. Repository 권한 요청 시 승인
4. `data-dashboard` 저장소 선택

#### 4-3. 환경변수 설정
Railway 대시보드에서:
1. 배포된 서비스 클릭
2. "Variables" 탭 클릭
3. 다음 환경변수들을 **하나씩** 추가:

**필수 환경변수:**

| Variable Name | Value | 설명 |
|--------------|-------|------|
| `SECRET_KEY` | 1단계에서 생성한 키 | Django SECRET_KEY |
| `DB_NAME` | `postgres` | Supabase DB 이름 |
| `DB_USER` | Supabase 사용자명 | 보통 `postgres` |
| `DB_PASSWORD` | Supabase 비밀번호 | 프로젝트 생성 시 설정 |
| `DB_HOST` | Supabase 호스트 | `xxx.supabase.co` |
| `DB_PORT` | `5432` | PostgreSQL 포트 |

**또는 DATABASE_URL 사용 (권장):**

| Variable Name | Value | 설명 |
|--------------|-------|------|
| `SECRET_KEY` | 1단계에서 생성한 키 | Django SECRET_KEY |
| `DATABASE_URL` | Supabase Connection Pooling URL | `postgresql://postgres.[id]:[password]@...pooler.supabase.com:6543/postgres` |

**중요**: Railway는 자동으로 `RAILWAY_ENVIRONMENT` 환경변수를 설정하므로, Django가 자동으로 프로덕션 모드로 전환됩니다.

#### 4-4. 재배포 트리거
환경변수 설정 후:
1. "Deployments" 탭으로 이동
2. 최신 배포 클릭
3. "Redeploy" 버튼 클릭 (환경변수 적용)

---

### 5단계: 데이터베이스 마이그레이션 실행 (3분)

Railway는 `Procfile`의 `release` 명령어로 자동 마이그레이션을 실행합니다.

**확인 방법:**
1. Railway 대시보드에서 배포 로그 확인
2. "Logs" 탭에서 다음 메시지 확인:
   ```
   Running migrations...
   Operations to perform:
     Apply all migrations: accounts, admin, auth, contenttypes, datasets, dashboards, sessions
   Running migrations:
     Applying contenttypes.0001_initial... OK
     ...
   ```

**문제 발생 시 수동 실행:**
```bash
# Railway CLI 설치
npm install -g @railway/cli

# Railway 프로젝트 연결
railway login
railway link

# 마이그레이션 실행
railway run python manage.py migrate
```

---

### 6단계: 관리자 계정 생성 (3분)

Railway CLI를 사용하여 슈퍼유저를 생성하세요:

```bash
railway run python manage.py createsuperuser
```

입력 요청:
- **Username**: 관리자 사용자명 (예: `admin`)
- **Email**: 이메일 주소
- **Password**: 강력한 비밀번호 입력 (2번)

---

### 7단계: 배포 확인 (5분)

#### 7-1. 사이트 접속
1. Railway 대시보드 → "Settings" 탭
2. "Domains" 섹션에서 생성된 URL 확인
   - 형식: `https://data-dashboard-production-xxxx.up.railway.app`
3. URL 클릭하여 사이트 접속

#### 7-2. 기능 테스트
- [ ] 로그인 페이지가 정상적으로 표시되는가?
- [ ] 6단계에서 생성한 관리자 계정으로 로그인 가능한가?
- [ ] 대시보드 페이지 접속 가능한가?
- [ ] 데이터 업로드 페이지 접속 가능한가?

#### 7-3. 로그 확인 (문제 발생 시)
Railway 대시보드 → "Logs" 탭에서 에러 메시지 확인

---

### 8단계: 초기 데이터 업로드 (선택사항, 5분)

관리자 계정으로 로그인한 후:

1. "데이터 업로드" 메뉴 클릭
2. `/docs/input-data/` 폴더의 샘플 CSV 파일 업로드:
   - `department_kpi.csv` → "학과 KPI" 유형
   - `publication_list.csv` → "출판물" 유형
   - `research_project_data.csv` → "연구 프로젝트" 유형
   - `student_roster.csv` → "학생 명단" 유형
3. 대시보드에서 차트 표시 확인

---

## 문제 해결

### 문제 1: "Bad Request (400)" 에러
**원인**: `ALLOWED_HOSTS` 설정 문제

**해결**:
1. Railway 대시보드에서 실제 도메인 확인
2. 필요시 `settings.py`의 `ALLOWED_HOSTS` 수정:
   ```python
   ALLOWED_HOSTS = ['.railway.app', '.up.railway.app', 'your-custom-domain.com']
   ```

### 문제 2: "Static files not loading"
**원인**: `collectstatic` 실패

**해결**:
```bash
railway run python manage.py collectstatic --noinput
```

### 문제 3: "Database connection error"
**원인**: 데이터베이스 환경변수 오류

**해결**:
1. Railway 대시보드 → Variables에서 DB 정보 재확인
2. Supabase에서 IP 허용 설정 확인 (기본적으로 모든 IP 허용됨)
3. `DATABASE_URL` 형식 확인:
   ```
   postgresql://USER:PASSWORD@HOST:PORT/DATABASE
   ```

### 문제 4: "500 Internal Server Error"
**원인**: 애플리케이션 에러

**해결**:
1. Railway 대시보드 → "Logs" 탭에서 상세 에러 로그 확인
2. Python 스택 트레이스에서 에러 원인 파악
3. 일반적인 원인:
   - 마이그레이션 미실행
   - SECRET_KEY 미설정
   - 데이터베이스 연결 실패

---

## 추가 작업 (선택사항)

### 커스텀 도메인 연결
Railway에서 커스텀 도메인 사용 가능:

1. Railway 대시보드 → "Settings" → "Domains"
2. "Custom Domain" 추가
3. DNS 레코드 설정:
   ```
   Type: CNAME
   Name: www (또는 원하는 서브도메인)
   Value: Railway가 제공하는 값
   ```

### 파일 업로드 저장소 변경
Railway는 ephemeral storage를 사용하므로, 업로드된 파일은 재배포 시 삭제됩니다.

**해결책**:
- AWS S3
- Cloudinary
- Supabase Storage

Django Storage 패키지 사용하여 구현 필요.

### Redis 캐싱 추가
성능 향상을 위해:

1. Railway에서 "New" → "Database" → "Redis" 추가
2. Django에 `django-redis` 설치
3. `settings.py`에 캐시 설정 추가

---

## Railway 비용

Railway 무료 플랜:
- $5 무료 크레딧/월
- 충분히 MVP 테스트 가능
- 사용량 초과 시 과금 방지:
  - Railway 대시보드 → Billing → Usage Limits 설정

---

## 완료!

배포가 성공적으로 완료되었습니다!

**배포 URL**: (Railway 대시보드에서 확인)

**다음 단계**:
1. 실제 데이터로 테스트
2. 사용자 피드백 수집
3. 기능 개선 및 버그 수정
4. 지속적 배포 (Git push → 자동 배포)

---

## 참고 자료

- Railway 공식 문서: https://docs.railway.app
- Django 배포 체크리스트: https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/
- Supabase 문서: https://supabase.com/docs

---

**문제 발생 시**: Railway 대시보드의 "Logs" 탭에서 상세 로그를 확인하세요.
