from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    사용자 모델
    - Django 기본 User를 확장하여 역할(role) 필드 추가
    """
    ROLE_CHOICES = [
        ('admin', '데이터 관리자'),
        ('viewer', '데이터 조회자'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='viewer',
        verbose_name='사용자 역할'
    )

    class Meta:
        db_table = 'users'
        verbose_name = '사용자'
        verbose_name_plural = '사용자 목록'

    def is_admin(self):
        """관리자 권한 확인"""
        return self.role == 'admin'
