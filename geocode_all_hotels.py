import json
import pandas as pd
import numpy as np
import time
import requests
import sys

def geocode_with_nominatim(address):
    """Nominatim을 사용하여 주소를 좌표로 변환"""
    try:
        search_addresses = [
            address,
            address.replace('서울특별시 ', '서울 '),
        ]
        
        for search_addr in search_addresses:
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': search_addr,
                'format': 'json',
                'limit': 1,
                'countrycodes': 'kr'
            }
            headers = {'User-Agent': 'HotelCarbonMonitoring/1.0'}
            
            response = requests.get(url, params=params, headers=headers, timeout=5)
            if response.status_code == 200:
                results = response.json()
                if results and 'Seoul' in results[0].get('display_name', ''):
                    return {
                        'lat': float(results[0]['lat']),
                        'lng': float(results[0]['lon']),
                        'found': True
                    }
        return None
    except:
        return None

# 서울 구별 중심 좌표
district_coords = {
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

# 엑셀 데이터 로드
df = pd.read_excel('hotel_energy_data.xlsx')
df = df.replace([np.nan, np.inf, -np.inf], None)

batch_size = int(sys.argv[1]) if len(sys.argv) > 1 else 290
start_idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0

print(f"배치 {start_idx+1}~{min(start_idx+batch_size, len(df))} 처리 중...")

hotels = []
success = 0

for idx in range(start_idx, min(start_idx + batch_size, len(df))):
    row = df.iloc[idx]
    hotel = row.to_dict()
    
    # 주소 생성
    sido = row['SIDO_NM'] or '서울특별시'
    sigungu = row['SIGUNGU_NM'] or ''
    bjdong = row['BJDONG_NM'] or ''
    bun = str(int(row['BUN'])) if row['BUN'] else ''
    ji = str(int(row['JI'])) if row['JI'] and not pd.isna(row['JI']) else ''
    address_num = f"{bun}-{ji}" if ji else bun
    full_address = f"{sido} {sigungu} {bjdong} {address_num}".strip()
    hotel['상세주소'] = full_address
    
    # 지오코딩
    coords = geocode_with_nominatim(full_address)
    
    if coords:
        hotel['lat'] = coords['lat']
        hotel['lng'] = coords['lng']
        success += 1
        print(f"[{idx+1}] ✅ {row['사업체명']}")
    else:
        # 백업
        import random
        if sigungu in district_coords:
            base_lat, base_lng = district_coords[sigungu]
            hotel['lat'] = round(base_lat + random.uniform(-0.015, 0.015), 6)
            hotel['lng'] = round(base_lng + random.uniform(-0.015, 0.015), 6)
        else:
            hotel['lat'], hotel['lng'] = 37.5665, 126.9780
        print(f"[{idx+1}] ⚠️  {row['사업체명']}")
    
    hotels.append(hotel)
    time.sleep(0.5)

# 저장
with open(f'data/hotels_batch_{start_idx}.json', 'w', encoding='utf-8') as f:
    json.dump(hotels, f, ensure_ascii=False, indent=2)

print(f"\n완료: {success}/{len(hotels)} 성공")
