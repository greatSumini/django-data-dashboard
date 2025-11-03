from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.urls import reverse


def login_view(request):
    """
    로그인 뷰
    - GET: 로그인 폼 렌더링
    - POST: 인증 처리 및 세션 생성
    """
    # 이미 로그인된 사용자는 메인 대시보드로 리디렉션
    if request.user.is_authenticated:
        return redirect('dashboards:main')

    if request.method == 'POST':
        # 폼 데이터 추출
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # 입력값 유효성 검증
        if not username or not password:
            messages.error(request, '아이디와 비밀번호를 모두 입력해주세요.')
            return render(request, 'accounts/login.html')

        # Django Authentication System을 통한 인증
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # 인증 성공: 세션 생성 및 로그인 처리
            login(request, user)

            # 메인 대시보드로 리디렉션
            return redirect('dashboards:main')
        else:
            # 인증 실패: 에러 메시지 표시
            messages.error(request, '아이디 또는 비밀번호가 일치하지 않습니다.')
            return render(request, 'accounts/login.html')

    # GET 요청: 로그인 폼 렌더링
    return render(request, 'accounts/login.html')


def logout_view(request):
    """로그아웃 뷰 (향후 구현)"""
    from django.contrib.auth import logout
    logout(request)
    return redirect('accounts:login')
