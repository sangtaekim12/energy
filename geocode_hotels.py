import json
import requests
import time

# Kakao REST API 키 (공개 키 - 실제 운영 시 환경변수로 관리)
# 사용자가 자신의 키로 교체해야 합니다
KAKAO_API_KEY = "YOUR_KAKAO_REST_API_KEY"

def geocode_address(address):
    """주소를 좌표로 변환"""
    url = "https://dapi.kakao.com/v2/local/search/address.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    params = {"query": address}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            result = response.json()
            if result['documents']:
                return {
                    'lat': float(result['documents'][0]['y']),
                    'lng': float(result['documents'][0]['x'])
                }
    except Exception as e:
        print(f"Error geocoding {address}: {e}")
    
    return None

def process_hotels():
    """호텔 데이터에 좌표 추가"""
    with open('data/hotel_data.json', 'r', encoding='utf-8') as f:
        hotels = json.load(f)
    
    print(f"총 {len(hotels)}개 호텔 처리 중...")
    
    for i, hotel in enumerate(hotels):
        address = hotel.get('상세주소', '')
        
        # 이미 좌표가 있으면 스킵
        if 'lat' in hotel and 'lng' in hotel:
            continue
        
        # 주소로 좌표 찾기
        if address:
            coords = geocode_address(address)
            if coords:
                hotel['lat'] = coords['lat']
                hotel['lng'] = coords['lng']
                print(f"[{i+1}/{len(hotels)}] {hotel.get('사업체명', 'Unknown')}: {coords}")
            else:
                # 좌표를 찾지 못한 경우 기본값 (서울시청)
                hotel['lat'] = 37.5665
                hotel['lng'] = 126.9780
                print(f"[{i+1}/{len(hotels)}] {hotel.get('사업체명', 'Unknown')}: 기본 좌표 사용")
        
        # API 요청 제한 고려 (초당 10개)
        if i % 10 == 9:
            time.sleep(1)
    
    # 결과 저장
    with open('data/hotel_data_with_coords.json', 'w', encoding='utf-8') as f:
        json.dump(hotels, f, ensure_ascii=False, indent=2)
    
    print("\n좌표 추가 완료! data/hotel_data_with_coords.json 파일 생성됨")

if __name__ == "__main__":
    # Kakao API 키가 설정되지 않은 경우 샘플 좌표 사용
    if KAKAO_API_KEY == "YOUR_KAKAO_REST_API_KEY":
        print("⚠️  Kakao API 키가 설정되지 않았습니다.")
        print("샘플 좌표로 데이터를 생성합니다...")
        
        # 샘플 좌표 생성 (서울시 주요 지역에 분산)
        with open('data/hotel_data.json', 'r', encoding='utf-8') as f:
            hotels = json.load(f)
        
        base_coords = [
            (37.5665, 126.9780),  # 서울시청
            (37.5172, 127.0473),  # 강남
            (37.5114, 127.0590),  # 삼성
            (37.5219, 127.0411),  # 역삼
            (37.5326, 126.9910),  # 용산
            (37.5547, 126.9707),  # 명동
            (37.5703, 126.9770),  # 종로
            (37.5838, 127.0011),  # 동대문
        ]
        
        for i, hotel in enumerate(hotels):
            base = base_coords[i % len(base_coords)]
            # 약간의 랜덤성 추가 (±0.01도)
            import random
            hotel['lat'] = base[0] + random.uniform(-0.01, 0.01)
            hotel['lng'] = base[1] + random.uniform(-0.01, 0.01)
        
        with open('data/hotel_data_with_coords.json', 'w', encoding='utf-8') as f:
            json.dump(hotels, f, ensure_ascii=False, indent=2)
        
        print(f"✅ {len(hotels)}개 호텔에 샘플 좌표 추가 완료!")
    else:
        process_hotels()
