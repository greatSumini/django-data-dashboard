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
