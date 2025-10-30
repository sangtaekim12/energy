#!/usr/bin/env python3
"""
좌표 정확도 검증 스크립트
- 중복 좌표 확인
- 구 범위 내 좌표 확인
- 의심스러운 좌표 식별
"""

import json
from collections import Counter

# 서울 각 구의 대략적인 범위 (위도, 경도 min/max)
district_bounds = {
    '강남구': {'lat': (37.47, 37.54), 'lng': (127.00, 127.15)},
    '강동구': {'lat': (37.51, 37.56), 'lng': (127.09, 127.18)},
    '강북구': {'lat': (37.61, 37.67), 'lng': (127.00, 127.05)},
    '강서구': {'lat': (37.53, 37.58), 'lng': (126.80, 126.91)},
    '관악구': {'lat': (37.46, 37.50), 'lng': (126.92, 126.99)},
    '광진구': {'lat': (37.52, 37.56), 'lng': (127.06, 127.11)},
    '구로구': {'lat': (37.48, 37.52), 'lng': (126.82, 126.91)},
    '금천구': {'lat': (37.44, 37.48), 'lng': (126.88, 126.93)},
    '노원구': {'lat': (37.63, 37.68), 'lng': (127.03, 127.08)},
    '도봉구': {'lat': (37.65, 37.71), 'lng': (127.02, 127.07)},
    '동대문구': {'lat': (37.56, 37.60), 'lng': (127.02, 127.07)},
    '동작구': {'lat': (37.49, 37.53), 'lng': (126.92, 126.97)},
    '마포구': {'lat': (37.54, 37.58), 'lng': (126.88, 126.95)},
    '서대문구': {'lat': (37.56, 37.60), 'lng': (126.91, 126.97)},
    '서초구': {'lat': (37.46, 37.52), 'lng': (126.98, 127.09)},
    '성동구': {'lat': (37.55, 37.58), 'lng': (127.02, 127.06)},
    '성북구': {'lat': (37.57, 37.62), 'lng': (126.98, 127.05)},
    '송파구': {'lat': (37.49, 37.54), 'lng': (127.06, 127.15)},
    '양천구': {'lat': (37.51, 37.54), 'lng': (126.84, 126.90)},
    '영등포구': {'lat': (37.51, 37.54), 'lng': (126.88, 126.93)},
    '용산구': {'lat': (37.52, 37.55), 'lng': (126.96, 127.02)},
    '은평구': {'lat': (37.58, 37.64), 'lng': (126.90, 126.96)},
    '종로구': {'lat': (37.56, 37.61), 'lng': (126.96, 127.01)},
    '중구': {'lat': (37.55, 37.58), 'lng': (126.97, 127.02)},
    '중랑구': {'lat': (37.58, 37.62), 'lng': (127.07, 127.11)},
}

def verify_coordinates():
    """좌표 검증 수행"""
    with open('data/hotel_data_with_coords.json', 'r', encoding='utf-8') as f:
        hotels = json.load(f)
    
    print(f"=" * 80)
    print(f"좌표 검증: 총 {len(hotels)}개 호텔")
    print(f"=" * 80)
    
    # 1. 중복 좌표 확인
    coord_pairs = [(h['lat'], h['lng']) for h in hotels]
    coord_counts = Counter(coord_pairs)
    duplicates = {k: v for k, v in coord_counts.items() if v > 1}
    
    print(f"\n[1] 중복 좌표 분석")
    print(f"  총 고유 좌표 수: {len(coord_counts)}")
    print(f"  중복 좌표 수: {len(duplicates)}")
    
    if duplicates:
        print(f"\n  중복 좌표 상세 (상위 10개):")
        sorted_dups = sorted(duplicates.items(), key=lambda x: x[1], reverse=True)[:10]
        for (lat, lng), count in sorted_dups:
            print(f"    ({lat}, {lng}): {count}개 호텔")
            dup_hotels = [h for h in hotels if h['lat'] == lat and h['lng'] == lng]
            for h in dup_hotels[:3]:  # 처음 3개만 표시
                print(f"      - {h['사업체명']} ({h['상세주소']})")
            if len(dup_hotels) > 3:
                print(f"      ... 외 {len(dup_hotels)-3}개")
    
    # 2. 구 범위 검증
    print(f"\n[2] 구 범위 검증")
    out_of_bounds = []
    
    for hotel in hotels:
        district = hotel.get('SIGUNGU_NM', '')
        lat, lng = hotel['lat'], hotel['lng']
        
        if district in district_bounds:
            bounds = district_bounds[district]
            lat_ok = bounds['lat'][0] <= lat <= bounds['lat'][1]
            lng_ok = bounds['lng'][0] <= lng <= bounds['lng'][1]
            
            if not (lat_ok and lng_ok):
                out_of_bounds.append({
                    'name': hotel['사업체명'],
                    'district': district,
                    'address': hotel['상세주소'],
                    'coords': (lat, lng),
                    'expected_lat': bounds['lat'],
                    'expected_lng': bounds['lng']
                })
    
    print(f"  범위 벗어난 호텔: {len(out_of_bounds)}개")
    if out_of_bounds:
        print(f"\n  범위 벗어난 호텔 상세 (상위 10개):")
        for item in out_of_bounds[:10]:
            print(f"    {item['name']} ({item['district']})")
            print(f"      주소: {item['address']}")
            print(f"      현재 좌표: ({item['coords'][0]:.6f}, {item['coords'][1]:.6f})")
            print(f"      예상 범위: 위도 {item['expected_lat']}, 경도 {item['expected_lng']}")
    
    # 3. 통계 정보
    print(f"\n[3] 좌표 품질 통계")
    total = len(hotels)
    unique_coords = len(coord_counts)
    duplicate_rate = len(duplicates) / total * 100
    out_of_bounds_rate = len(out_of_bounds) / total * 100
    
    print(f"  전체 호텔 수: {total}")
    print(f"  고유 좌표 수: {unique_coords} ({unique_coords/total*100:.1f}%)")
    print(f"  중복률: {duplicate_rate:.1f}%")
    print(f"  범위 이탈률: {out_of_bounds_rate:.1f}%")
    
    # 4. 품질 등급
    quality_score = 100 - duplicate_rate - out_of_bounds_rate
    print(f"\n[4] 좌표 품질 점수: {quality_score:.1f}/100")
    
    if quality_score >= 90:
        grade = "A (우수)"
    elif quality_score >= 80:
        grade = "B (양호)"
    elif quality_score >= 70:
        grade = "C (보통)"
    else:
        grade = "D (개선 필요)"
    
    print(f"  등급: {grade}")
    
    # 5. 개선 제안
    print(f"\n[5] 개선 제안")
    if len(duplicates) > 10:
        print(f"  ⚠️  중복 좌표가 많습니다 ({len(duplicates)}개)")
        print(f"     → 주소 기반 재지오코딩 권장")
    if len(out_of_bounds) > 20:
        print(f"  ⚠️  범위 벗어난 좌표가 많습니다 ({len(out_of_bounds)}개)")
        print(f"     → 해당 호텔 좌표 재확인 필요")
    
    if quality_score >= 90:
        print(f"  ✅ 좌표 품질이 우수합니다!")
    
    print(f"\n" + "=" * 80)
    
    return {
        'total': total,
        'unique': unique_coords,
        'duplicates': len(duplicates),
        'out_of_bounds': len(out_of_bounds),
        'quality_score': quality_score
    }

if __name__ == "__main__":
    result = verify_coordinates()
