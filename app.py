import streamlit as st
import requests
import pandas as pd
from streamlit_js_eval import get_geolocation
from urllib.parse import quote

# 1. 설정 및 API 키 가져오기
st.set_page_config(page_title="구름이의 감성 날씨 일기", page_icon="☁️", layout="centered")
API_KEY = st.secrets["WEATHER_API_KEY"]

# 2. 날씨 데이터를 가져오는 함수 (에러 방지 로직 강화)
def get_weather(query):
    try:
        encoded_query = quote(query) # 한글 도시명 안전하게 변환
        url = f"http://api.weatherapi.com/v1/forecast.json?key={API_KEY}&q={encoded_query}&days=1&aqi=yes&lang=ko"
        response = requests.get(url)
        data = response.json()
        
        # API에서 'error'라는 키를 보냈거나 'current'가 없으면 실패로 처리
        if "error" in data or "current" not in data:
            return None
        return data
    except:
        return None

# 3. 사이드바 및 위치 입력
st.title("🌈 구름이의 감성 날씨 일기")
st.write("도시 이름을 입력하거나 GPS 버튼을 눌러주세요!")

if 'city_query' not in st.session_state:
    st.session_state.city_query = "Seoul"

col1, col2 = st.columns([1, 2])

with col1:
    if st.button("📍 내 위치(GPS)"):
        location = get_geolocation()
        if location:
            lat = location['coords']['latitude']
            lon = location['coords']['longitude']
            st.session_state.city_query = f"{lat},{lon}"
            st.rerun()

with col2:
    user_input = st.text_input("도시 이름 (예: 서울, 제주, London)", placeholder="입력 후 엔터!")
    if user_input:
        st.session_state.city_query = user_input

# 4. 데이터 가져오기 및 에러 체크
data = get_weather(st.session_state.city_query)

if data is None:
    st.error("⚠️ 도시를 찾을 수 없습니다! 이름을 정확히 입력했는지 확인해주세요.")
    st.info("💡 팁: '서울' 또는 'Seoul'처럼 입력해보세요.")
else:
    # --- 데이터 추출 ---
    curr = data['current']
    forecast = data['forecast']['forecastday'][0]
    temp = curr['temp_c']
    condition = curr['condition']['text']
    aqi_index = curr['air_quality']['us-epa-index']
    
    # --- 배경 및 폰트 설정 ---
    if temp >= 20:
        bg_color, font_style = "#FFF9E3", "font-family: 'Nanum Gothic', sans-serif; border-radius: 30px;"
    else:
        bg_color, font_style = "#E3F2FD", "font-family: 'Nanum Myeongjo', serif; border-radius: 5px;"

    # --- 미세먼지 이모지 ---
    aqi_info = {
        1: ("😊", "좋음", "#28a745"), 2: ("🙂", "보통", "#ffc107"),
        3: ("😷", "민감군 주의", "#fd7e14"), 4: ("😷", "나쁨", "#dc3545"),
        5: ("🤢", "매우 나쁨", "#6f42c1"), 6: ("💀", "위험", "#000000")
    }
    emoji, status, color = aqi_info.get(aqi_index, ("🤔", "정보없음", "#888"))

    # --- 메인 카드 디자인 ---
    st.markdown(f"""
        <div style="background-color: {bg_color}; padding: 40px; {font_style} border: 2px solid #ddd; text-align: center; box-shadow: 10px 10px 0px #ccc;">
            <h1 style="font-size: 80px; margin: 0;">{"☀️" if "맑음" in condition else "☁️" if "구름" in condition else "☔" if "비" in condition else "☃️"}</h1>
            <h2 style="margin: 10px 0;">{condition}</h2>
            <h1 style="font-size: 60px; color: #ff4b4b;">{temp}°C</h1>
            <p style="font-size: 20px;"><b>{data['location']['name']}</b></p>
            <hr>
            <h2 style="font-size: 50px; margin: 0;">{emoji}</h2>
            <p style="color: {color}; font-size: 22px; font-weight: bold;">미세먼지: {status}</p>
        </div>
    """, unsafe_allow_html=True)

    # --- 독창적인 한마디 ---
    st.write("")
    if aqi_index >= 3:
        st.warning(f"💡 구름이의 조언: 공기가 탁해요! 외출할 땐 꼭 **마스크** 챙기기!")
    elif temp >= 28:
        st.error(f"💡 구름이의 조언: 으아, 너무 더워요! 시원한 **아이스크림** 어때요? 🍦")
    else:
        st.success(f"💡 구름이의 조언: 날씨가 좋네요! 가벼운 산책을 추천해요! 🌿")

    # --- 상세 정보 ---
    cols = st.columns(3)
    cols[0].metric("습도", f"{curr['humidity']}%")
    cols[1].metric("체감", f"{curr['feelslike_c']}°C")
    cols[2].metric("자외선", f"{curr['uv']}")