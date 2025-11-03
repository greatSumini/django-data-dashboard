"""
데이터 변환기 Decimal 필드 처리 테스트

TDD Red Phase: Decimal 필드의 빈 값 처리 테스트
"""
import pytest
import pandas as pd
from decimal import Decimal
from datasets.utils.data_converter import DataConverter
from datasets.models import Publication


class TestDecimalFieldConversion:
    """Decimal 필드 변환 테스트"""

    def test_convert_valid_decimal_value(self):
        """유효한 Decimal 값 변환"""
        # Arrange
        df = pd.DataFrame([{
            '논문ID': 'PUB-001',
            '게재일': '2024-01-01',
            '단과대학': '공과대학',
            '학과': '컴퓨터공학과',
            '논문제목': 'Test Paper',
            '주저자': '홍길동',
            '참여저자': '김철수',
            '학술지명': 'Test Journal',
            '저널등급': 'SCIE',
            'Impact Factor': 3.5,
            '과제연계여부': 'Y'
        }])
        column_mapping = DataConverter.get_column_mapping('publication')

        # Act
        instances = DataConverter.df_to_model_instances(df, Publication, column_mapping)

        # Assert
        assert len(instances) == 1
        assert instances[0].impact_factor == Decimal('3.5')

    def test_convert_none_decimal_value(self):
        """None인 Decimal 값 변환"""
        # Arrange
        df = pd.DataFrame([{
            '논문ID': 'PUB-002',
            '게재일': '2024-01-01',
            '단과대학': '인문대학',
            '학과': '국문학과',
            '논문제목': 'Test Paper',
            '주저자': '홍길동',
            '참여저자': '김철수',
            '학술지명': 'Test Journal',
            '저널등급': 'KCI',
            'Impact Factor': None,
            '과제연계여부': 'N'
        }])
        column_mapping = DataConverter.get_column_mapping('publication')

        # Act
        instances = DataConverter.df_to_model_instances(df, Publication, column_mapping)

        # Assert
        assert len(instances) == 1
        assert instances[0].impact_factor is None

    def test_convert_empty_string_decimal_value(self):
        """빈 문자열인 Decimal 값을 None으로 변환"""
        # Arrange
        df = pd.DataFrame([{
            '논문ID': 'PUB-003',
            '게재일': '2024-01-01',
            '단과대학': '인문대학',
            '학과': '철학과',
            '논문제목': 'Test Paper',
            '주저자': '홍길동',
            '참여저자': '김철수',
            '학술지명': 'Test Journal',
            '저널등급': 'KCI',
            'Impact Factor': '',
            '과제연계여부': 'N'
        }])
        column_mapping = DataConverter.get_column_mapping('publication')

        # Act
        instances = DataConverter.df_to_model_instances(df, Publication, column_mapping)

        # Assert
        assert len(instances) == 1
        assert instances[0].impact_factor is None

    def test_convert_nan_decimal_value(self):
        """NaN인 Decimal 값을 None으로 변환"""
        # Arrange
        df = pd.DataFrame([{
            '논문ID': 'PUB-004',
            '게재일': '2024-01-01',
            '단과대학': '인문대학',
            '학과': '철학과',
            '논문제목': 'Test Paper',
            '주저자': '홍길동',
            '참여저자': '김철수',
            '학술지명': 'Test Journal',
            '저널등급': 'KCI',
            'Impact Factor': float('nan'),
            '과제연계여부': 'N'
        }])
        column_mapping = DataConverter.get_column_mapping('publication')

        # Act
        instances = DataConverter.df_to_model_instances(df, Publication, column_mapping)

        # Assert
        assert len(instances) == 1
        assert instances[0].impact_factor is None
