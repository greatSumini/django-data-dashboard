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
