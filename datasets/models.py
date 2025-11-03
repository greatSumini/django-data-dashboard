from django.db import models


class DepartmentKPI(models.Model):
    """학과별 KPI 데이터"""
    evaluation_year = models.IntegerField(verbose_name='평가년도')
    college = models.CharField(max_length=255, verbose_name='단과대학')
    department = models.CharField(max_length=255, verbose_name='학과')
    employment_rate = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        verbose_name='졸업생 취업률 (%)'
    )
    full_time_faculty = models.IntegerField(
        null=True, blank=True,
        verbose_name='전임교원 수 (명)'
    )
    visiting_faculty = models.IntegerField(
        null=True, blank=True,
        verbose_name='초빙교원 수 (명)'
    )
    tech_transfer_income = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        verbose_name='연간 기술이전 수입액 (억원)'
    )
    conference_count = models.IntegerField(
        null=True, blank=True,
        verbose_name='국제학술대회 개최 횟수'
    )

    class Meta:
        db_table = 'department_kpis'
        unique_together = [['evaluation_year', 'department']]
        verbose_name = '학과 KPI'
        verbose_name_plural = '학과 KPI 목록'
        indexes = [
            models.Index(fields=['evaluation_year', 'department']),
        ]


class Publication(models.Model):
    """논문 게재 실적"""
    publication_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='논문ID'
    )
    published_date = models.DateField(
        null=True, blank=True,
        verbose_name='게재일'
    )
    college = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='단과대학'
    )
    department = models.CharField(
        max_length=255, verbose_name='학과'
    )
    title = models.TextField(
        null=True, blank=True,
        verbose_name='논문제목'
    )
    primary_author = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='주저자'
    )
    co_authors = models.TextField(
        null=True, blank=True,
        verbose_name='참여저자'
    )
    journal_name = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='학술지명'
    )
    journal_rank = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='저널등급'
    )
    impact_factor = models.DecimalField(
        max_digits=5, decimal_places=3,
        null=True, blank=True,
        verbose_name='Impact Factor'
    )
    is_project_linked = models.BooleanField(
        null=True, blank=True,
        verbose_name='과제연계여부'
    )

    class Meta:
        db_table = 'publications'
        verbose_name = '논문'
        verbose_name_plural = '논문 목록'
        indexes = [
            models.Index(fields=['department']),
        ]


class ResearchProjectExpense(models.Model):
    """연구 과제비 집행 내역"""
    STATUS_CHOICES = [
        ('집행완료', '집행완료'),
        ('처리중', '처리중'),
    ]

    execution_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='집행ID'
    )
    project_number = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='과제번호'
    )
    project_name = models.TextField(
        null=True, blank=True,
        verbose_name='과제명'
    )
    research_director = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='연구책임자'
    )
    department = models.CharField(
        max_length=255, verbose_name='소속학과'
    )
    funding_agency = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='지원기관'
    )
    total_research_fund = models.BigIntegerField(
        null=True, blank=True,
        verbose_name='총연구비'
    )
    execution_date = models.DateField(
        null=True, blank=True,
        verbose_name='집행일자'
    )
    expense_item = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='집행항목'
    )
    expense_amount = models.BigIntegerField(
        null=True, blank=True,
        verbose_name='집행금액'
    )
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES,
        null=True, blank=True,
        verbose_name='상태'
    )

    class Meta:
        db_table = 'research_project_expenses'
        verbose_name = '연구과제 집행'
        verbose_name_plural = '연구과제 집행 목록'
        indexes = [
            models.Index(fields=['department']),
        ]


class Student(models.Model):
    """학생 명부"""
    student_id = models.CharField(
        max_length=255, primary_key=True,
        verbose_name='학번'
    )
    name = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='이름'
    )
    college = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='단과대학'
    )
    department = models.CharField(
        max_length=255, verbose_name='학과'
    )
    grade = models.IntegerField(
        null=True, blank=True,
        verbose_name='학년'
    )
    course = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='과정구분'
    )
    academic_status = models.CharField(
        max_length=50, null=True, blank=True,
        verbose_name='학적상태'
    )
    gender = models.CharField(
        max_length=10, null=True, blank=True,
        verbose_name='성별'
    )
    admission_year = models.IntegerField(
        null=True, blank=True,
        verbose_name='입학년도'
    )

    class Meta:
        db_table = 'students'
        verbose_name = '학생'
        verbose_name_plural = '학생 목록'
        indexes = [
            models.Index(fields=['department']),
            models.Index(fields=['academic_status']),
        ]
