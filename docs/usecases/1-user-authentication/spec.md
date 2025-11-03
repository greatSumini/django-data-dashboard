# 유스케이스 작성 템플릿

## 유스케이스 ID: UC-001

### 제목
사용자 인증 (로그인)

---

## 1. 개요

### 1.1 목적
허가된 사용자가 아이디와 비밀번호를 통해 대학교 데이터 시각화 대시보드 시스템에 안전하게 접근하고, 인증 세션을 생성하여 이후 요청에서 인증된 상태를 유지할 수 있도록 합니다.

### 1.2 범위
- 아이디/비밀번호 기반 인증 처리
- 세션 생성 및 쿠키 발급
- 로그인 성공 시 메인 대시보드로 리디렉션
- 로그인 실패 시 에러 메시지 표시
- **제외**: 회원가입, 비밀번호 찾기/재설정, 소셜 로그인, 다중 인증(MFA)

### 1.3 액터
- **주요 액터**: 데이터 조회자 (총장, 학장, 기획팀 등 의사결정권자) 및 데이터 관리자 (행정 직원)
- **부 액터**: Django 인증 시스템, Supabase PostgreSQL Database

---

## 2. 선행 조건

- 사용자 계정이 `users` 테이블에 사전 등록되어 있어야 합니다.
- 사용자의 비밀번호가 해시 처리되어 `password_hash` 컬럼에 저장되어 있어야 합니다.
- 시스템이 정상적으로 작동하고 있어야 합니다. (웹 서버, DB 서버 모두 정상)
- 사용자가 웹 브라우저를 통해 로그인 페이지(`/accounts/login`)에 접근 가능해야 합니다.

---

## 3. 참여 컴포넌트

- **Django accounts app**: 로그인 요청 수신, 사용자 인증 처리, 세션 생성
- **Django Template Engine**: 로그인 페이지 렌더링 및 에러 메시지 표시
- **Django Authentication System**: 비밀번호 해시 비교 및 세션 관리
- **Supabase PostgreSQL (users 테이블)**: 사용자 정보 조회 및 인증 검증

---

## 4. 기본 플로우 (Basic Flow)

### 4.1 단계별 흐름

1. **사용자**: 로그인 페이지(`/accounts/login`)에 접근
   - 입력: URL 직접 입력 또는 링크 클릭
   - 처리: Django가 로그인 템플릿을 렌더링
   - 출력: 아이디/비밀번호 입력 폼이 포함된 로그인 페이지 표시

2. **사용자**: 아이디와 비밀번호를 입력하고 '로그인' 버튼 클릭
   - 입력:
     - `username`: 사용자 아이디 (문자열)
     - `password`: 비밀번호 (평문 문자열)
   - 처리: 브라우저가 POST 요청으로 폼 데이터를 서버에 전송
   - 출력: 서버로 인증 요청 전송

3. **Django accounts/views.py**: 로그인 요청 수신 및 유효성 검증
   - 입력: POST 요청 (username, password)
   - 처리:
     - 폼 데이터가 비어있는지 검증 (클라이언트 측과 서버 측 모두 검증)
     - username과 password 필드가 모두 존재하고 빈 값이 아닌지 확인
   - 출력: 유효성 검증 결과 (통과 시 다음 단계 진행)

4. **Django Authentication System**: 사용자 조회 및 비밀번호 검증
   - 입력: username, password (평문)
   - 처리:
     - `users` 테이블에서 `username`으로 사용자 레코드 조회
     - 조회된 사용자의 `password_hash`와 입력된 비밀번호를 Django의 해시 비교 함수로 검증
   - 출력: 인증 성공/실패 결과

5. **Django accounts/views.py**: 세션 생성 및 리디렉션
   - 입력: 인증 성공한 사용자 객체
   - 처리:
     - Django 세션 생성 (`request.session` 업데이트)
     - 세션 식별자를 포함한 쿠키 발급 (HttpOnly, Secure 옵션 적용)
     - 메인 대시보드 URL(`/dashboards/main`)로 리디렉션 준비
   - 출력: 302 리디렉션 응답 + Set-Cookie 헤더

6. **사용자**: 메인 대시보드 페이지로 자동 이동
   - 입력: 리디렉션 응답
   - 처리: 브라우저가 새로운 URL로 자동 이동
   - 출력: 메인 대시보드 페이지 표시, 세션 쿠키 브라우저에 저장

### 4.2 시퀀스 다이어그램

```mermaid
sequenceDiagram
    participant U as 사용자
    participant B as 브라우저
    participant V as Django accounts/views
    participant A as Django Auth System
    participant DB as Supabase PostgreSQL

    U->>B: 로그인 페이지 접근
    B->>V: GET /accounts/login
    V-->>B: 로그인 페이지 HTML 렌더링
    B-->>U: 로그인 폼 표시

    U->>B: 아이디/비밀번호 입력 후 로그인 버튼 클릭
    B->>V: POST /accounts/login {username, password}

    V->>V: 입력값 유효성 검증 (비어있는지 확인)

    V->>A: authenticate(username, password)
    A->>DB: SELECT * FROM users WHERE username = ?
    DB-->>A: 사용자 레코드 반환
    A->>A: 비밀번호 해시 비교
    A-->>V: 인증 결과 (User 객체 또는 None)

    V->>V: 세션 생성 및 사용자 정보 저장
    V-->>B: 302 Redirect to /dashboards/main + Set-Cookie
    B->>B: 쿠키 저장
    B->>V: GET /dashboards/main
    V-->>B: 대시보드 페이지 HTML
    B-->>U: 메인 대시보드 표시
```

---

## 5. 대안 플로우 (Alternative Flows)

### 5.1 대안 플로우 1: 이미 로그인된 사용자의 재접근

**시작 조건**: 사용자가 이미 유효한 세션을 가지고 있는 상태에서 로그인 페이지에 접근

**단계**:
1. 사용자가 `/accounts/login` URL에 접근
2. Django가 세션을 확인하여 이미 인증된 상태임을 감지
3. 로그인 페이지를 표시하지 않고 즉시 메인 대시보드(`/dashboards/main`)로 리디렉션

**결과**: 사용자는 로그인 폼을 거치지 않고 바로 대시보드로 이동

---

## 6. 예외 플로우 (Exception Flows)

### 6.1 예외 상황 1: 아이디 또는 비밀번호가 입력되지 않은 경우

**발생 조건**: 사용자가 아이디 또는 비밀번호 필드를 비워둔 채 로그인 버튼을 클릭한 경우

**처리 방법**:
1. Django views에서 POST 데이터의 username 또는 password가 빈 문자열('')이거나 None인지 검증
2. 검증 실패 시 인증 처리를 중단
3. 로그인 페이지를 다시 렌더링하며 폼 객체에 에러 메시지 추가

**에러 코드**: HTTP 200 (페이지는 정상 렌더링되지만 에러 메시지 포함)

**사용자 메시지**: "아이디와 비밀번호를 모두 입력해주세요."

---

### 6.2 예외 상황 2: 존재하지 않는 아이디

**발생 조건**: 입력된 username이 `users` 테이블에 존재하지 않는 경우

**처리 방법**:
1. `users` 테이블에서 username으로 조회한 결과가 None (레코드 없음)
2. Django Authentication System이 None 반환
3. views에서 인증 실패로 처리

**에러 코드**: HTTP 200 (페이지는 정상 렌더링되지만 에러 메시지 포함)

**사용자 메시지**: "아이디 또는 비밀번호가 일치하지 않습니다."

**보안 고려사항**: 아이디 존재 여부를 유추할 수 없도록 비밀번호 오류와 동일한 메시지 사용

---

### 6.3 예외 상황 3: 비밀번호 불일치

**발생 조건**: 입력된 비밀번호가 데이터베이스에 저장된 해시 값과 일치하지 않는 경우

**처리 방법**:
1. Django의 `check_password()` 함수가 False 반환
2. Django Authentication System이 None 반환
3. views에서 인증 실패로 처리

**에러 코드**: HTTP 200 (페이지는 정상 렌더링되지만 에러 메시지 포함)

**사용자 메시지**: "아이디 또는 비밀번호가 일치하지 않습니다."

---

### 6.4 예외 상황 4: 데이터베이스 연결 실패

**발생 조건**: Supabase PostgreSQL 데이터베이스와의 연결이 끊어지거나 응답이 없는 경우

**처리 방법**:
1. Django ORM이 데이터베이스 쿼리 실행 중 `OperationalError` 예외 발생
2. views에서 예외를 catch하여 에러 로그 기록
3. 사용자에게 일반적인 시스템 오류 메시지 표시

**에러 코드**: HTTP 500 (Internal Server Error)

**사용자 메시지**: "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요."

---

## 7. 후행 조건 (Post-conditions)

### 7.1 성공 시

- **데이터베이스 변경**:
  - Django의 `django_session` 테이블에 새로운 세션 레코드 생성
  - 세션 데이터: 사용자 ID, 로그인 시간, 만료 시간 등
- **시스템 상태**:
  - 사용자의 세션이 활성화되어 이후 요청에서 인증된 사용자로 식별됨
  - 브라우저에 세션 ID 쿠키가 저장됨
- **사용자 위치**: 메인 대시보드 페이지(`/dashboards/main`)로 이동

### 7.2 실패 시

- **데이터 롤백**: 세션이 생성되지 않음 (데이터베이스 변경 없음)
- **시스템 상태**: 사용자는 비인증 상태로 유지
- **사용자 위치**: 로그인 페이지에 머물며 에러 메시지 확인

---

## 8. 비기능 요구사항

### 8.1 성능
- 로그인 요청의 평균 응답 시간: 1초 이내
- 동시 로그인 처리: 최소 10명 이상의 사용자가 동시에 로그인 요청 시 정상 처리
- 데이터베이스 조회 시간: 100ms 이내 (인덱스 활용)

### 8.2 보안
- **비밀번호 보호**:
  - 비밀번호는 Django의 PBKDF2 알고리즘으로 해시 처리하여 저장
  - 평문 비밀번호는 네트워크 전송 시 HTTPS를 통해 암호화
- **세션 보안**:
  - 세션 쿠키에 `HttpOnly` 플래그 설정 (XSS 공격 방지)
  - 세션 쿠키에 `Secure` 플래그 설정 (HTTPS 전송만 허용)
  - 세션 고정 공격 방지를 위해 로그인 성공 시 세션 ID 재발급
- **로그인 실패 정보 노출 제한**:
  - 아이디 존재 여부를 유추할 수 없도록 통합 에러 메시지 사용
- **브루트 포스 공격 방지**:
  - MVP 단계에서는 미구현 (향후 고려사항: 로그인 시도 횟수 제한, CAPTCHA 등)

### 8.3 가용성
- MVP 단계에서는 Railway의 기본 가용성 (99%) 활용
- 데이터베이스 연결 실패 시 적절한 에러 메시지 표시 및 로그 기록

---

## 9. UI/UX 요구사항

### 9.1 화면 구성

**로그인 페이지 (`/accounts/login`) 구성 요소**:
- 페이지 제목: "대학교 데이터 시각화 대시보드 로그인"
- 아이디 입력 필드:
  - 레이블: "아이디"
  - 입력 타입: text
  - placeholder: "아이디를 입력하세요"
  - 필수 입력 (required)
- 비밀번호 입력 필드:
  - 레이블: "비밀번호"
  - 입력 타입: password
  - placeholder: "비밀번호를 입력하세요"
  - 필수 입력 (required)
- 로그인 버튼:
  - 텍스트: "로그인"
  - 타입: submit
- 에러 메시지 영역:
  - 로그인 실패 시 빨간색 텍스트로 에러 메시지 표시
  - 폼 상단에 위치

### 9.2 사용자 경험

- **명확한 피드백**:
  - 로그인 버튼 클릭 후 처리 중임을 알리는 로딩 인디케이터 표시 (선택사항)
  - 실패 시 무엇이 잘못되었는지 명확한 메시지 표시
- **키보드 지원**:
  - 엔터 키로 로그인 가능
  - 탭 키로 필드 간 이동 가능
- **자동 포커스**:
  - 페이지 로드 시 아이디 입력 필드에 자동 포커스
- **에러 복구**:
  - 로그인 실패 시 기존 입력값 유지 (비밀번호는 보안상 비움)
- **반응형 디자인**:
  - 모바일, 태블릿, 데스크톱 모든 환경에서 정상 작동

---

## 10. 테스트 시나리오

### 10.1 성공 케이스

| 테스트 케이스 ID | 입력값 | 기대 결과 |
|----------------|--------|----------|
| TC-001-01 | username: "admin"<br>password: "ValidPass123!" | - HTTP 302 리디렉션 응답<br>- Set-Cookie 헤더 포함<br>- Location: /dashboards/main<br>- 세션 생성 확인 |
| TC-001-02 | username: "viewer"<br>password: "ViewerPass!" | - 성공적인 로그인<br>- viewer 권한으로 세션 생성<br>- 대시보드 페이지 접근 |
| TC-001-03 | 이미 로그인된 사용자가<br>/accounts/login 접근 | - 로그인 폼 표시 없이<br>즉시 /dashboards/main으로 리디렉션 |

### 10.2 실패 케이스

| 테스트 케이스 ID | 입력값 | 기대 결과 |
|----------------|--------|----------|
| TC-001-04 | username: ""<br>password: "ValidPass123!" | - HTTP 200 (로그인 페이지 재렌더링)<br>- 에러 메시지: "아이디와 비밀번호를 모두 입력해주세요."<br>- 세션 생성 안 됨 |
| TC-001-05 | username: "admin"<br>password: "" | - HTTP 200 (로그인 페이지 재렌더링)<br>- 에러 메시지: "아이디와 비밀번호를 모두 입력해주세요."<br>- 세션 생성 안 됨 |
| TC-001-06 | username: "nonexistent"<br>password: "anypass" | - HTTP 200 (로그인 페이지 재렌더링)<br>- 에러 메시지: "아이디 또는 비밀번호가 일치하지 않습니다."<br>- 세션 생성 안 됨 |
| TC-001-07 | username: "admin"<br>password: "WrongPassword" | - HTTP 200 (로그인 페이지 재렌더링)<br>- 에러 메시지: "아이디 또는 비밀번호가 일치하지 않습니다."<br>- 세션 생성 안 됨 |
| TC-001-08 | 데이터베이스 연결 끊김 상태 | - HTTP 500 (서버 에러 페이지)<br>- 에러 메시지: "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요."<br>- 에러 로그 기록 |

---

## 11. 관련 유스케이스

- **선행 유스케이스**: 없음 (시스템 진입점)
- **후행 유스케이스**:
  - UC-002: 데이터 업로드 (데이터 관리자 권한 필요)
  - UC-003: 메인 대시보드 조회 (로그인 성공 후 자동 이동)
- **연관 유스케이스**:
  - 로그아웃 (향후 구현 예정)
  - 세션 만료 처리 (Django 기본 기능 활용)

---

## 12. 변경 이력

| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 1.0  | 2025-11-04 | CTO | 초기 작성 - MVP 기능 범위에 맞춘 사용자 인증 유스케이스 정의 |

---

## 부록

### A. 용어 정의

- **세션 (Session)**: 사용자의 인증 상태를 서버 측에서 유지하기 위한 메커니즘. Django에서는 `django_session` 테이블에 저장되며, 클라이언트는 세션 ID를 쿠키로 보유
- **쿠키 (Cookie)**: 브라우저에 저장되는 작은 데이터 조각. 세션 ID를 전달하는 용도로 사용
- **HttpOnly**: 쿠키 속성으로, JavaScript를 통한 쿠키 접근을 차단하여 XSS 공격을 방지
- **Secure**: 쿠키 속성으로, HTTPS 연결에서만 쿠키를 전송하도록 제한
- **PBKDF2**: Password-Based Key Derivation Function 2. Django가 기본적으로 사용하는 비밀번호 해시 알고리즘
- **해시 (Hash)**: 원본 데이터를 고정된 길이의 암호화된 값으로 변환하는 단방향 함수. 비밀번호 저장에 사용

### B. 참고 자료

- Django Authentication System 공식 문서: https://docs.djangoproject.com/en/stable/topics/auth/
- Django Session Framework 공식 문서: https://docs.djangoproject.com/en/stable/topics/http/sessions/
- Supabase PostgreSQL 연동 가이드: https://supabase.com/docs/guides/database
- OWASP 인증 보안 가이드: https://owasp.org/www-project-web-security-testing-guide/
- `/docs/project.md`: 프로젝트 개요 및 요구사항
- `/docs/prd.md`: 제품 요구사항 정의서
- `/docs/userflow.md`: Flow 1 - 사용자 인증 플로우 상세
- `/docs/database.md`: `users` 테이블 스키마 정의
