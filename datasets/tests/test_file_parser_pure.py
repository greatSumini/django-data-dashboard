"""
파일 파서 순수 함수 단위 테스트

TDD Red Phase: 순수 함수에 대한 테스트를 먼저 작성
"""
import pytest
import pandas as pd
from io import BytesIO
from datasets.utils.file_parser import (
    get_file_extension,
    is_valid_file_extension,
    read_file_to_dataframe,
    get_missing_columns,
    validate_columns,
)


class TestGetFileExtension:
    """파일 확장자 추출 순수 함수 테스트"""

    def test_get_extension_from_xlsx_file(self):
        """XLSX 파일에서 확장자 추출"""
        # Arrange
        filename = "data.xlsx"

        # Act
        extension = get_file_extension(filename)

        # Assert
        assert extension == ".xlsx"

    def test_get_extension_from_csv_file(self):
        """CSV 파일에서 확장자 추출"""
        # Arrange
        filename = "data.csv"

        # Act
        extension = get_file_extension(filename)

        # Assert
        assert extension == ".csv"

    def test_get_extension_case_insensitive(self):
        """대소문자 구분 없이 확장자 추출"""
        # Arrange
        filename = "DATA.XLSX"

        # Act
        extension = get_file_extension(filename)

        # Assert
        assert extension == ".xlsx"

    def test_get_extension_with_path(self):
        """경로 포함된 파일명에서 확장자 추출"""
        # Arrange
        filename = "/path/to/data.csv"

        # Act
        extension = get_file_extension(filename)

        # Assert
        assert extension == ".csv"


class TestIsValidFileExtension:
    """파일 확장자 검증 순수 함수 테스트"""

    def test_xlsx_is_valid(self):
        """XLSX 확장자는 유효함"""
        # Arrange
        extension = ".xlsx"

        # Act
        is_valid = is_valid_file_extension(extension)

        # Assert
        assert is_valid is True

    def test_xls_is_valid(self):
        """XLS 확장자는 유효함"""
        # Arrange
        extension = ".xls"

        # Act
        is_valid = is_valid_file_extension(extension)

        # Assert
        assert is_valid is True

    def test_csv_is_valid(self):
        """CSV 확장자는 유효함"""
        # Arrange
        extension = ".csv"

        # Act
        is_valid = is_valid_file_extension(extension)

        # Assert
        assert is_valid is True

    def test_pdf_is_invalid(self):
        """PDF 확장자는 유효하지 않음"""
        # Arrange
        extension = ".pdf"

        # Act
        is_valid = is_valid_file_extension(extension)

        # Assert
        assert is_valid is False

    def test_txt_is_invalid(self):
        """TXT 확장자는 유효하지 않음"""
        # Arrange
        extension = ".txt"

        # Act
        is_valid = is_valid_file_extension(extension)

        # Assert
        assert is_valid is False


class TestReadFileToDataFrame:
    """파일을 DataFrame으로 읽는 순수 함수 테스트"""

    def test_read_csv_file_success(self):
        """CSV 파일을 성공적으로 읽음"""
        # Arrange
        csv_content = b"col1,col2\nvalue1,value2\n"
        file_obj = BytesIO(csv_content)
        file_obj.name = "test.csv"
        extension = ".csv"

        # Act
        df, error = read_file_to_dataframe(file_obj, extension)

        # Assert
        assert error is None
        assert df is not None
        assert list(df.columns) == ['col1', 'col2']
        assert len(df) == 1

    def test_read_csv_with_utf8_bom(self):
        """UTF-8 BOM이 있는 CSV 파일을 읽음"""
        # Arrange
        csv_content = b"\xef\xbb\xbfcol1,col2\nvalue1,value2\n"
        file_obj = BytesIO(csv_content)
        file_obj.name = "test.csv"
        extension = ".csv"

        # Act
        df, error = read_file_to_dataframe(file_obj, extension)

        # Assert
        assert error is None
        assert df is not None
        assert 'col1' in df.columns

    def test_read_invalid_extension_returns_error(self):
        """지원하지 않는 확장자는 에러 반환"""
        # Arrange
        file_obj = BytesIO(b"content")
        file_obj.name = "test.pdf"
        extension = ".pdf"

        # Act
        df, error = read_file_to_dataframe(file_obj, extension)

        # Assert
        assert df is None
        assert error is not None
        assert "지원하지 않는 파일 형식" in error


class TestGetMissingColumns:
    """누락된 컬럼 찾기 순수 함수 테스트"""

    def test_no_missing_columns(self):
        """모든 필수 컬럼이 있으면 빈 리스트 반환"""
        # Arrange
        actual_columns = ['col1', 'col2', 'col3']
        required_columns = ['col1', 'col2']

        # Act
        missing = get_missing_columns(actual_columns, required_columns)

        # Assert
        assert missing == []

    def test_some_columns_missing(self):
        """일부 컬럼이 누락되면 해당 컬럼 리스트 반환"""
        # Arrange
        actual_columns = ['col1']
        required_columns = ['col1', 'col2', 'col3']

        # Act
        missing = get_missing_columns(actual_columns, required_columns)

        # Assert
        assert set(missing) == {'col2', 'col3'}

    def test_all_columns_missing(self):
        """모든 컬럼이 누락되면 전체 필수 컬럼 반환"""
        # Arrange
        actual_columns = []
        required_columns = ['col1', 'col2']

        # Act
        missing = get_missing_columns(actual_columns, required_columns)

        # Assert
        assert set(missing) == {'col1', 'col2'}

    def test_extra_columns_are_ignored(self):
        """추가 컬럼은 무시됨"""
        # Arrange
        actual_columns = ['col1', 'col2', 'col3', 'extra']
        required_columns = ['col1', 'col2']

        # Act
        missing = get_missing_columns(actual_columns, required_columns)

        # Assert
        assert missing == []


class TestValidateColumns:
    """컬럼 검증 순수 함수 테스트"""

    def test_valid_columns_returns_true_and_none(self):
        """유효한 컬럼은 (True, None) 반환"""
        # Arrange
        df_columns = ['col1', 'col2', 'col3']
        required_columns = ['col1', 'col2']

        # Act
        is_valid, error_msg = validate_columns(df_columns, required_columns)

        # Assert
        assert is_valid is True
        assert error_msg is None

    def test_missing_columns_returns_false_and_message(self):
        """누락된 컬럼이 있으면 (False, 에러메시지) 반환"""
        # Arrange
        df_columns = ['col1']
        required_columns = ['col1', 'col2', 'col3']

        # Act
        is_valid, error_msg = validate_columns(df_columns, required_columns)

        # Assert
        assert is_valid is False
        assert error_msg is not None
        assert 'col2' in error_msg
        assert 'col3' in error_msg
