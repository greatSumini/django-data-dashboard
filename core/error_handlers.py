from django.http import JsonResponse
from django.shortcuts import render
from django.contrib import messages
import logging

logger = logging.getLogger(__name__)


def handle_upload_error(request, error_message: str, status_code: int = 400):
    """
    데이터 업로드 에러 처리
    - 에러 로그 기록
    - 사용자에게 에러 메시지 표시
    """
    logger.error(f"Data upload error: {error_message}")
    messages.error(request, error_message)
    return render(request, 'datasets/upload.html', status=status_code)


def handle_database_error(request, error: Exception):
    """
    데이터베이스 에러 처리
    """
    logger.error(f"Database error: {str(error)}", exc_info=True)
    messages.error(request, "일시적인 서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
    return render(request, 'error.html', {'error_code': 500}, status=503)
