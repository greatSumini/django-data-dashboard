import pandas as pd
from typing import Dict, List, Tuple, Optional
from io import BytesIO


# ========================================
# 순수 함수들 (Pure Functions)
# ========================================

def get_file_extension(filename: str) -> str:
    """
    파일명에서 확장자를 추출 (순수 함수)

    Args:
        filename: 파일명 (경로 포함 가능)

    Returns:
        소문자로 정규화된 확장자 (예: '.csv', '.xlsx')
    """
    return '.' + filename.lower().split('.')[-1] if '.' in filename else ''


def is_valid_file_extension(extension: str) -> bool:
    """
    파일 확장자가 유효한지 검증 (순수 함수)

    Args:
        extension: 파일 확장자 (예: '.csv', '.xlsx')

    Returns:
        유효하면 True, 아니면 False
    """
    allowed_extensions = {'.xlsx', '.xls', '.csv'}
    return extension.lower() in allowed_extensions


def read_file_to_dataframe(file_obj, extension: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    파일 객체를 DataFrame으로 읽기 (IO 작업, 순수하지 않음)

    Args:
        file_obj: 파일 객체
        extension: 파일 확장자

    Returns:
        (DataFrame, error_message)
        - 성공: (DataFrame, None)
        - 실패: (None, 에러 메시지)
    """
    try:
        if extension == '.csv':
            df = pd.read_csv(file_obj, encoding='utf-8-sig')
        elif extension in {'.xlsx', '.xls'}:
            df = pd.read_excel(file_obj)
        else:
            return None, f"지원하지 않는 파일 형식입니다: {extension}"
        return df, None
    except Exception as e:
        return None, f"파일을 읽을 수 없습니다. 파일이 손상되었거나 올바른 형식이 아닙니다. (상세: {str(e)})"


def get_missing_columns(actual_columns: List[str], required_columns: List[str]) -> List[str]:
    """
    누락된 컬럼 목록을 반환 (순수 함수)

    Args:
        actual_columns: 실제 DataFrame의 컬럼 목록
        required_columns: 필수 컬럼 목록

    Returns:
        누락된 컬럼 목록
    """
    return [col for col in required_columns if col not in actual_columns]


def validate_columns(df_columns: List[str], required_columns: List[str]) -> Tuple[bool, Optional[str]]:
    """
    컬럼 검증 (순수 함수)

    Args:
        df_columns: DataFrame의 컬럼 목록
        required_columns: 필수 컬럼 목록

    Returns:
        (is_valid, error_message)
        - 유효: (True, None)
        - 무효: (False, 에러 메시지)
    """
    missing = get_missing_columns(df_columns, required_columns)
    if missing:
        return False, f"파일 형식이 올바르지 않습니다. 다음 컬럼이 필요합니다: {', '.join(missing)}"
    return True, None


# ========================================
# 기존 클래스 (하위 호환성 유지)
# ========================================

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
        엑셀 또는 CSV 파일을 읽어 DataFrame으로 변환

        Args:
            file: 업로드된 파일 객체
            data_type: 데이터 유형 ('department_kpi', 'publication' 등)

        Returns:
            (DataFrame, error_message)
            - 성공 시: (DataFrame, None)
            - 실패 시: (None, 에러 메시지)
        """
        # 순수 함수 사용
        extension = get_file_extension(file.name)
        return read_file_to_dataframe(file, extension)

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

        # 순수 함수 사용
        return validate_columns(list(df.columns), required_cols)

    @staticmethod
    def validate_file_extension(filename: str) -> Tuple[bool, str]:
        """
        파일 확장자 검증 (CSV 포함)

        Returns:
            (is_valid, error_message)
        """
        # 순수 함수 사용
        extension = get_file_extension(filename)
        if is_valid_file_extension(extension):
            return True, None
        return False, "지원하지 않는 파일 형식입니다. .xlsx, .xls 또는 .csv 파일만 업로드 가능합니다."
