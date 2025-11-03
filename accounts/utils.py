def get_user_display_name(user):
    """
    사용자의 표시 이름을 반환
    - 이름이 있으면 이름, 없으면 username 반환
    """
    return user.get_full_name() or user.username


def get_user_role_display(user):
    """
    사용자의 역할을 한글로 반환
    """
    return user.get_role_display()
