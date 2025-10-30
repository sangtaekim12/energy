// 전역 변수
let hotelData = [];
let map = null;
let markers = [];
let markerLayer = null;
let selectedHotel = null;
let charts = {};

// 탄소 배출 계수 (tCO2eq/MWh) - 2024년 전력 배출계수
// 데이터 단위: kWh, 계산: (kWh / 1000) * 0.4653 = tCO2eq
const EMISSION_FACTOR = 0.4653;

// 초기화
document.addEventListener('DOMContentLoaded', async () => {
    showLoading(true);
    
    try {
        // 데이터 로드
        await loadHotelData();
        
        // Leaflet 지도 초기화
        initLeafletMap();
        
        // 이벤트 리스너 설정
        setupEventListeners();
        
        // 통계 업데이트
        updateStatistics();
        
        showLoading(false);
    } catch (error) {
        console.error('초기화 오류:', error);
        showLoading(false);
        alert('데이터를 불러오는 중 오류가 발생했습니다.');
    }
});

// 데이터 로드
async function loadHotelData() {
    try {
        const response = await fetch('data/hotel_data_with_coords.json');
        hotelData = await response.json();
        
        // 데이터 전처리
        hotelData = hotelData.map(hotel => {
            // 연간 사용량이 없으면 월별 합계로 계산
            if (!hotel.ENGY_USE_YEAR) {
                hotel.ENGY_USE_YEAR = calculateYearlyTotal(hotel);
            }
            
            // 탄소 배출량 계산
            // 데이터는 kWh 단위, MWh로 변환 후 배출계수 곱셈
            // tCO2eq = (kWh / 1000) * 0.4653 tCO2eq/MWh
            hotel.carbonEmission = (hotel.ENGY_USE_YEAR / 1000) * EMISSION_FACTOR;
            
            // 배출 수준 분류
            hotel.emissionLevel = classifyEmission(hotel.ENGY_USE_YEAR);
            
            return hotel;
        });
        
        console.log(`${hotelData.length}개의 호텔 데이터 로드 완료`);
    } catch (error) {
        console.error('데이터 로드 오류:', error);
        throw error;
    }
}

// 연간 합계 계산
function calculateYearlyTotal(hotel) {
    let total = 0;
    for (let month = 1; month <= 12; month++) {
        const key = `ENGY_USE_2024${String(month).padStart(2, '0')}`;
        total += hotel[key] || 0;
    }
    return total;
}

// 배출 수준 분류
function classifyEmission(yearlyUsage) {
    if (yearlyUsage >= 1500000) return 'high';
    if (yearlyUsage >= 500000) return 'medium';
    return 'low';
}

// Leaflet 지도 초기화
function initLeafletMap() {
    // 지도 생성 (서울시청 중심)
    map = L.map('map', {
        center: [37.5665, 126.9780],
        zoom: 12,
        zoomControl: true
    });
    
    // OpenStreetMap 타일 레이어 추가
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
    
    // 마커 레이어 그룹 생성
    markerLayer = L.layerGroup().addTo(map);
    
    // 마커 생성
    hotelData.forEach(hotel => {
        if (hotel.lat && hotel.lng) {
            createLeafletMarker(hotel);
        }
    });
}

// Leaflet 마커 생성
function createLeafletMarker(hotel) {
    const color = getMarkerColor(hotel.emissionLevel);
    
    // 커스텀 아이콘 생성
    const icon = L.divIcon({
        className: 'custom-marker',
        html: `
            <div style="
                width: 32px;
                height: 32px;
                background-color: ${color};
                border: 3px solid white;
                border-radius: 50%;
                box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                transition: transform 0.2s;
            " class="marker-icon">
                <i class="fas fa-hotel" style="color: white; font-size: 14px;"></i>
            </div>
        `,
        iconSize: [32, 32],
        iconAnchor: [16, 16],
        popupAnchor: [0, -16]
    });
    
    // 마커 생성
    const marker = L.marker([hotel.lat, hotel.lng], { icon: icon });
    
    // 팝업 내용
    const popupContent = `
        <div style="min-width: 200px;">
            <h4 style="margin: 0 0 8px 0; color: #111827; font-size: 16px;">${hotel.사업체명}</h4>
            <p style="margin: 4px 0; color: #6b7280; font-size: 13px;">
                <i class="fas fa-map-marker-alt"></i> ${hotel.상세주소 || '주소 정보 없음'}
            </p>
            <div style="margin-top: 12px; padding-top: 12px; border-top: 1px solid #e5e7eb;">
                <p style="margin: 4px 0; font-size: 13px;">
                    <strong>연간 전력:</strong> ${formatNumber(hotel.ENGY_USE_YEAR)} kWh
                </p>
                <p style="margin: 4px 0; font-size: 13px;">
                    <strong>탄소배출:</strong> ${hotel.carbonEmission.toFixed(2)} tCO₂eq
                </p>
                <p style="margin: 4px 0; font-size: 13px;">
                    <strong>배출수준:</strong> 
                    <span style="
                        background: ${color};
                        color: white;
                        padding: 2px 8px;
                        border-radius: 4px;
                        font-size: 12px;
                    ">
                        ${hotel.emissionLevel === 'high' ? '고배출' : 
                          hotel.emissionLevel === 'medium' ? '중배출' : '저배출'}
                    </span>
                </p>
            </div>
            <button onclick="selectHotelById('${hotel.MGM_BLD_PK}')" style="
                width: 100%;
                margin-top: 12px;
                padding: 8px;
                background: linear-gradient(135deg, #10b981, #059669);
                color: white;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 13px;
                font-weight: 500;
            ">
                상세 정보 보기
            </button>
        </div>
    `;
    
    marker.bindPopup(popupContent, {
        maxWidth: 300,
        className: 'custom-popup'
    });
    
    // 마커 클릭 이벤트
    marker.on('click', () => {
        // 팝업은 자동으로 열림
        marker.openPopup();
    });
    
    // 마커 레이어에 추가
    marker.addTo(markerLayer);
    
    // 마커 배열에 저장
    markers.push({ marker, hotel });
}

// 마커 색상
function getMarkerColor(level) {
    switch (level) {
        case 'high': return '#ef4444';
        case 'medium': return '#f59e0b';
        case 'low': return '#10b981';
        default: return '#6b7280';
    }
}

// ID로 호텔 선택 (전역 함수)
window.selectHotelById = function(hotelId) {
    const hotel = hotelData.find(h => h.MGM_BLD_PK === hotelId);
    if (hotel) {
        selectHotel(hotel);
    }
};

// 호텔 선택
function selectHotel(hotel) {
    selectedHotel = hotel;
    
    // 대시보드 표시
    document.querySelector('.dashboard-placeholder').style.display = 'none';
    document.querySelector('.dashboard-content').style.display = 'block';
    
    // 호텔 정보 업데이트
    updateHotelInfo(hotel);
    
    // 차트 생성
    createCharts(hotel);
    
    // 대시보드로 스크롤
    document.getElementById('dashboard').scrollIntoView({ behavior: 'smooth' });
    
    // 지도 중심 이동
    if (hotel.lat && hotel.lng) {
        map.setView([hotel.lat, hotel.lng], 15);
    }
}

// 호텔 정보 업데이트
function updateHotelInfo(hotel) {
    // 기본 정보
    document.getElementById('hotelName').textContent = hotel.사업체명;
    document.getElementById('hotelAddress').textContent = hotel.상세주소 || '주소 정보 없음';
    
    // 배출 배지
    const badge = document.getElementById('emissionBadge');
    badge.className = `emission-badge ${hotel.emissionLevel}`;
    document.getElementById('emissionLevel').textContent = 
        hotel.emissionLevel === 'high' ? '고배출' :
        hotel.emissionLevel === 'medium' ? '중배출' : '저배출';
    
    // 주요 지표
    document.getElementById('yearlyEnergy').textContent = formatNumber(hotel.ENGY_USE_YEAR);
    document.getElementById('yearlyCarbon').textContent = hotel.carbonEmission.toFixed(2);
    
    // 월평균
    const monthlyAvg = hotel.ENGY_USE_YEAR / 12;
    document.getElementById('monthlyAvg').textContent = formatNumber(monthlyAvg);
    
    // 나무 계산 (1그루당 연간 약 35.7kg CO2 흡수)
    const treesNeeded = Math.ceil((hotel.carbonEmission * 1000) / 35.7);
    document.getElementById('treesNeeded').textContent = formatNumber(treesNeeded);
    
    // 평균 대비 비교
    updateComparison(hotel);
    
    // 권장사항
    updateRecommendations(hotel);
}

// 차트 생성
function createCharts(hotel) {
    // 기존 차트 제거
    Object.values(charts).forEach(chart => chart.destroy());
    charts = {};
    
    // 월별 전력 사용량 차트
    createMonthlyChart(hotel);
    
    // 계절별 차트
    createSeasonalChart(hotel);
    
    // 월별 탄소배출량 차트
    createCarbonChart(hotel);
}

// 월별 차트
function createMonthlyChart(hotel) {
    const ctx = document.getElementById('monthlyChart');
    const months = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', '12월'];
    const data = [];
    
    for (let i = 1; i <= 12; i++) {
        const key = `ENGY_USE_2024${String(i).padStart(2, '0')}`;
        data.push(hotel[key] || 0);
    }
    
    charts.monthly = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: '전력 사용량 (kWh)',
                data: data,
                borderColor: '#10b981',
                backgroundColor: 'rgba(16, 185, 129, 0.1)',
                tension: 0.4,
                fill: true,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: true },
                tooltip: {
                    callbacks: {
                        label: (context) => `${formatNumber(context.parsed.y)} kWh`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (value) => formatNumber(value)
                    }
                }
            }
        }
    });
}

// 계절별 차트
function createSeasonalChart(hotel) {
    const ctx = document.getElementById('seasonalChart');
    
    // 계절별 합계
    const spring = (hotel.ENGY_USE_202403 || 0) + (hotel.ENGY_USE_202404 || 0) + (hotel.ENGY_USE_202405 || 0);
    const summer = (hotel.ENGY_USE_202406 || 0) + (hotel.ENGY_USE_202407 || 0) + (hotel.ENGY_USE_202408 || 0);
    const fall = (hotel.ENGY_USE_202409 || 0) + (hotel.ENGY_USE_202410 || 0) + (hotel.ENGY_USE_202411 || 0);
    const winter = (hotel.ENGY_USE_202412 || 0) + (hotel.ENGY_USE_202401 || 0) + (hotel.ENGY_USE_202402 || 0);
    
    charts.seasonal = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['봄 (3-5월)', '여름 (6-8월)', '가을 (9-11월)', '겨울 (12-2월)'],
            datasets: [{
                data: [spring, summer, fall, winter],
                backgroundColor: [
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(245, 158, 11, 0.8)',
                    'rgba(239, 68, 68, 0.8)'
                ],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' },
                tooltip: {
                    callbacks: {
                        label: (context) => {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((context.parsed / total) * 100).toFixed(1);
                            return `${context.label}: ${formatNumber(context.parsed)} kWh (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// 탄소배출량 차트
function createCarbonChart(hotel) {
    const ctx = document.getElementById('carbonChart');
    const months = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', '12월'];
    const data = [];
    
    for (let i = 1; i <= 12; i++) {
        const key = `ENGY_USE_2024${String(i).padStart(2, '0')}`;
        const usage = hotel[key] || 0; // kWh
        // kWh를 MWh로 변환 후 배출계수 적용
        const carbon = (usage / 1000) * EMISSION_FACTOR; // tCO2eq
        data.push(carbon);
    }
    
    charts.carbon = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: months,
            datasets: [{
                label: '탄소배출량 (tCO₂eq)',
                data: data,
                backgroundColor: data.map(value => {
                    if (value > 100) return 'rgba(239, 68, 68, 0.8)';
                    if (value > 50) return 'rgba(245, 158, 11, 0.8)';
                    return 'rgba(16, 185, 129, 0.8)';
                }),
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: true },
                tooltip: {
                    callbacks: {
                        label: (context) => `${context.parsed.y.toFixed(2)} tCO₂eq`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (value) => `${value.toFixed(1)}`
                    }
                }
            }
        }
    });
}

// 평균 대비 비교
function updateComparison(hotel) {
    const avgUsage = hotelData.reduce((sum, h) => sum + h.ENGY_USE_YEAR, 0) / hotelData.length;
    const hotelUsage = hotel.ENGY_USE_YEAR;
    
    const maxUsage = Math.max(avgUsage, hotelUsage);
    const hotelPercentage = (hotelUsage / maxUsage) * 100;
    const avgPercentage = (avgUsage / maxUsage) * 100;
    
    document.getElementById('thisHotelBar').style.width = `${hotelPercentage}%`;
    document.getElementById('avgBar').style.width = `${avgPercentage}%`;
    
    document.getElementById('thisHotelValue').textContent = formatNumber(hotelUsage) + ' kWh';
    document.getElementById('avgValue').textContent = formatNumber(avgUsage) + ' kWh';
    
    const difference = ((hotelUsage - avgUsage) / avgUsage * 100).toFixed(1);
    const comparisonText = hotelUsage > avgUsage 
        ? `이 호텔은 서울시 평균보다 ${Math.abs(difference)}% 더 많은 전력을 사용합니다.`
        : `이 호텔은 서울시 평균보다 ${Math.abs(difference)}% 더 적은 전력을 사용합니다.`;
    
    document.getElementById('comparisonText').textContent = comparisonText;
}

// 권장사항 업데이트
function updateRecommendations(hotel) {
    const recommendations = [];
    
    if (hotel.emissionLevel === 'high') {
        recommendations.push('고효율 LED 조명으로 교체하여 조명 전력을 30% 절감할 수 있습니다.');
        recommendations.push('스마트 온도 조절 시스템 도입으로 냉난방 에너지를 20% 절감할 수 있습니다.');
        recommendations.push('태양광 패널 설치를 고려하여 재생에너지 사용 비율을 높이세요.');
        recommendations.push('객실 미사용 시 자동 전원 차단 시스템을 도입하세요.');
    } else if (hotel.emissionLevel === 'medium') {
        recommendations.push('에너지 관리 시스템(EMS)을 도입하여 실시간 모니터링을 시작하세요.');
        recommendations.push('단열 성능 개선으로 냉난방 효율을 높이세요.');
        recommendations.push('절수 기기 설치로 온수 사용에 따른 에너지를 절감하세요.');
    } else {
        recommendations.push('현재 우수한 에너지 관리를 유지하고 있습니다!');
        recommendations.push('탄소중립 인증을 받아 친환경 호텔 브랜드를 구축하세요.');
        recommendations.push('에너지 절감 사례를 다른 호텔과 공유해보세요.');
    }
    
    const list = document.getElementById('recommendations');
    list.innerHTML = recommendations.map(rec => `<li>${rec}</li>`).join('');
}

// 통계 업데이트
function updateStatistics() {
    document.getElementById('totalHotels').textContent = hotelData.length;
    
    const totalEnergy = hotelData.reduce((sum, hotel) => sum + hotel.ENGY_USE_YEAR, 0);
    document.getElementById('totalEnergy').textContent = formatNumber(totalEnergy) + ' kWh';
}

// 이벤트 리스너 설정
function setupEventListeners() {
    // 다크모드 토글
    document.getElementById('darkModeToggle').addEventListener('click', toggleDarkMode);
    
    // 검색
    document.getElementById('searchInput').addEventListener('input', handleSearch);
    
    // 필터
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', handleFilter);
    });
    
    // 대시보드 닫기
    document.getElementById('closeDashboard').addEventListener('click', closeDashboard);
}

// 다크모드 토글
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const icon = document.querySelector('#darkModeToggle i');
    icon.className = document.body.classList.contains('dark-mode') ? 'fas fa-sun' : 'fas fa-moon';
    
    // 지도 타일 변경 (다크모드)
    if (map) {
        map.eachLayer((layer) => {
            if (layer instanceof L.TileLayer) {
                map.removeLayer(layer);
            }
        });
        
        const isDark = document.body.classList.contains('dark-mode');
        const tileUrl = isDark 
            ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
            : 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';
        
        L.tileLayer(tileUrl, {
            attribution: isDark ? '© CartoDB' : '© OpenStreetMap contributors',
            maxZoom: 19
        }).addTo(map);
    }
}

// 검색 핸들러
function handleSearch(e) {
    const query = e.target.value.toLowerCase();
    
    if (!query) {
        // 모든 마커 표시
        markers.forEach(({ marker }) => {
            marker.addTo(markerLayer);
        });
        return;
    }
    
    // 검색어와 일치하는 호텔 필터링
    const filtered = hotelData.filter(hotel => 
        hotel.사업체명.toLowerCase().includes(query) ||
        (hotel.상세주소 && hotel.상세주소.toLowerCase().includes(query))
    );
    
    // 마커 업데이트
    markers.forEach(({ marker, hotel }) => {
        if (filtered.includes(hotel)) {
            marker.addTo(markerLayer);
        } else {
            markerLayer.removeLayer(marker);
        }
    });
    
    // 첫 번째 결과로 이동
    if (filtered.length > 0) {
        const first = filtered[0];
        map.setView([first.lat, first.lng], 14);
    }
}

// 필터 핸들러
function handleFilter(e) {
    const filterBtn = e.currentTarget;
    const filter = filterBtn.dataset.filter;
    
    // 활성 버튼 업데이트
    document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
    filterBtn.classList.add('active');
    
    // 필터링
    if (filter === 'all') {
        markers.forEach(({ marker }) => marker.addTo(markerLayer));
    } else {
        markers.forEach(({ marker, hotel }) => {
            if (hotel.emissionLevel === filter) {
                marker.addTo(markerLayer);
            } else {
                markerLayer.removeLayer(marker);
            }
        });
    }
}

// 대시보드 닫기
function closeDashboard() {
    document.querySelector('.dashboard-placeholder').style.display = 'flex';
    document.querySelector('.dashboard-content').style.display = 'none';
    selectedHotel = null;
}

// 로딩 표시
function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (show) {
        overlay.classList.remove('hidden');
    } else {
        overlay.classList.add('hidden');
    }
}

// 숫자 포맷팅
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    return Math.round(num).toLocaleString('ko-KR');
}
