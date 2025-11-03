from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import DatabaseError
from dashboards.utils.data_aggregator import DashboardDataAggregator
import logging

logger = logging.getLogger(__name__)


@login_required(login_url='/accounts/login/')
def main_dashboard_view(request):
    """
    메인 대시보드 페이지 뷰

    - 로그인한 사용자만 접근 가능
    - 4개 차트 데이터를 집계하여 템플릿에 전달
    - 데이터베이스 오류 시 적절한 에러 처리
    """
    try:
        # 1. 데이터 집계 (공통 모듈 활용)
        employment_data = DashboardDataAggregator.get_employment_rate_by_department()
        publication_data = DashboardDataAggregator.get_publication_count_by_year()
        student_data = DashboardDataAggregator.get_student_count_by_department()
        research_expense_data = DashboardDataAggregator.get_research_expense_by_department()

        # 2. 데이터 존재 여부 확인
        has_data = any([
            employment_data['labels'],
            publication_data['labels'],
            student_data['labels'],
            research_expense_data['labels']
        ])

        # 3. 템플릿 컨텍스트 구성
        context = {
            'employment_data': employment_data,
            'publication_data': publication_data,
            'student_data': student_data,
            'research_expense_data': research_expense_data,
            'has_data': has_data,
            'user': request.user,
        }

        return render(request, 'dashboards/main.html', context)

    except DatabaseError as e:
        logger.error(f"Database error in main_dashboard_view: {str(e)}", exc_info=True)
        messages.error(request, "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.")
        return render(request, 'dashboards/main.html', {'has_data': False}, status=500)

    except Exception as e:
        logger.error(f"Unexpected error in main_dashboard_view: {str(e)}", exc_info=True)
        messages.error(request, "데이터 처리 중 오류가 발생했습니다. 관리자에게 문의해주세요.")
        return render(request, 'dashboards/main.html', {'has_data': False}, status=500)
