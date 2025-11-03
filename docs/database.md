CTO로서, 제공해주신 4종의 구체적인 데이터 파일을 기반으로 기존 설계를 업데이트했습니다. 우리의 핵심 목표인 **'가장 빠른 MVP 완성'** 에 맞춰, 각 데이터 소스를 가장 직관적인 형태로 저장하고 활용하는 데 집중했습니다.

데이터가 여러 파일로 분리됨에 따라, 업로드 프로세스는 각 파일을 개별적으로 처리하고, 대시보드 조회 시 이 데이터들을 동적으로 통합하여 시각화하는 구조로 변경됩니다.

---

### **데이터베이스 관점의 데이터 플로우 (수정본)**

1.  **사용자 인증 (Authentication)**
    *   **(기존과 동일)** 사용자가 로그인을 시도하면, `users` 테이블에서 `username`을 조회하고 `password_hash`를 비교하여 인증합니다.

2.  **데이터 업로드 (분리된 데이터 소스)**
    *   데이터 관리자는 업로드 페이지에서 **어떤 종류의 데이터(학과 KPI, 논문, 연구과제, 학생명부)를 업로드할지 선택**하고 파일을 첨부합니다.
    *   시스템은 선택된 종류에 따라 지정된 테이블의 **모든 기존 데이터를 삭제(TRUNCATE)**합니다.
    *   **삽입 (INSERT):**
        *   `department_kpi.csv` → `department_kpis` 테이블에 삽입
        *   `publication_list.csv` → `publications` 테이블에 삽입
        *   `research_project_data.csv` → `research_project_expenses` 테이블에 삽입
        *   `student_roster.csv` → `students` 테이블에 삽입
    *   이 '덮어쓰기' 방식은 MVP 단계에서 데이터 버전 관리의 복잡성을 제거하고 신속한 업데이트를 보장합니다.

3.  **대시보드 조회 (데이터 통합 및 집계)**
    *   **조회 (SELECT):** 사용자가 메인 대시보드에 접근하면, 백엔드는 **4개의 데이터 테이블(`department_kpis`, `publications` 등) 각각에서** 시각화에 필요한 데이터를 모두 조회합니다.
    *   **집계 및 가공 (Aggregation & Processing):** 백엔드 로직(Django `views.py`)이 조회된 원본 데이터를 **실시간으로 집계하고 가공**합니다. 예를 들어 '학과별 논문 수'를 계산하기 위해 `publications` 테이블을 `GROUP BY`로 집계하고, '전체 재학생 수'를 계산하기 위해 `students` 테이블에서 `학적상태='재학'`인 학생 수를 `COUNT`합니다.
    *   **전달:** 최종 가공된 데이터를 Chart.js가 요구하는 JSON 형식으로 변환하여 프론트엔드로 전달, 차트를 렌더링합니다.

---

### **최소 스펙 데이터베이스 스키마 (PostgreSQL, 수정본)**

제공된 4개 CSV 파일을 저장하기 위해, 기존 `kpi_data` 테이블을 폐기하고 4개의 신규 테이블을 설계합니다. `users` 테이블은 기존 설계를 유지합니다.

#### **1. `users` 테이블 (변경 없음)**
사용자 로그인 및 권한 관리를 담당합니다.

| 컬럼명 | 데이터 타입 | 제약조건 | 설명 |
| :--- | :--- | :--- | :--- |
| `id` | `BIGINT` | `Primary Key` | 사용자의 고유 식별자 |
| `username` | `VARCHAR(255)` | `Unique`, `Not Null` | 로그인 아이디 |
| `password_hash`| `VARCHAR(255)` | `Not Null` | 해시 처리된 비밀번호 |
| `role` | `user_role` (Enum) | `Not Null` | 사용자 권한 ('admin', 'viewer') |
| `created_at` | `TIMESTAMPTZ` | `Not Null` | 생성 일시 |

#### **2. `department_kpis` 테이블 (신규)**
`department_kpi.csv` 파일의 데이터를 저장합니다.

| 컬럼명 | 데이터 타입 | 제약조건 | 설명 |
| :--- | :--- | :--- | :--- |
| `id` | `BIGINT` | `Primary Key` | 데이터 고유 식별자 |
| `evaluation_year`| `INT` | `Not Null` | 평가년도 |
| `college` | `VARCHAR(255)`| `Not Null` | 단과대학 |
| `department` | `VARCHAR(255)`| `Not Null` | 학과 |
| `employment_rate`| `NUMERIC(5, 2)`| | 졸업생 취업률 (%) |
| `full_time_faculty`| `INT` | | 전임교원 수 (명) |
| `visiting_faculty` | `INT` | | 초빙교원 수 (명) |
| `tech_transfer_income`| `NUMERIC(10, 2)`| | 연간 기술이전 수입액 (억원) |
| `conference_count`| `INT` | | 국제학술대회 개최 횟수 |

#### **3. `publications` 테이블 (신규)**
`publication_list.csv` 파일의 데이터를 저장합니다.

| 컬럼명 | 데이터 타입 | 제약조건 | 설명 |
| :--- | :--- | :--- | :--- |
| `publication_id` | `VARCHAR(255)`| `Primary Key` | 논문ID (예: PUB-23-001) |
| `published_date` | `DATE` | | 게재일 |
| `college` | `VARCHAR(255)`| | 단과대학 |
| `department` | `VARCHAR(255)`| `Not Null` | 학과 |
| `title` | `TEXT` | | 논문제목 |
| `primary_author` | `VARCHAR(255)`| | 주저자 |
| `co_authors` | `TEXT` | | 참여저자 (세미콜론으로 구분된 문자열) |
| `journal_name` | `VARCHAR(255)`| | 학술지명 |
| `journal_rank` | `VARCHAR(50)` | | 저널등급 (SCIE, KCI 등) |
| `impact_factor`| `NUMERIC(5, 3)`| | Impact Factor |
| `is_project_linked`| `BOOLEAN` | | 과제연계여부 (Y/N) |

#### **4. `research_project_expenses` 테이블 (신규)**
`research_project_data.csv` 파일의 데이터를 저장합니다.

| 컬럼명 | 데이터 타입 | 제약조건 | 설명 |
| :--- | :--- | :--- | :--- |
| `execution_id` | `VARCHAR(255)`| `Primary Key` | 집행ID (예: T2301001) |
| `project_number` | `VARCHAR(255)`| | 과제번호 |
| `project_name` | `TEXT` | | 과제명 |
| `research_director`| `VARCHAR(255)`| | 연구책임자 |
| `department` | `VARCHAR(255)`| `Not Null` | 소속학과 |
| `funding_agency` | `VARCHAR(255)`| | 지원기관 |
| `total_research_fund`| `BIGINT` | | 총연구비 |
| `execution_date` | `DATE` | | 집행일자 |
| `expense_item` | `VARCHAR(255)`| | 집행항목 |
| `expense_amount` | `BIGINT` | | 집행금액 |
| `status` | `expense_status` (Enum)| | 상태 (집행완료, 처리중 등) |

#### **5. `students` 테이블 (신규)**
`student_roster.csv` 파일의 데이터를 저장합니다.

| 컬럼명 | 데이터 타입 | 제약조건 | 설명 |
| :--- | :--- | :--- | :--- |
| `student_id` | `VARCHAR(255)`| `Primary Key` | 학번 |
| `name` | `VARCHAR(255)`| | 이름 |
| `college` | `VARCHAR(255)`| | 단과대학 |
| `department` | `VARCHAR(255)`| `Not Null` | 학과 |
| `grade` | `INT` | | 학년 |
| `course` | `VARCHAR(50)` | | 과정구분 (학사, 석사 등) |
| `academic_status`| `VARCHAR(50)` | | 학적상태 (재학, 휴학 등) |
| `gender` | `VARCHAR(10)` | | 성별 |
| `admission_year` | `INT` | | 입학년도 |

---

### **Migration SQL (PostgreSQL, 수정본)**

아래 SQL 스크립트는 위 설계를 데이터베이스에 반영합니다.

```sql
-- ## 데이터베이스 마이그레이션 스크립트 ##
-- Version: 2.0
-- Description: 분리된 4개 데이터 소스를 저장하기 위한 테이블 구조로 변경

-- 기존 타입 및 테이블이 존재할 경우 삭제 (개발 초기 단계에서만 사용)
DROP TABLE IF EXISTS students, research_project_expenses, publications, department_kpis, users;
DROP TYPE IF EXISTS expense_status, user_role;

-- ENUM 타입 정의
CREATE TYPE user_role AS ENUM ('admin', 'viewer');
CREATE TYPE expense_status AS ENUM ('집행완료', '처리중');

-- 1. users 테이블 (사용자 인증 및 권한)
CREATE TABLE users (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role user_role NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE users IS '사용자 계정 정보 및 권한';

-- 2. department_kpis 테이블 (학과별 핵심 성과)
CREATE TABLE department_kpis (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    evaluation_year INT NOT NULL,
    college VARCHAR(255) NOT NULL,
    department VARCHAR(255) NOT NULL,
    employment_rate NUMERIC(5, 2),
    full_time_faculty INT,
    visiting_faculty INT,
    tech_transfer_income NUMERIC(10, 2),
    conference_count INT
);
CREATE UNIQUE INDEX idx_kpis_unique_year_department ON department_kpis(evaluation_year, department);
COMMENT ON TABLE department_kpis IS '학과별 KPI 데이터 (department_kpi.csv)';

-- 3. publications 테이블 (논문 실적)
CREATE TABLE publications (
    publication_id VARCHAR(255) PRIMARY KEY,
    published_date DATE,
    college VARCHAR(255),
    department VARCHAR(255) NOT NULL,
    title TEXT,
    primary_author VARCHAR(255),
    co_authors TEXT,
    journal_name VARCHAR(255),
    journal_rank VARCHAR(50),
    impact_factor NUMERIC(5, 3),
    is_project_linked BOOLEAN
);
CREATE INDEX idx_publications_department ON publications(department);
COMMENT ON TABLE publications IS '논문 게재 실적 데이터 (publication_list.csv)';

-- 4. research_project_expenses 테이블 (연구 과제 집행 내역)
CREATE TABLE research_project_expenses (
    execution_id VARCHAR(255) PRIMARY KEY,
    project_number VARCHAR(255),
    project_name TEXT,
    research_director VARCHAR(255),
    department VARCHAR(255) NOT NULL,
    funding_agency VARCHAR(255),
    total_research_fund BIGINT,
    execution_date DATE,
    expense_item VARCHAR(255),
    expense_amount BIGINT,
    status expense_status
);
CREATE INDEX idx_research_expenses_department ON research_project_expenses(department);
COMMENT ON TABLE research_project_expenses IS '연구 과제비 집행 내역 (research_project_data.csv)';

-- 5. students 테이블 (학생 명부)
CREATE TABLE students (
    student_id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255),
    college VARCHAR(255),
    department VARCHAR(255) NOT NULL,
    grade INT,
    course VARCHAR(50),
    academic_status VARCHAR(50),
    gender VARCHAR(10),
    admission_year INT
);
CREATE INDEX idx_students_department ON students(department);
CREATE INDEX idx_students_status ON students(academic_status);
COMMENT ON TABLE students IS '전체 학생 명부 데이터 (student_roster.csv)';
```