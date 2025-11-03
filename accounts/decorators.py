from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    """
    관리자 권한이 필요한 뷰에 적용하는 데코레이터
    - 로그인하지 않은 경우: 로그인 페이지로 리디렉션
    - 로그인했으나 viewer 권한인 경우: 403 에러 또는 메인 대시보드로 리디렉션
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, '로그인이 필요합니다.')
            return redirect('accounts:login')

        if not request.user.is_admin():
            messages.error(request, '이 페이지에 접근할 권한이 없습니다. 데이터 관리자 권한이 필요합니다.')
            return redirect('dashboards:main')

        return view_func(request, *args, **kwargs)
    return wrapper
