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
