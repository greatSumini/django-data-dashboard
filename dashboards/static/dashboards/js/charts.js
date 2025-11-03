/**
 * Chart.js 초기화 함수
 * @param {Object} employmentData - 학과별 취업률 데이터
 * @param {Object} publicationData - 연도별 논문 수 데이터
 * @param {Object} studentData - 학과별 재학생 수 데이터
 * @param {Object} researchExpenseData - 학과별 연구비 집행액 데이터
 */
function initializeCharts(employmentData, publicationData, studentData, researchExpenseData) {
    // 공통 Chart.js 옵션
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                position: 'top',
            },
        }
    };

    // 1. 학과별 취업률 막대 차트
    new Chart(document.getElementById('employmentChart'), {
        type: 'bar',
        data: {
            labels: employmentData.labels,
            datasets: [{
                label: '취업률 (%)',
                data: employmentData.data,
                backgroundColor: 'rgba(54, 162, 235, 0.6)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });

    // 2. 연도별 논문 수 라인 차트
    new Chart(document.getElementById('publicationChart'), {
        type: 'line',
        data: {
            labels: publicationData.labels,
            datasets: [{
                label: '논문 수',
                data: publicationData.data,
                borderColor: 'rgba(255, 99, 132, 1)',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                tension: 0.3,
                fill: true
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });

    // 3. 학과별 재학생 비율 파이 차트
    new Chart(document.getElementById('studentChart'), {
        type: 'pie',
        data: {
            labels: studentData.labels,
            datasets: [{
                label: '재학생 수',
                data: studentData.data,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.6)',
                    'rgba(54, 162, 235, 0.6)',
                    'rgba(255, 206, 86, 0.6)',
                    'rgba(75, 192, 192, 0.6)',
                    'rgba(153, 102, 255, 0.6)',
                ],
            }]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    position: 'right',
                },
            }
        }
    });

    // 4. 학과별 연구비 집행액 막대 차트
    new Chart(document.getElementById('researchExpenseChart'), {
        type: 'bar',
        data: {
            labels: researchExpenseData.labels,
            datasets: [{
                label: '집행액 (백만원)',
                data: researchExpenseData.data.map(amount => amount / 1000000), // 원 → 백만원
                backgroundColor: 'rgba(75, 192, 192, 0.6)',
                borderColor: 'rgba(75, 192, 192, 1)',
                borderWidth: 1
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value + 'M';
                        }
                    }
                }
            }
        }
    });
}

/**
 * 추가 차트 초기화 함수
 * @param {Object} journalRankData - 저널 등급별 논문 수 데이터
 * @param {Object} deptPublicationData - 학과별 논문 수 데이터
 * @param {Object} courseStudentData - 과정별 학생 수 데이터
 * @param {Object} budgetExecutionData - 학과별 연구비 집행률 데이터
 */
function initializeAdditionalCharts(journalRankData, deptPublicationData, courseStudentData, budgetExecutionData) {
    // 공통 Chart.js 옵션
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                position: 'top',
            },
        }
    };

    // 색상 팔레트
    const colorPalette = [
        'rgba(255, 99, 132, 0.6)',
        'rgba(54, 162, 235, 0.6)',
        'rgba(255, 206, 86, 0.6)',
        'rgba(75, 192, 192, 0.6)',
        'rgba(153, 102, 255, 0.6)',
        'rgba(255, 159, 64, 0.6)',
        'rgba(199, 199, 199, 0.6)',
        'rgba(83, 102, 255, 0.6)',
    ];

    // 5. 저널 등급별 논문 수 파이 차트
    if (journalRankData.labels && journalRankData.labels.length > 0) {
        new Chart(document.getElementById('journalRankChart'), {
            type: 'pie',
            data: {
                labels: journalRankData.labels,
                datasets: [{
                    label: '논문 수',
                    data: journalRankData.data,
                    backgroundColor: colorPalette.slice(0, journalRankData.labels.length),
                }]
            },
            options: {
                ...commonOptions,
                plugins: {
                    legend: {
                        position: 'right',
                    },
                }
            }
        });
    }

    // 6. 학과별 논문 수 막대 차트 (수평)
    if (deptPublicationData.labels && deptPublicationData.labels.length > 0) {
        new Chart(document.getElementById('deptPublicationChart'), {
            type: 'bar',
            data: {
                labels: deptPublicationData.labels,
                datasets: [{
                    label: '논문 수',
                    data: deptPublicationData.data,
                    backgroundColor: 'rgba(255, 159, 64, 0.6)',
                    borderColor: 'rgba(255, 159, 64, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                ...commonOptions,
                indexAxis: 'y',  // 수평 막대
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });
    }

    // 7. 과정별 학생 수 도넛 차트
    if (courseStudentData.labels && courseStudentData.labels.length > 0) {
        new Chart(document.getElementById('courseStudentChart'), {
            type: 'doughnut',
            data: {
                labels: courseStudentData.labels,
                datasets: [{
                    label: '학생 수',
                    data: courseStudentData.data,
                    backgroundColor: colorPalette.slice(0, courseStudentData.labels.length),
                }]
            },
            options: {
                ...commonOptions,
                plugins: {
                    legend: {
                        position: 'right',
                    },
                }
            }
        });
    }

    // 8. 학과별 연구비 집행률 막대 차트
    if (budgetExecutionData.labels && budgetExecutionData.labels.length > 0) {
        new Chart(document.getElementById('budgetExecutionChart'), {
            type: 'bar',
            data: {
                labels: budgetExecutionData.labels,
                datasets: [{
                    label: '집행률 (%)',
                    data: budgetExecutionData.data,
                    backgroundColor: 'rgba(153, 102, 255, 0.6)',
                    borderColor: 'rgba(153, 102, 255, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    }
}
