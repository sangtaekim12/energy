# 서울시 관광호텔 탄소배출 모니터링 시스템

서울시 관광호텔의 전력 사용량 데이터를 기반으로 탄소배출량을 시각화하고 모니터링하는 웹 애플리케이션입니다.

## 🌟 주요 기능

### 1. 인터랙티브 지도 시각화
- 서울시 관광호텔 위치를 지도에 표시
- 탄소배출 수준에 따른 색상 구분 (고/중/저배출)
- 호텔 클릭 시 상세 정보 표시

### 2. 실시간 대시보드
- **주요 지표**: 연간 전력 사용량, 탄소배출량, 월평균 사용량, 상쇄 필요 나무 수
- **월별 전력 사용량 차트**: 12개월 추이 분석
- **계절별 사용 비율**: 계절별 에너지 소비 패턴
- **월별 탄소배출량**: 탄소 배출 추이
- **평균 대비 비교**: 서울시 평균과의 비교 분석

### 3. 탄소 저감 권장사항
- 배출 수준별 맞춤 권장사항 제공
- 실행 가능한 에너지 절감 방안 안내

### 4. 검색 및 필터링
- 호텔명 또는 주소로 검색
- 배출 수준별 필터링 (전체/고/중/저배출)

### 5. 다크모드 지원
- 눈의 피로를 줄이는 다크모드 제공
- 원클릭 테마 전환

## 📊 데이터 정보

### 데이터 출처
- **파일**: `ELE_JIBUN_결합된행_통합파일.xlsx`
- **호텔 수**: 290개 서울시 관광호텔
- **기간**: 2024년 1월 ~ 12월
- **항목**: 월별 전력 사용량 (kWh), 연간 전력 사용량

### 탄소배출 계산
```
탄소배출량 (tCO₂eq) = 전력 사용량 (MWh) × 0.4653
```
- 배출계수: 0.4653 tCO₂eq/MWh (2024년 전력 배출계수)

### 배출 수준 분류
- **고배출**: 연간 150만 kWh 이상
- **중배출**: 연간 50만 ~ 150만 kWh
- **저배출**: 연간 50만 kWh 미만

## 🚀 설치 및 실행

### 1. 필수 요구사항
- Python 3.8 이상
- 웹 브라우저 (Chrome, Firefox, Safari, Edge)
- Kakao Map JavaScript API 키 (선택사항)

### 2. 데이터 준비
```bash
# 필요한 패키지 설치
pip install openpyxl pandas requests

# 좌표 데이터 생성 (샘플 좌표로 자동 생성됨)
python geocode_hotels.py
```

### 3. Kakao Map API 설정 (선택사항)

#### JavaScript API 키 발급
1. [Kakao Developers](https://developers.kakao.com/) 접속
2. 애플리케이션 생성
3. "플랫폼 > Web" 에서 사이트 도메인 등록
4. JavaScript 키 복사

#### API 키 적용
`index.html` 파일에서 다음 부분을 수정:
```html
<script type="text/javascript" src="//dapi.kakao.com/v2/maps/sdk.js?appkey=YOUR_JAVASCRIPT_KEY"></script>
```

**참고**: Kakao Map API 키가 없어도 대체 그리드 기반 시각화로 작동합니다.

### 4. 서버 실행

#### Python 간단한 서버
```bash
# 프로젝트 디렉토리에서
python -m http.server 8000
```

#### Node.js (http-server)
```bash
npx http-server -p 8000
```

### 5. 브라우저에서 접속
```
http://localhost:8000
```

## 📁 프로젝트 구조

```
webapp/
├── index.html              # 메인 HTML 파일
├── css/
│   └── styles.css         # 스타일시트
├── js/
│   └── app.js            # 메인 JavaScript
├── data/
│   ├── hotel_data.json   # 원본 호텔 데이터
│   └── hotel_data_with_coords.json  # 좌표 포함 데이터
├── geocode_hotels.py     # 좌표 변환 스크립트
├── hotel_energy_data.xlsx # 원본 엑셀 파일
└── README.md             # 프로젝트 문서
```

## 🎨 사용 방법

### 1. 지도에서 호텔 탐색
- 지도에서 호텔 마커를 확인
- 색상으로 탄소배출 수준 파악
  - 🔴 빨강: 고배출
  - 🟡 노랑: 중배출
  - 🟢 초록: 저배출

### 2. 호텔 상세 정보 확인
- 호텔 마커 클릭
- 자동으로 대시보드로 스크롤
- 다양한 차트와 지표 확인

### 3. 검색 기능 활용
- 상단 검색창에 호텔명 입력
- 실시간 필터링 및 지도 이동

### 4. 필터링
- "전체" / "고배출" / "중배출" / "저배출" 버튼 클릭
- 해당 수준의 호텔만 표시

### 5. 다크모드
- 우측 상단 달/해 아이콘 클릭
- 테마 전환

## 🔧 커스터마이징

### 배출계수 변경
`js/app.js` 파일에서 배출계수 수정:
```javascript
const EMISSION_FACTOR = 0.4653; // 원하는 값으로 변경
```

### 배출 수준 기준 변경
`js/app.js`의 `classifyEmission` 함수 수정:
```javascript
function classifyEmission(yearlyUsage) {
    if (yearlyUsage >= 1500000) return 'high';  // 고배출 기준
    if (yearlyUsage >= 500000) return 'medium'; // 중배출 기준
    return 'low';
}
```

### 색상 테마 변경
`css/styles.css`의 CSS 변수 수정:
```css
:root {
    --primary-color: #10b981;  /* 메인 색상 */
    --danger-color: #ef4444;   /* 고배출 색상 */
    --warning-color: #f59e0b;  /* 중배출 색상 */
    --success-color: #10b981;  /* 저배출 색상 */
}
```

## 📈 기술 스택

- **프론트엔드**
  - HTML5
  - CSS3 (CSS Variables, Grid, Flexbox)
  - JavaScript (ES6+)
  
- **라이브러리**
  - [Chart.js 4.4.0](https://www.chartjs.org/) - 차트 시각화
  - [Kakao Maps API](https://apis.map.kakao.com/) - 지도 (선택사항)
  - [Font Awesome 6.4.0](https://fontawesome.com/) - 아이콘
  - [Google Fonts](https://fonts.google.com/) - 폰트 (Noto Sans KR)

- **데이터 처리**
  - Python 3
  - pandas - 데이터 분석
  - openpyxl - 엑셀 파일 처리

## 🌐 브라우저 호환성

- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

## 📱 반응형 디자인

- 데스크톱 (1920px+)
- 태블릿 (768px ~ 1024px)
- 모바일 (~ 768px)

## 🔒 보안 및 개인정보

- 모든 데이터는 클라이언트 측에서 처리
- 서버로 전송되는 데이터 없음
- 개인정보 미포함

## 📝 라이선스

이 프로젝트는 교육 및 연구 목적으로 제작되었습니다.

## 🤝 기여

버그 리포트, 기능 제안, 코드 기여를 환영합니다!

## 📧 문의

프로젝트 관련 문의사항이 있으시면 이슈를 등록해주세요.

---

**© 2024 서울시 관광호텔 탄소배출 모니터링 시스템**

Made with 💚 for a sustainable future
