"""
테스트용 Fixture 파일 생성 스크립트
"""
import pandas as pd
from pathlib import Path
import io

FIXTURES_DIR = Path(__file__).parent / 'fixtures'
FIXTURES_DIR.mkdir(exist_ok=True)


def create_valid_department_kpi():
    """정상적인 학과 KPI 파일 생성"""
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
    print(f"Created: {FIXTURES_DIR / 'valid_department_kpi.xlsx'}")


def create_valid_publication():
    """정상적인 논문 목록 파일 생성"""
    data = {
        '논문ID': ['PUB-23-001', 'PUB-23-002', 'PUB-24-001'],
        '게재일': ['2023-03-15', '2023-06-20', '2024-01-10'],
        '단과대학': ['공과대학', '공과대학', '공과대학'],
        '학과': ['컴퓨터공학과', '전자공학과', '컴퓨터공학과'],
        '논문제목': [
            'Deep Learning Approach for Image Recognition',
            'Efficient Algorithm for Data Processing',
            'Novel Method for Network Optimization'
        ],
        '주저자': ['김철수', '이영희', '박민수'],
        '참여저자': ['홍길동;김영수', '최민지', '정대한;이지은'],
        '학술지명': ['IEEE Transactions on AI', 'ACM Computing Surveys', 'Nature Communications'],
        '저널등급': ['SCIE', 'SCIE', 'SCIE'],
        'Impact Factor': [3.521, 4.125, 5.834],
        '과제연계여부': ['Y', 'N', 'Y'],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'valid_publication.xlsx', index=False)
    print(f"Created: {FIXTURES_DIR / 'valid_publication.xlsx'}")


def create_valid_research_project():
    """정상적인 연구과제 데이터 파일 생성"""
    data = {
        '집행ID': ['T2301001', 'T2301002', 'T2401001'],
        '과제번호': ['PRJ-2023-01', 'PRJ-2023-02', 'PRJ-2024-01'],
        '과제명': [
            'AI 기반 스마트 시티 기술 개발',
            '차세대 통신 시스템 연구',
            '친환경 에너지 저장 기술 개발'
        ],
        '연구책임자': ['김철수', '이영희', '박민수'],
        '소속학과': ['컴퓨터공학과', '전자공학과', '컴퓨터공학과'],
        '지원기관': ['과학기술부', '산업통상자원부', '환경부'],
        '총연구비': [500000000, 800000000, 600000000],
        '집행일자': ['2023-01-15', '2023-03-20', '2024-01-10'],
        '집행항목': ['연구장비 구입', '인건비', '재료비'],
        '집행금액': [150000000, 200000000, 180000000],
        '상태': ['집행완료', '집행완료', '처리중'],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'valid_research_project.xlsx', index=False)
    print(f"Created: {FIXTURES_DIR / 'valid_research_project.xlsx'}")


def create_valid_student():
    """정상적인 학생 명부 파일 생성"""
    data = {
        '학번': ['2020001', '2021002', '2022003', '2023004'],
        '이름': ['김철수', '이영희', '박민수', '정지은'],
        '단과대학': ['공과대학', '공과대학', '공과대학', '공과대학'],
        '학과': ['컴퓨터공학과', '전자공학과', '컴퓨터공학과', '전자공학과'],
        '학년': [4, 3, 2, 1],
        '과정구분': ['학사', '학사', '학사', '학사'],
        '학적상태': ['재학', '재학', '휴학', '재학'],
        '성별': ['남', '여', '남', '여'],
        '입학년도': [2020, 2021, 2022, 2023],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'valid_student.xlsx', index=False)
    print(f"Created: {FIXTURES_DIR / 'valid_student.xlsx'}")


def create_invalid_schema_kpi():
    """필수 컬럼이 누락된 학과 KPI 파일 생성"""
    data = {
        '평가년도': [2023],
        '단과대학': ['공과대학'],
        '학과': ['컴퓨터공학과'],
        # '졸업생 취업률 (%)' 컬럼 누락
        '전임교원 수 (명)': [15],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'invalid_schema_kpi.xlsx', index=False)
    print(f"Created: {FIXTURES_DIR / 'invalid_schema_kpi.xlsx'}")


def create_invalid_extension_file():
    """잘못된 확장자 파일 생성 (PDF)"""
    filepath = FIXTURES_DIR / 'invalid_extension.pdf'
    with open(filepath, 'w') as f:
        f.write('%PDF-1.4\nThis is a fake PDF file for testing.\n')
    print(f"Created: {filepath}")


def create_corrupted_file():
    """손상된 엑셀 파일 생성"""
    filepath = FIXTURES_DIR / 'corrupted_file.xlsx'
    with open(filepath, 'wb') as f:
        # 잘못된 바이너리 데이터 작성 (엑셀 파일이 아님)
        f.write(b'This is not a valid Excel file content.')
    print(f"Created: {filepath}")


def create_invalid_data_type_kpi():
    """데이터 타입 변환 오류가 발생하는 파일 생성"""
    data = {
        '평가년도': [2023, 2024],
        '단과대학': ['공과대학', '공과대학'],
        '학과': ['컴퓨터공학과', '전자공학과'],
        '졸업생 취업률 (%)': ['invalid_number', 88.2],  # 숫자 필드에 문자열
        '전임교원 수 (명)': [15, 18],
        '초빙교원 수 (명)': [4, 3],
        '연간 기술이전 수입액 (억원)': [8.5, 12.1],
        '국제학술대회 개최 횟수': [2, 3],
    }
    df = pd.DataFrame(data)
    df.to_excel(FIXTURES_DIR / 'invalid_data_type_kpi.xlsx', index=False)
    print(f"Created: {FIXTURES_DIR / 'invalid_data_type_kpi.xlsx'}")


if __name__ == '__main__':
    print("Creating test fixtures...")
    create_valid_department_kpi()
    create_valid_publication()
    create_valid_research_project()
    create_valid_student()
    create_invalid_schema_kpi()
    create_invalid_extension_file()
    create_corrupted_file()
    create_invalid_data_type_kpi()
    print("\nAll fixtures created successfully!")
