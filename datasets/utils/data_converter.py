from typing import List, Any, Optional
from django.db import models
import pandas as pd
import math


# ========================================
# 순수 함수들 (Pure Functions)
# ========================================

def normalize_empty_value(value: Any) -> Optional[Any]:
    """
    빈 값을 None으로 정규화 (순수 함수)

    빈 문자열, NaN, None을 모두 None으로 변환
    Decimal 필드 등에서 에러를 방지

    Args:
        value: 정규화할 값

    Returns:
        None 또는 원래 값
    """
    # None은 그대로 반환
    if value is None:
        return None

    # 빈 문자열을 None으로 변환
    if isinstance(value, str) and value.strip() == '':
        return None

    # NaN을 None으로 변환 (float NaN 체크)
    if isinstance(value, float) and math.isnan(value):
        return None

    return value


def convert_boolean_string(value: Any) -> Any:
    """
    Y/N 문자열을 Boolean으로 변환 (순수 함수)

    Args:
        value: 변환할 값

    Returns:
        Boolean 또는 원래 값
    """
    if isinstance(value, str) and value.upper() in ['Y', 'N']:
        return value.upper() == 'Y'
    return value


# ========================================
# 기존 클래스
# ========================================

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
                        # 순수 함수 사용: 빈 값 정규화
                        value = normalize_empty_value(value)
                        # 순수 함수 사용: Y/N을 Boolean으로 변환
                        value = convert_boolean_string(value)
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
