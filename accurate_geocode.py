#!/usr/bin/env python3
"""
정확한 주소 기반 지오코딩 스크립트
3단계 폴백 전략:
1. 전체 주소로 시도
2. 구 + 동 수준으로 시도
3. 구 중심 좌표 + 랜덤 오프셋
"""

import json
import requests
import time
import random
from typing import Optional, Dict

# 서울 구별 중심 좌표
DISTRICT_COORDS = {
    '강남구': (37.5172, 127.0473), '강동구': (37.5301, 127.1238),
    '강북구': (37.6398, 127.0256), '강서구': (37.5509, 126.8495),
    '관악구': (37.4784, 126.9516), '광진구': (37.5384, 127.0822),
    '구로구': (37.4954, 126.8874), '금천구': (37.4519, 126.8955),
    '노원구': (37.6542, 127.0568), '도봉구': (37.6688, 127.0471),
    '동대문구': (37.5744, 127.0396), '동작구': (37.5124, 126.9393),
    '마포구': (37.5663, 126.9019), '서대문구': (37.5791, 126.9368),
    '서초구': (37.4837, 127.0324), '성동구': (37.5634, 127.0371),
    '성북구': (37.5894, 127.0167), '송파구': (37.5145, 127.1059),
    '양천구': (37.5170, 126.8664), '영등포구': (37.5264, 126.8962),
    '용산구': (37.5326, 126.9910), '은평구': (37.6027, 126.9291),
    '종로구': (37.5703, 126.9770), '중구': (37.5636, 126.9976),
    '중랑구': (37.6063, 127.0925)
}

def geocode_with_nominatim(address: str, retry: int = 3) -> Optional[Dict]:
    """Nominatim을 사용하여 주소를 좌표로 변환"""
    url = "https://nominatim.openstreetmap.org/search"
    headers = {'User-Agent': 'SeoulHotelCarbonMonitoring/1.0'}
    
    for attempt in range(retry):
        try:
            params = {
                'q': address,
                'format': 'json',
                'limit': 1,
                'countrycodes': 'kr',
                'addressdetails': 1
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                results = response.json()
                if results:
                    # 서울 지역인지 확인
                    display_name = results[0].get('display_name', '')
                    if 'Seoul' in display_name or '서울' in display_name:
                        return {
                            'lat': float(results[0]['lat']),
                            'lng': float(results[0]['lon']),
                            'method': 'nominatim'
                        }
            
            # 429 Too Many Requests 처리
            if response.status_code == 429:
                wait_time = 2 ** attempt  # 지수 백오프: 1초, 2초, 4초
                print(f"      Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
                continue
                
        except Exception as e:
            if attempt < retry - 1:
                time.sleep(1)
                continue
    
    return None

def geocode_hotel(hotel_data: Dict) -> Dict:
    """
    호텔 데이터를 받아 좌표를 추가하여 반환
    3단계 폴백 전략 사용
    """
    sido = hotel_data.get('SIDO_NM', '서울특별시')
    sigungu = hotel_data.get('SIGUNGU_NM', '')
    bjdong = hotel_data.get('BJDONG_NM', '')
    bun = hotel_data.get('BUN', '')
    ji = hotel_data.get('JI')
    
    # 주소 구성
    address_num = ''
    if bun:
        bun_str = str(int(bun)) if isinstance(bun, float) else str(bun)
        if ji and not (isinstance(ji, float) and (ji != ji or ji == float('inf'))):  # NaN/inf 체크
            ji_str = str(int(ji)) if isinstance(ji, float) else str(ji)
            address_num = f"{bun_str}-{ji_str}"
        else:
            address_num = bun_str
    
    full_address = f"{sido} {sigungu} {bjdong} {address_num}".strip()
    district_dong = f"{sido} {sigungu} {bjdong}".strip()
    
    # 전략 1: 전체 주소로 시도
    print(f"    시도 1: {full_address}")
    coords = geocode_with_nominatim(full_address)
    
    if coords:
        print(f"    ✅ 성공 (전체 주소)")
        return coords
    
    time.sleep(1.1)  # API 제한 준수
    
    # 전략 2: 구 + 동 수준으로 시도
    if bjdong:
        print(f"    시도 2: {district_dong}")
        coords = geocode_with_nominatim(district_dong)
        
        if coords:
            print(f"    ✅ 성공 (구+동)")
            coords['method'] = 'district_dong'
            return coords
        
        time.sleep(1.1)
    
    # 전략 3: 구 중심 좌표 + 랜덤 오프셋
    print(f"    시도 3: {sigungu} 중심 좌표 사용")
    if sigungu in DISTRICT_COORDS:
        base_lat, base_lng = DISTRICT_COORDS[sigungu]
        # ±0.005도 = 약 ±500m 오프셋
        lat = round(base_lat + random.uniform(-0.005, 0.005), 6)
        lng = round(base_lng + random.uniform(-0.005, 0.005), 6)
        print(f"    ⚠️  폴백 (구 중심 + 오프셋)")
        return {
            'lat': lat,
            'lng': lng,
            'method': 'district_fallback'
        }
    
    # 최종 폴백: 서울시청
    print(f"    ⚠️  최종 폴백 (서울시청)")
    return {
        'lat': 37.5665,
        'lng': 126.9780,
        'method': 'seoul_city_hall'
    }

def main():
    """메인 실행 함수"""
    print("=" * 80)
    print("서울 관광호텔 정확한 지오코딩")
    print("=" * 80)
    
    # 기존 데이터 로드
    with open('data/hotel_data_with_coords.json', 'r', encoding='utf-8') as f:
        hotels = json.load(f)
    
    print(f"\n총 {len(hotels)}개 호텔 처리 시작\n")
    
    # 통계
    stats = {
        'nominatim': 0,
        'district_dong': 0,
        'district_fallback': 0,
        'seoul_city_hall': 0
    }
    
    # 각 호텔 지오코딩
    for idx, hotel in enumerate(hotels):
        print(f"[{idx+1}/{len(hotels)}] {hotel.get('사업체명', 'Unknown')}")
        
        # 새 좌표 획득
        result = geocode_hotel(hotel)
        
        # 좌표 업데이트
        hotel['lat'] = result['lat']
        hotel['lng'] = result['lng']
        
        # 통계 업데이트
        method = result.get('method', 'nominatim')
        stats[method] = stats.get(method, 0) + 1
        
        print(f"    좌표: ({result['lat']}, {result['lng']})\n")
        
        # 매 10개마다 중간 저장
        if (idx + 1) % 10 == 0:
            print(f"  💾 중간 저장... ({idx+1}개 완료)")
            with open('data/hotel_data_with_coords_backup.json', 'w', encoding='utf-8') as f:
                json.dump(hotels, f, ensure_ascii=False, indent=2)
        
        # Rate limiting
        time.sleep(1.1)
    
    # 최종 저장
    print("\n최종 데이터 저장 중...")
    with open('data/hotel_data_with_coords.json', 'w', encoding='utf-8') as f:
        json.dump(hotels, f, ensure_ascii=False, indent=2)
    
    # 결과 요약
    print("\n" + "=" * 80)
    print("지오코딩 완료!")
    print("=" * 80)
    print(f"총 호텔 수: {len(hotels)}")
    print(f"\n방법별 통계:")
    print(f"  - 전체 주소 매칭: {stats['nominatim']}개")
    print(f"  - 구+동 매칭: {stats['district_dong']}개")
    print(f"  - 구 중심 폴백: {stats['district_fallback']}개")
    print(f"  - 서울시청 폴백: {stats['seoul_city_hall']}개")
    
    accuracy = (stats['nominatim'] + stats['district_dong']) / len(hotels) * 100
    print(f"\n정확도: {accuracy:.1f}%")
    print("=" * 80)

if __name__ == "__main__":
    main()
