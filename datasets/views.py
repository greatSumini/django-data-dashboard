from django.shortcuts import render
from django.contrib import messages
from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError
from accounts.decorators import admin_required
from datasets.models import DepartmentKPI, Publication, ResearchProjectExpense, Student
from datasets.utils.file_parser import ExcelParser
from datasets.utils.data_converter import DataConverter
from core.exceptions import FileValidationError, SchemaValidationError
import logging

logger = logging.getLogger(__name__)

# 데이터 유형별 모델 매핑
DATA_TYPE_MODEL_MAP = {
    'department_kpi': DepartmentKPI,
    'publication': Publication,
    'research_project': ResearchProjectExpense,
    'student': Student,
}


@admin_required
def upload_view(request):
    """
    데이터 업로드 페이지
    - GET: 업로드 폼 표시
    - POST: 파일 업로드 처리
    """
    if request.method == 'POST':
        return handle_file_upload(request)

    return render(request, 'datasets/upload.html')


def handle_file_upload(request):
    """
    파일 업로드 처리 로직
    """
    try:
        # 1. 요청 데이터 검증
        data_type = request.POST.get('data_type')
        uploaded_file = request.FILES.get('file')

        if not uploaded_file:
            raise FileValidationError("업로드할 파일을 선택해주세요.")

        if not data_type or data_type not in DATA_TYPE_MODEL_MAP:
            raise FileValidationError("올바른 데이터 유형을 선택해주세요.")

        # 2. 파일 확장자 검증
        is_valid, error_msg = ExcelParser.validate_file_extension(uploaded_file.name)
        if not is_valid:
            raise FileValidationError(error_msg)

        # 3. 엑셀 파일 읽기
        df, error_msg = ExcelParser.read_excel(uploaded_file, data_type)
        if df is None:
            raise FileValidationError(error_msg)

        # 4. 스키마 검증
        is_valid, error_msg = ExcelParser.validate_schema(df, data_type)
        if not is_valid:
            raise SchemaValidationError(error_msg)

        # 5. 데이터 변환 및 저장
        model_class = DATA_TYPE_MODEL_MAP[data_type]
        column_mapping = DataConverter.get_column_mapping(data_type)

        with transaction.atomic():
            # 기존 데이터 삭제
            model_class.objects.all().delete()
            logger.info(f"Deleted all existing {data_type} data")

            # 새 데이터 변환
            instances = DataConverter.df_to_model_instances(df, model_class, column_mapping)

            # 일괄 삽입
            model_class.objects.bulk_create(instances)
            logger.info(f"Inserted {len(instances)} {data_type} records")

        # 6. 성공 메시지
        messages.success(request, f"{len(instances)}건의 데이터가 성공적으로 업로드되었습니다.")
        return render(request, 'datasets/upload.html')

    except (FileValidationError, SchemaValidationError, ValueError) as e:
        # 예상된 검증 에러 처리
        messages.error(request, str(e))
        return render(request, 'datasets/upload.html', status=400)

    except DjangoValidationError as e:
        # Django 모델 필드 검증 에러 (데이터 타입 오류 등)
        error_message = str(e.messages[0]) if hasattr(e, 'messages') else str(e)
        messages.error(request, f"데이터 변환 중 오류가 발생했습니다. {error_message}")
        return render(request, 'datasets/upload.html', status=400)

    except Exception as e:
        # 예상치 못한 에러 처리
        logger.error(f"Unexpected error during file upload: {str(e)}", exc_info=True)
        messages.error(request, "일시적인 서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
        return render(request, 'datasets/upload.html', status=503)
