import streamlit as st
import requests
import base64
from gtts import gTTS
import io
import urllib.parse
import re

# GPS લાઈવ લોકેશન માટે લાઈબ્રેરી ચેક (જો ઇન્સ્ટોલ ન હોય તો એપ ક્રેશ નહીં થાય)
try:
    from streamlit_geolocation import streamlit_geolocation
    HAS_GEOLOCATION = True
except ImportError:
    HAS_GEOLOCATION = False

# --- પેજ સેટિંગ ---
st.set_page_config(page_title="AI કૃષિ કવચ", page_icon="🛡️", layout="centered", initial_sidebar_state="collapsed")

# --- પ્રીમિયમ CSS ---
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.stApp { background-color: #f4f7f6; }
.app-header { background: linear-gradient(135deg, #1b5e20, #2e7d32); padding: 20px; border-radius: 0 0 25px 25px; text-align: center; color: white; box-shadow: 0 4px 15px rgba(27, 94, 32, 0.4); margin-top: -60px; margin-bottom: 20px; }
.app-header h1 { font-size: clamp(26px, 6vw, 36px); font-weight: 900; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); color: white;}
.app-header p { font-size: clamp(14px, 3vw, 16px); margin: 5px 0 0 0; opacity: 0.9; }
.info-card { background: #ffffff; padding: 20px; border-radius: 15px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); margin-bottom: 25px; border-top: 5px solid #ff9800; text-align: center; }
.info-title { color: #1b5e20; font-size: clamp(20px, 4vw, 24px); font-weight: 900; margin-bottom: 5px; }
.info-highlight { color: #e65100; font-size: clamp(15px, 3.5vw, 18px); font-weight: 800; margin: 8px 0; }
.info-text { font-size: clamp(14px, 3vw, 16px); color: #424242; margin-bottom: 5px; line-height: 1.5; }
.info-date-venue { color: #d32f2f; font-weight: 900; font-size: clamp(15px, 3vw, 17px); margin-bottom: 10px; background-color: #ffebee; padding: 6px 12px; border-radius: 8px; display: inline-block; }
.custom-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #4caf50; }
.booster-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #ef6c00; }
.npk-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #00897b; }
.section-title { color: #1b5e20; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 15px; border-bottom: 2px dashed #c8e6c9; padding-bottom: 10px; }
.booster-title { color: #e65100; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #ffe0b2; padding-bottom: 10px; }
.npk-title { color: #00695c; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #b2dfdb; padding-bottom: 10px; }
div.stButton > button:first-child { background: linear-gradient(90deg, #43a047, #2e7d32); color: white; border-radius: 50px; font-size: clamp(16px, 4vw, 20px); font-weight: bold; padding: 12px 20px; border: none; box-shadow: 0 6px 15px rgba(46, 125, 50, 0.4); transition: 0.3s; width: 100%; }
div.stButton > button:first-child:hover { transform: scale(1.02); }
.action-container { display: flex; flex-wrap: wrap; gap: 12px; justify-content: center; margin-top: 15px; }
.action-btn { padding: 12px 15px; border-radius: 12px; text-decoration: none !important; font-weight: bold; font-size: clamp(14px, 3vw, 16px); flex: 1 1 200px; text-align: center; color: white !important; box-shadow: 0 4px 10px rgba(0,0,0,0.15); transition: 0.3s; }
.action-btn:hover { opacity: 0.92; transform: translateY(-2px); }
.btn-wa { background: linear-gradient(135deg, #25D366, #128C7E); }
.btn-yt { background: linear-gradient(135deg, #FF0000, #b71c1c); }
.btn-map { background: linear-gradient(135deg, #4285F4, #0d47a1); }
.btn-call { background: linear-gradient(135deg, #9C27B0, #6A1B9A); }
.btn-pm { background: linear-gradient(135deg, #f39c12, #d35400); }
.scanner-container { position: relative; display: inline-block; overflow: hidden; width: 100%; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); border: 3px solid #4caf50; }
.scanner-img { width: 100%; display: block; border-radius: 15px; }
.scanner-line { position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #39ff14; box-shadow: 0 0 10px #39ff14, 0 0 20px #39ff14, 0 0 30px #39ff14; animation: scan 1.5s infinite linear; }
@keyframes scan { 0% { top: 0%; opacity: 0; } 10% { opacity: 1; } 90% { opacity: 1; } 100% { top: 100%; opacity: 0; } }
.wa-note { text-align: center; font-size: 12px; color: #d32f2f; margin-top: 5px; font-weight: bold; }
.soil-prompt-box { background: #f1f8e9; border-left: 5px solid #2e7d32; padding: 15px; border-radius: 12px; margin-top: 18px; }
.npk-box { background: #e0f2f1; border-left: 5px solid #00695c; padding: 15px; border-radius: 12px; margin-top: 12px; line-height: 1.6; color: #1b262c; }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
st.markdown("""
<div class="app-header">
    <h1>🛡️ AI કૃષિ કવચ</h1>
    <p>પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક</p>
</div>
""", unsafe_allow_html=True)

# --- વિજ્ઞાન મેળાની વિગતો (જિલ્લા કક્ષા - સ્થળ: કઠલાલ, તારીખ વિના) ---
st.markdown("""
<div class="info-card">
    <div class="info-title">શ્રી ચિત્રાસર પ્રાથમિક શાળા</div>
    <div class="info-text">મુ. ચિત્રાસર, તા. ખેડા, જી. ખેડા</div>
    <div class="info-highlight">જિલ્લા કક્ષાનું વિજ્ઞાન, ગણિત અને પર્યાવરણ પ્રદર્શન : ૨૦૨૬-૨૭</div>
    <div class="info-date-venue">📍 સ્થળ: કઠલાલ</div>
    <hr style='border: 1px dashed #e0e0e0; margin: 15px 0;'>
    <div class="info-text"><b>મુખ્ય વિષય:</b> ટકાઉ અને વિકસિત ભારત માટે વિજ્ઞાન, ટેકનોલોજી અને ઈનોવેશન</div>
    <div style="display: flex; justify-content: space-around; flex-wrap: wrap; text-align: left; background: #f9fbe7; padding: 15px; border-radius: 10px; margin-top:15px;">
        <div style="margin-bottom: 10px;"><b>👨‍🎓 બાળ વૈજ્ઞાનિકો:</b><br>૧. મેઘાબેન દશરથભાઈ સોઢાપરમાર<br>૨. ડિમ્પલબેન કાનજીભાઈ ઠાકોર</div>
        <div><b>👨‍🏫 માર્ગદર્શક શિક્ષક:</b><br>ચેયુષભાઈ એન પટેલ</div>
    </div>
</div>
""", unsafe_allow_html=True)

try:
    API_KEY = st.secrets["OPENAI_API_KEY"]
except:
    st.error("⚠️ API Key મળતી નથી! કૃપા કરીને Streamlit ના સિક્યોરિટી સેટિંગમાં 'OPENAI_API_KEY' ઉમેરો.")
    st.stop()

# 🌟 સુધારેલી લાઈવ લોકેશન સિસ્ટમ (GPS + ઇન્ડિયા ફિલ્ટર) 🌟
def get_location_from_coords(lat, lon):
    """GPS ના અક્ષાંશ-રેખાંશ (lat, lon) પરથી ગામ/શહેરનું સાચું નામ મેળવે છે."""
    try:
        res = requests.get(
            f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=en",
            timeout=4
        ).json()
        city = res.get("city") or res.get("locality") or ""
        state = res.get("principalSubdivision") or ""
        if city and state:
            return f"{city}, {state}"
        elif city:
            return city
    except:
        pass

    try:
        res = requests.get(
            f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json",
            headers={"User-Agent": "AI-Krushi-Kavach-ScienceFair/1.0"},
            timeout=4
        ).json()
        addr = res.get("address", {})
        place = addr.get("village") or addr.get("town") or addr.get("city") or addr.get("county") or ""
        state = addr.get("state") or ""
        if place and state:
            return f"{place}, {state}"
    except:
        pass
    return f"{lat:.4f}, {lon:.4f}"

def get_auto_location():
    """ફક્ત ભારતનું IP હોય તો જ સ્વીકારશે, નહીંતર અમેરિકા/ડલ્લાસના બદલે Kheda, Gujarat સેટ કરશે."""
    try:
        res = requests.get('https://ipapi.co/json/', timeout=3).json()
        if res.get('country_code') == 'IN' and res.get('city'):
            return f"{res['city']}, {res['region']}"
    except:
        pass
    try:
        res = requests.get('http://ip-api.com/json/', timeout=3).json()
        if res.get('status') == 'success' and res.get('countryCode') == 'IN':
            return f"{res.get('city')}, {res.get('regionName')}"
    except:
        pass
    return "Kheda, Gujarat"

def resolve_coords_and_weather(location_text, lat=None, lon=None):
    """Open-Meteo પરથી વરસાદની શક્યતા, હવાનો ભેજ (Humidity) અને સેટેલાઇટ Soil Moisture મેળવે છે."""
    cache_key = f"{location_text}_{lat}_{lon}"
    if st.session_state.get("weather_cache_key") == cache_key and st.session_state.get("weather_cache_data"):
        return st.session_state["weather_cache_data"]

    result_data = {
        "lat": lat,
        "lon": lon,
        "today_rain": None,
        "max_rain": None,
        "humidity": None,
        "temp": None,
        "wind": None,
        "sat_soil_pct": None,
        "summary": "લોકેશનની ચોક્કસ હવામાન માહિતી હાલ ઉપલબ્ધ નથી."
    }

    try:
        if lat is None or lon is None:
            geo_res = requests.get(
                f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(location_text)}&count=1",
                timeout=5
            ).json()
            if "results" in geo_res and len(geo_res["results"]) > 0:
                lat = geo_res["results"][0]["latitude"]
                lon = geo_res["results"][0]["longitude"]

        if lat is not None and lon is not None:
            w_res = requests.get(
                f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                f"&current=relative_humidity_2m,temperature_2m,wind_speed_10m"
                f"&hourly=soil_moisture_0_to_1cm"
                f"&daily=precipitation_probability_max&timezone=auto&forecast_days=3",
                timeout=6
            ).json()

            today_rain = w_res.get("daily", {}).get("precipitation_probability_max", [0, 0, 0])[0]
            tomorrow_rain = w_res.get("daily", {}).get("precipitation_probability_max", [0, 0, 0])[1]
            day_after_rain = w_res.get("daily", {}).get("precipitation_probability_max", [0, 0, 0])[2]
            max_rain = max(today_rain, tomorrow_rain, day_after_rain)

            curr = w_res.get("current", {})
            curr_humidity = curr.get("relative_humidity_2m")
            curr_temp = curr.get("temperature_2m")
            curr_wind = curr.get("wind_speed_10m")

            soil_list = w_res.get("hourly", {}).get("soil_moisture_0_to_1cm", [])
            sat_soil_pct = None
            if soil_list:
                valid_soil = [x for x in soil_list[:6] if x is not None]
                if valid_soil:
                    avg_m3 = sum(valid_soil) / len(valid_soil)
                    sat_soil_pct = round(min(max(avg_m3 * 100 * 1.8, 5.0), 95.0), 1)

            humidity_str = f"{curr_humidity}%" if curr_humidity is not None else "ઉપલબ્ધ નથી"
            temp_str = f"{curr_temp}°C" if curr_temp is not None else "N/A"
            wind_str = f"{curr_wind} km/h" if curr_wind is not None else "N/A"

            summary = (
                f"આજે વરસાદની શક્યતા {today_rain}% (આવતીકાલે {tomorrow_rain}%, 3 દિવસમાં મહત્તમ {max_rain}%), "
                f"હાલ હવાનો ભેજ {humidity_str}, તાપમાન {temp_str} અને પવન {wind_str} છે."
            )
            result_data = {
                "lat": lat,
                "lon": lon,
                "today_rain": today_rain,
                "max_rain": max_rain,
                "humidity": curr_humidity,
                "temp": curr_temp,
                "wind": curr_wind,
                "sat_soil_pct": sat_soil_pct,
                "summary": summary
            }
    except Exception:
        pass

    st.session_state["weather_cache_key"] = cache_key
    st.session_state["weather_cache_data"] = result_data
    return result_data

# 🧪 પાક મુજબ NPK માંથી કયું તત્વ વધુ જરૂરી રહે છે તેની પ્રાથમિક માર્ગદર્શિકા (કોઈ API કોલ વગર)
CROP_NPK_PRIORITY = {
    "મગફળી (Groundnut)": ("ફોસ્ફરસ (P) અને કેલ્શિયમ/પોટાશ (K)", "મૂળ, ફૂલ-ખંખર અને ડોડવા/શિંગના વિકાસ માટે ફોસ્ફરસ (P) અને પોટાશ (K) ની ભૂમિકા વધુ મહત્વની રહે છે; શરૂઆતની વૃદ્ધિ માટે હળવો નાઈટ્રોજન (N) પૂરતો રહે છે."),
    "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "કઠોળ પાકમાં મૂળની ગાંઠો (Rhizobium) વાતાવરણનો નાઈટ્રોજન સ્થિર કરવામાં મદદ કરે છે; તેથી ફૂલ-શિંગ બનવા અને દાણા ભરાવા માટે ફોસ્ફરસ (P) અને પોટાશ (K) પર વધુ ધ્યાન રાખવું યોગ્ય રહે છે."),
    "ઘઉં (Wheat)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "લીલાશ, ફૂટ/વૃદ્ધિ માટે નાઈટ્રોજન (N) અને દાણા ભરાવા/દાંડીની મજબૂતી માટે પોટાશ (K) તથા મૂળ માટે ફોસ્ફરસ (P) જરૂરી રહે છે."),
    "કપાસ (Cotton)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "શાખા/વૃદ્ધિ માટે નાઈટ્રોજન (N) અને જીંડવા/ફૂલ ખરતું અટકાવવા તથા ગુણવત્તા માટે પોટાશ (K) ખૂબ મહત્વનો રહે છે."),
    "ડાંગર (Paddy)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "કંટી/ફૂટ અને લીલાશ માટે નાઈટ્રોજન (N) તથા દાણાના ભરાવા અને રોગ-પ્રતિકાર માટે પોટાશ (K) વધુ અગત્યના રહે છે."),
    "મકાઈ (Maize)": ("નાઈટ્રોજન (N) અને ફોસ્ફરસ (P)", "ઝડપી વૃદ્ધિ અને કંટીના વિકાસ માટે નાઈટ્રોજન (N) અને ફોસ્ફરસ (P) ની જરૂરિયાત વધુ રહે છે."),
    "બાજરી (Millet)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "વૃદ્ધિ અને ડુંડા/દાણા ભરાવા માટે નાઈટ્રોજન (N) તથા ભેજ/તણાવ સામે ટકી રહેવા પોટાશ (K) ઉપયોગી રહે છે."),
    "સોયાબીન (Soybean)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "શિંગ બનવા અને દાણા ભરાવા માટે ફોસ્ફરસ (P) અને પોટાશ (K) મહત્વના રહે છે."),
    "એરંડા (Castor)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "માળ/શાખા વિકાસ અને બીજના તેલ/ભરાવા માટે નાઈટ્રોજન (N) અને પોટાશ (K) પર ધ્યાન આપવું યોગ્ય રહે છે."),
    "શાકભાજી — ટામેટા / મરચાં / રીંગણ / ભીંડા / દૂધી-કારેલા": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "સતત ફૂલ-ફળ બેસવા અને ગુણવત્તા માટે નાઈટ્રોજન (N) અને પોટાશ (K) તથા મૂળ માટે ફોસ્ફરસ (P) સંતુલિત રીતે જરૂરી રહે છે."),
    "અન્ય પાક / બાગાયત": ("નાઈટ્રોજન (N), ફોસ્ફરસ (P) અને પોટાશ (K)", "પાકના તબક્કા મુજબ વૃદ્ધિ માટે N, મૂળ/ફૂલ માટે P અને ફળ/દાણા/મજબૂતી માટે K જરૂરી રહે છે.")
}

def build_symptom_npk_advice(crop_name, symptom_choice):
    """લક્ષણો અને પસંદ કરેલા પાક પરથી NPK ઊણપનો ખ્યાલ અને પ્રાકૃતિક ઉપાયો આપે છે (Zero API Cost)."""
    top_elem, crop_note = CROP_NPK_PRIORITY.get(
        crop_name,
        ("નાઈટ્રોજન (N), ફોસ્ફરસ (P) અને પોટાશ (K)", "પાકના તબક્કા મુજબ સંતુલિત પોષણ જરૂરી રહે છે.")
    )

    if "નાઈટ્રોજન" in symptom_choice or "પીળાશ" in symptom_choice or "ધીમી" in symptom_choice:
        def_title = "નાઈટ્રોજન (N) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "જૂના પાંદડામાં પીળાશ, છોડની વૃદ્ધિ ધીમી પડવી કે ઝાંખી લીલાશ એ સામાન્ય રીતે **નાઈટ્રોજન (N)** ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **જીવામૃત (દ્રાવણ / પિયત અથવા છંટકાવ):** ૧૫ લિટર પંપમાં ૧ થી ૧.૫ લિટર ગાળેલું જીવામૃત (૧ વીઘા = ૨૪ ગુંઠા માટે ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩ થી ૪.૫ લિટર જીવામૃત).\n"
            "2. **પંચગવ્ય / ગૌમૂત્ર આધારિત ટોનિક:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી પંચગવ્ય અથવા ૫૦૦ મિલી ગાળેલું ગૌમૂત્ર (૧ વીઘા માટે ૩ પંપ મુજબ કુલ માપ).\n"
            "3. **કઠોળ આંતરપાક / સેન્દ્રિય ખાતર:** જમીનમાં સેન્દ્રિય તત્વ વધારવા સારું કોહવાયેલું છાણિયું ખાતર કે લીલો પડવાશ અપનાવો."
        )
    elif "ફોસ્ફરસ" in symptom_choice or "મૂળ" in symptom_choice or "ફૂલ" in symptom_choice or "શિંગ" in symptom_choice:
        def_title = "ફોસ્ફરસ (P) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "નબળો મૂળ વિકાસ, ઠીંગણો છોડ, જાંબલી/ઘેરી ઝાંય કે ફૂલ/શિંગ/ખંખર બનવામાં વિલંબ એ **ફોસ્ફરસ (P)** ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **PSB (સ્ફુરદ્રાવક જીવાણુ) + સારું કમ્પોસ્ટ/ઘનજીવામૃત:** જમીનમાં બંધાયેલા ફોસ્ફરસને છોડને ઉપલબ્ધ કરાવવા PSB કલ્ચર અને સારી રીતે કોહવાયેલું સેન્દ્રિય ખાતર આપો.\n"
            "2. **જીવામૃત + છાણિયું ખાતર:** ૧૫ લિટર પંપમાં ૧ લિટર જીવામૃત (૧ વીઘા = ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩ લિટર જીવામૃત) અને મૂળ પાસે ભેજ જાળવો."
        )
    elif "પોટાશ" in symptom_choice or "ભરાવો" in symptom_choice or "નબળી દાંડી" in symptom_choice:
        def_title = "પોટાશ (K) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "દાણા/કંટી/ડોડવા/શિંગ/ફળના ભરાવામાં ઘટાડો, દાંડી નબળી પડવી કે રોગ સામે પ્રતિકાર ઘટવો એ **પોટાશ (K)** ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **શુદ્ધ લાકડાની / વનસ્પતિની રાખ (Wood/Plant Ash — યોગ્ય માપમાં):** પોટાશના પ્રાકૃતિક સ્ત્રોત તરીકે નિયંત્રિત માત્રામાં વાપરો (ક્ષારીય/ભારે જમીનમાં વધુ પડતી રાખ ટાળવી).\n"
            "2. **પ્રાકૃતિક બાયો-પોટાશ ટોનિક / પંચગવ્ય:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી પંચગવ્ય અથવા વનસ્પતિ આધારિત ફર્મેન્ટેડ ટોનિક (૧ વીઘા = ૩ પંપ = ૪૫ લિટર પાણી મુજબ)."
        )
    else:
        def_title = "N, P, K સંતુલન અને પ્રાથમિક લક્ષણ ખ્યાલ"
        def_reason = "પસંદ કરેલા લક્ષણો મુજબ શરૂઆતમાં **N (વૃદ્ધિ), P (મૂળ/ફૂલ) અને K (ભરાવો/મજબૂતી)** ત્રણેયનો લક્ષણ-આધારિત તાળમેળ તપાસવો યોગ્ય રહે છે."
        remedies = (
            "1. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧ લિટર જીવામૃત (૧ વીઘા = ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩ લિટર).\n"
            "2. **પંચગવ્ય:** ૧૫ લિટર પંપમાં ૨૫૦ મિલી પંચગવ્ય (૧ વીઘા = ૩ પંપ મુજબ કુલ ૭૫૦ મિલી).\n"
            "3. **PSB / સેન્દ્રિય ખાતર:** મૂળ અને ભરાવાના તબક્કા માટે સેન્દ્રિય ખાતર અને PSB નો ઉપયોગ કરો."
        )

    return (
        f"**પાક:** {crop_name}\n\n"
        f"**આ પાકમાં સામાન્ય રીતે કયું તત્વ વધુ જરૂરી રહે છે?** **{top_elem}** — {crop_note}\n\n"
        f"**{def_title}:** {def_reason}\n\n"
        f"**પ્રાકૃતિક ઉપાયો (૧૫ લિટર પંપ અને ૧ વીઘા = ૨૪ ગુંઠા મુજબ):**\n{remedies}\n\n"
        f"*નોંધ: આ લક્ષણો પરથી ઝડપી પ્રાથમિક ખ્યાલ છે; ચોક્કસ માટી પરીક્ષણ માટે નજીકના કૃષિ કેન્દ્ર/લેબનો સંપર્ક કરવો.*"
    )

if 'live_location' not in st.session_state:
    st.session_state.live_location = get_auto_location()
if 'live_lat' not in st.session_state:
    st.session_state.live_lat = None
if 'live_lon' not in st.session_state:
    st.session_state.live_lon = None
if 'last_gps' not in st.session_state:
    st.session_state.last_gps = None
if 'last_analysis_report' not in st.session_state:
    st.session_state.last_analysis_report = None
if 'last_analysis_weather' not in st.session_state:
    st.session_state.last_analysis_weather = None
if 'last_yt_keywords' not in st.session_state:
    st.session_state.last_yt_keywords = []
if 'last_is_blocked' not in st.session_state:
    st.session_state.last_is_blocked = False
if 'soil_moisture_result' not in st.session_state:
    st.session_state.soil_moisture_result = None
if 'booster_result' not in st.session_state:
    st.session_state.booster_result = None
if 'npk_result' not in st.session_state:
    st.session_state.npk_result = None

# 🌟 ભાષા પસંદગી 🌟
languages = {
    "ગુજરાતી (Gujarati)": "gu", "हिंदी (Hindi)": "hi", "मराठी (Marathi)": "mr", "বাংলা (Bengali)": "bn",
    "తెలుగు (Telugu)": "te", "தமிழ் (Tamil)": "ta", "ಕನ್ನಡ (Kannada)": "kn", "ଓଡ଼ିଆ (Odia)": "or",
    "മലയാളം (Malayalam)": "ml", "ਪੰਜਾਬੀ (Punjabi)": "pa", "English": "en"
}
selected_lang = st.selectbox("તમારી ભાષા પસંદ કરો (Select Language):", list(languages.keys()), label_visibility="collapsed")
target_lang_code = languages[selected_lang]
target_lang_name = selected_lang.split(' ')[0]

how_to_make_phrase_map = {
    "gu": "કેવી રીતે બનાવવું",
    "hi": "कैसे बनाएं",
    "mr": "कसे बनवायचे",
    "bn": "কীভাবে তৈরি করবেন",
    "te": "ఎలా తయారు చేయాలి",
    "ta": "எப்படி செய்வது",
    "kn": "ಹೇಗೆ ತಯಾರಿಸುವುದು",
    "or": "କିପରି ପ୍ରସ୍ତୁତ କରିବେ",
    "ml": "എങ്ങനെ ഉണ്ടാക്കാം",
    "pa": "ਕਿਵੇਂ ਬਣਾਈਏ",
    "en": "how to make"
}
how_to_make_phrase = how_to_make_phrase_map.get(target_lang_code, "how to make")

ui_dict = {
    "gu": {
        "loc": "📍 લાઈવ લોકેશન:", "gps_hint": "📡 સાચું લાઈવ GPS લોકેશન મેળવવા બાજુના બટન પર ક્લિક કરો:",
        "photo": "📸 પાક/છોડનો ફોટો પાડો", "help": "💡 શ્રેષ્ઠ નિદાન માટે: પાંદડા દેખાતા હોય તેવા બીમાર પાંદડાનો અને આખા છોડનો એમ ૨-૩ ફોટા પાડો.",
        "btn_up": "અહીં ક્લિક કરી ફોટો પાડો", "btn_scan": "🚀 વિશ્લેષણ કરો", "scan_msg": "🔍 AI સ્કેન કરી રહ્યું છે...",
        "yt_title": "🎥 સૂચવેલી પ્રાકૃતિક દવા બનાવવાના સીધા YouTube વિડિયો",
        "dash": "🛠️ ખેડૂત/ગાર્ડન હેલ્પલાઇન ડેશબોર્ડ", "wa": "💬 WhatsApp માં શેર કરો",
        "wa_note": "(નોંધ: ફોટો તમારે જાતે એટેચ કરવો પડશે)", "agro": "📍 નજીકનો એગ્રો/નર્સરી સ્ટોર",
        "call": "📞 કિસાન કોલ સેન્ટર", "pm": "🌾 પાક વીમા યોજના", "dl": "📄 રિપોર્ટ સેવ કરો",
        "audio": "🔊 ઓડિયો રિપોર્ટ સાંભળો", "visitors": "👁️ કુલ મુલાકાતીઓ:"
    },
    "hi": {
        "loc": "📍 लाइव लोकेशन:", "gps_hint": "📡 सटीक लाइव GPS लोकेशन के लिए बटन पर क्लिक करें:",
        "photo": "📸 फसल/पौधे की फोटो लें", "help": "💡 सर्वोत्तम निदान के लिए: पत्तों सहित बीमार पत्ते और पूरे पौधे की 2-3 फोटो लें।",
        "btn_up": "फोटो अपलोड करने के लिए क्लिक करें", "btn_scan": "🚀 विश्लेषण करें", "scan_msg": "🔍 AI स्कैन कर रहा है...",
        "yt_title": "🎥 सुझाई गई प्राकृतिक दवा बनाने के सीधे YouTube वीडियो",
        "dash": "🛠️ हेल्पलाइन डैशबोर्ड", "wa": "💬 WhatsApp पर शेयर करें",
        "wa_note": "(नोट: फोटो आपको खुद अटैच करना होगा)", "agro": "📍 नजदीकी एग्रो/नर्सरी स्टोर",
        "call": "📞 किसान कॉल सेंटर", "pm": "🌾 फसल बीमा योजना", "dl": "📄 रिपोर्ट सेव करें",
        "audio": "🔊 ऑडियो रिपोर्ट सुनें", "visitors": "👁️ कुल विज़िटर:"
    },
    "en": {
        "loc": "📍 Live Location:", "gps_hint": "📡 Tap the button to detect your exact live GPS location:",
        "photo": "📸 Take Crop/Plant Photo", "help": "💡 For best diagnosis: Take 2-3 photos showing leaves, affected leaf, and whole plant.",
        "btn_up": "Click here to upload photo", "btn_scan": "🚀 Analyze Plant", "scan_msg": "🔍 AI is scanning...",
        "yt_title": "🎥 Direct YouTube Videos for Recommended Organic Remedies",
        "dash": "🛠️ Action Dashboard", "wa": "💬 Share on WhatsApp",
        "wa_note": "(Note: Attach photo manually in WhatsApp)", "agro": "📍 Find Agro/Nursery Store",
        "call": "📞 Kisan Call Center", "pm": "🌾 Crop Insurance (PMFBY)", "dl": "📄 Save Report",
        "audio": "🔊 Enable Audio Report", "visitors": "👁️ Total Visitors:"
    }
}
ui = ui_dict.get(target_lang_code, ui_dict["en"])

st.markdown("<div class='custom-card'>", unsafe_allow_html=True)

# 📡 લાઈવ GPS બટન સેક્શન
if HAS_GEOLOCATION:
    col_gps_text, col_gps_btn = st.columns([4, 1])
    with col_gps_text:
        st.markdown(f"<p style='margin-top:8px; font-weight:bold; color:#1b5e20;'>{ui['gps_hint']}</p>", unsafe_allow_html=True)
    with col_gps_btn:
        gps_data = streamlit_geolocation()

    if gps_data and gps_data.get("latitude") and gps_data.get("longitude"):
        lat, lon = gps_data["latitude"], gps_data["longitude"]
        if st.session_state.last_gps != (lat, lon):
            st.session_state.last_gps = (lat, lon)
            st.session_state.live_lat = lat
            st.session_state.live_lon = lon
            st.session_state.live_location = get_location_from_coords(lat, lon)

st.success(f"{ui['loc']} **{st.session_state.live_location}**")
manual_loc = st.text_input("જો લોકેશનમાં ભૂલ હોય તો અહીં સુધારો:", value=st.session_state.live_location, label_visibility="collapsed")
if manual_loc != st.session_state.live_location:
    st.session_state.live_location = manual_loc
    st.session_state.live_lat = None
    st.session_state.live_lon = None

voice_enabled = st.toggle(ui['audio'], value=True)

st.markdown(f"""
<div style='margin-top: 15px; padding-top: 15px; border-top: 1px dashed #c8e6c9; text-align: center;'>
    <span style='font-weight: bold; color: #1b5e20; margin-right: 10px;'>{ui['visitors']}</span>
    <img src="https://api.visitorbadge.io/api/visitors?path=ai_krushi_kavach_project_2026&countColor=%232e7d32" alt="Visitor Count" style="vertical-align: middle;">
</div>
""", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# --- ફોટો અપલોડ ---
st.markdown(f"<div class='custom-card'><div class='section-title'>{ui['photo']}</div>", unsafe_allow_html=True)
st.info(ui['help'])
uploaded_files = st.file_uploader(ui['btn_up'], type=["jpg", "jpeg", "png"], accept_multiple_files=True, label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)

# --- પ્રોસેસિંગ (ChatGPT GPT-4o-Mini) ---
if uploaded_files:
    image_preview = st.empty()
    with image_preview.container():
        st.markdown(f"<div class='custom-card'><div class='section-title'>🖼 ({len(uploaded_files)})</div>", unsafe_allow_html=True)
        cols = st.columns(len(uploaded_files))
        for idx, file in enumerate(uploaded_files):
            cols[idx].image(file, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button(ui['btn_scan']):
        image_preview.empty()
        scanner_placeholder = st.empty()
        
        first_file = uploaded_files[0]
        base64_img_preview = base64.b64encode(first_file.getvalue()).decode('utf-8')
        mime_type_preview = "image/jpeg" if first_file.name.endswith(('jpg', 'jpeg')) else "image/png"
        
        scanner_html = f"""
        <div class='custom-card' style='text-align:center;'>
            <div class='section-title'>{ui['scan_msg']}</div>
            <div class="scanner-container" style="max-width: 400px; margin: 0 auto;">
                <img src="data:{mime_type_preview};base64,{base64_img_preview}" class="scanner-img" />
                <div class="scanner-line"></div>
            </div>
        </div>
        """
        scanner_placeholder.markdown(scanner_html, unsafe_allow_html=True)

        weather_pack = resolve_coords_and_weather(
            st.session_state.live_location,
            st.session_state.live_lat,
            st.session_state.live_lon
        )
        weather_details = weather_pack["summary"]

        smart_prompt = f"""
        CRITICAL INSTRUCTION: You are an Expert Agriculture Scientist participating in a District-Level School Science Fair Demonstration (Kathlal).

        STRICT VALIDATION GUARDRAIL (MUST CHECK FIRST BEFORE ANY ANALYSIS):
        Inspect ALL provided images carefully. To perform crop/plant disease & remedy analysis, the image MUST clearly show a living/growing crop or plant WITH LEAVES (પાંદડા અને છોડ સાથે પાંદડા સ્પષ્ટ દેખાવા જ જોઈએ).
        REJECT AND DO NOT ANALYZE (output NO disease diagnosis, NO remedies, NO medicines, and NO [YT_SEARCH:] tag) if the image is ANY of the following:
        1. Bare wood, cut timber/log, tree trunk/stump, or dry leafless stick/twig WITHOUT clear leaves (ખાલી લાકડાનો કે ઠૂંઠાનો ફોટો / પાંદડા વગરનો ભાગ).
        2. Human skin, hand, face, arm, leg, or any part of a human body (સ્કિન / માનવ શરીરનો ફોટો).
        3. A photo of a mobile/computer screen, UI, screenshot, cartoon, toy, document, or completely non-plant object (સ્ક્રીન કે અન્ય કોઈ બિન-ખેતી વસ્તુનો ફોટો).

        If REJECTED by the guardrail above:
        Start the response with `[GUARDRAIL_BLOCKED]` on the first line, followed by a clear, firm, polite notice in {target_lang_name} explaining that analysis is NOT provided for bare wood/stumps without leaves, human skin, screens, or unrelated objects, and instruct the user to upload a clear photo of a crop/plant WITH leaves.

        ONLY IF the image clearly shows a crop/plant WITH leaves:
        Analyze ALL provided images together. Determine if it is a 'Farm Crop' or 'Home/Garden Plant'.
        Provide response STRICTLY and HIGHLY DETAILED in {target_lang_name} language. 
        
        FORMATTING: Use proper Markdown Headings (###) and clean bullet points.
        
        ### ૧. પાક/છોડ અને રોગની સંપૂર્ણ ઓળખ: 
        (Provide accurate name of the crop/plant and exact disease/pest/deficiency. Classify clearly whether it is: Fungal / Bacterial / Viral / Sucking Pest / Chewing Pest / Nutrient Deficiency. Detail the exact symptoms visible on the leaf.)
        
        ### ૨. રોગની અસર, તબક્કો (Stage) અને ચેતવણી (Severity %): 
        (Provide exact percentage of damage. IF initial stage, give STRICT WARNING to treat immediately. If Farm Crop damage >= 80%, advise PMFBY).
        
        ### ૩. હવામાન, ભેજ અને છંટકાવનો શ્રેષ્ઠ સમય ({st.session_state.live_location}):
        ({weather_details}
        Clearly state:
        - વરસાદની શક્યતા (Rain probability) અને હવામાં ભેજ (Humidity %) ની સ્થિતિ.
        - જીવામૃત, નીમાસ્ત્ર, લીંબડાસ્ત્ર, ખાટી છાશ અને હિંગના સ્પ્રે કે અન્ય દવા છાંટવા માટે "હવે છાંટવું યોગ્ય છે કે ટાળવું" અને સૌથી વધુ અસરકારક (Most Effective) સમય કયો રહેશે.)
        
        ### ૪. રોગ મુજબ સચોટ પ્રાકૃતિક/ઓર્ગેનિક ખેતી ઉપાય (છંટકાવની રીત અને ૧ વીઘાના માપ સાથે):
        STRICT SCIENTIFIC MATCHING RULE (DO NOT REPEAT GENERIC REMEDIES FOR EVERY DISEASE):
        Select ONLY 2 to 3 organic remedies that are SCIENTIFICALLY EFFECTIVE specifically for the exact problem identified in Section 1. DO NOT suggest irrelevant remedies just to fill space:
        - If FUNGAL disease (blight, leaf spot, powdery mildew, rust, rot): Choose from ખાટી છાશ (તાંબાના વાસણમાં રાખેલી), સુંઠાસ્ત્ર, ટ્રાઇકોડર્મા વિરિડી (Trichoderma viride), ગૌમૂત્ર + ખાટી છાશ, હિંગ-હળદર-છાશનું દ્રાવણ. (Do NOT recommend Brahmastra/Agniastra for fungus).
        - If SUCKING PESTS (aphids/મોલોમશી, thrips/થ્રિપ્સ, whitefly/સફેદ માખી, jassids/તડતડિયા, mites/પાનકથીરી): Choose from નીમાસ્ત્ર, લીમડાનું તેલ (Neem Oil 1500 ppm), દશપર્ણી અર્ક, ગૌમૂત્ર + છાશ + તમાકુ/મરચાનું દ્રાવણ, પીળા/ભૂરા ચીકણા પિંજરા (Sticky Traps).
        - If CHEWING PESTS / CATERPILLARS / BORERS (ઈયળ, પાંદડા કાપતી જીવાત): Choose from બ્રહ્માસ્ત્ર, અગ્નિઅસ્ત્ર, દશપર્ણી અર્ક, લીંબોળીનો અર્ક (NSKE 5%), બ્યુવેરિયા બાસિયાના (Beauveria bassiana) / Bt પાવડર.
        - If NUTRIENT DEFICIENCY / YELLOWING / WEAK GROWTH (પોષક તત્વોની ઊણપ, પીળાશ, નબળી વૃદ્ધિ): Choose from જીવામૃત (ONLY recommend Jeevamrut when growth/nutrition/immunity/soil health is actually needed!), પંચગવ્ય, ઘનજીવામૃત, ખાટી છાશ + ગોળનું ટોનિક.
        - If VIRAL / BACTERIAL disease (કોકડવા/Leaf Curl, Mosaic, Bacterial Blight): Advise removing severely infected leaves/plants + controlling vector insects (using નીમાસ્ત્ર / લીમડાનું તેલ) + હળદર-હિંગ-ખાટી છાશ કે સ્યુડોમોનાસ (Pseudomonas fluorescens).

        MANDATORY DETAIL FORMAT UNDER EVERY SINGLE REMEDY LISTED IN SECTION 4:
        For EACH remedy you recommend, you MUST write these exact bullet points directly underneath its name:
        - **બનાવવાની રીત અને ૧૫ લિટર પંપનું માપ:** Exact step-by-step preparation and exact quantity to mix in ONE 15-liter spray pump (if it is an indoor/potted home plant, give 1-liter spray bottle measurement instead).
        - **છંટકાવ કેવી રીતે અને ક્યારે કરવો:** Exact practical spraying method (e.g., filter cleanly with cotton cloth so pump nozzle doesn't clog, spray thoroughly on both upper and lower sides of leaves, spray early morning before 9 AM or evening after 4 PM, and exact gap in days before repeating spray).
        - **૧ વીઘા (૨૪ ગુંઠા) માટે કુલ જથ્થો અને પંપની ગણતરી:** For Farm Crop, calculate the EXACT total quantity of this remedy and water needed for 1 Bigha based on the rule "1 Bigha = 3 pumps of 15 liters = 45 liters water" (Example: if 1 pump takes 1 liter remedy, clearly write "૧ વીઘા માટે કુલ ૩ પંપ (૪૫ લિટર પાણી) + કુલ ૩ લિટર દવા જોઈશે"). For Home Plant, state how many plants 1 liter spray covers.
        
        ### ૫. પાન અને છોડની સ્થિતિ પરથી NPK (નાઈટ્રોજન, ફોસ્ફરસ, પોટાશ) ઊણપ ખ્યાલ અને પ્રાકૃતિક ઉપાય:
        (From the visible leaf color/greenness/yellowing/spots/margins and plant vigor in the uploaded photo, estimate any likely deficiency among Nitrogen [N], Phosphorus [P], and Potash [K]. State clearly that visual leaf/plant estimation is a preliminary indicator rather than a lab soil test, and give ONLY 100% NATURAL / ORGANIC options for any suspected N, P, or K deficiency with 15-liter pump and 1 Bigha = 3 pumps = 45 liters water measurements).

        ### ૬. રાસાયણિક દવા (વૈકલ્પિક - ૨ થી ૩ વિકલ્પો અને ખર્ચની બચતની સરખામણી):
        (Provide 2 to 3 DIFFERENT disease-specific chemical options (molecules/brands) for this exact disease. 
        CRITICAL: Compare their estimated market prices. Explain how choosing a generic/cheaper alternative with the SAME technical content SAVES money compared to expensive branded medicines. Provide exact dosage per 15-Liters for all options).
        
        ### ૭. દવાની ગણતરી અને સાવચેતી (ખેડૂતનું દેશી માપ): 
        (CRITICAL: IF it is a 'Farm Crop', strictly state that for "1 Bigha (૧ વીઘા = ૨૪ ગુંઠા) land, 3 pumps of 15-liters (કુલ ૪૫ લિટર પાણી) are required". Explain essential safety precautions like mask, gloves, spraying in wind direction, and washing hands.)
        
        STRICT YOUTUBE TUTORIAL RULE (MUST FOLLOW ON THE VERY LAST LINE ONLY WHEN NOT BLOCKED):
        For EVERY SINGLE organic/natural remedy you actually recommended in Section 4 (ONLY those exact 2 to 3 remedies, NOTHING extra), generate ONE exact "how to make" YouTube search query in {target_lang_name} language inside a single tag separated by the pipe symbol `|`.
        Format: [YT_SEARCH: <Exact Remedy 1 from Section 4> {how_to_make_phrase} | <Exact Remedy 2 from Section 4> {how_to_make_phrase}]
        CRITICAL: Do NOT copy any default remedy unless you actually wrote it in Section 4. Match Section 4 100%. Use {target_lang_name} phrasing for "how to make". Put this tag on the very last line ONLY.
        """

        contents_parts = [{"type": "text", "text": smart_prompt}]
        for file in uploaded_files:
            b64_img = base64.b64encode(file.getvalue()).decode('utf-8')
            m_type = "image/jpeg" if file.name.endswith(('jpg', 'jpeg')) else "image/png"
            contents_parts.append({
                "type": "image_url",
                "image_url": {"url": f"data:{m_type};base64,{b64_img}"}
            })

        data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": contents_parts}],
            "max_tokens": 3300,
            "temperature": 0.2
        }
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}
        url = "https://api.openai.com/v1/chat/completions"
        
        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                raw_response = response.json()['choices'][0]['message']['content'].strip()
                scanner_placeholder.empty()

                is_blocked = raw_response.startswith("[GUARDRAIL_BLOCKED]")
                text_response = re.sub(r'^\[GUARDRAIL_BLOCKED\]\s*', '', raw_response).strip()
                
                yt_keywords = []
                if not is_blocked:
                    yt_match = re.search(r'\[YT_SEARCH:\s*(.*?)\]', text_response, re.DOTALL)
                    if yt_match:
                        raw_yt = yt_match.group(1)
                        sep = '|' if '|' in raw_yt else ','
                        for kw in raw_yt.split(sep):
                            clean_kw = kw.strip().strip('"\'*•- <>')
                            if clean_kw:
                                yt_keywords.append(clean_kw)
                        text_response = re.sub(r'\[YT_SEARCH:\s*.*?\]', '', text_response, flags=re.DOTALL).strip()

                st.session_state.last_is_blocked = is_blocked
                st.session_state.last_analysis_report = text_response
                st.session_state.last_analysis_weather = weather_pack
                st.session_state.last_yt_keywords = yt_keywords
                st.session_state.soil_moisture_result = None
            else:
                scanner_placeholder.empty()
                error_msg = response.json().get('error', {}).get('message', 'Unknown Error')
                st.error(f"⚠️ OpenAI Server Error: {error_msg}")
        except Exception as e:
            scanner_placeholder.empty()
            st.error(f"⚠️ Internet Connection Error: {e}")

# --- મુખ્ય એનાલિસિસ રિપોર્ટ અથવા Guardrail સૂચના ---
if st.session_state.last_analysis_report:
    text_response = st.session_state.last_analysis_report
    is_blocked = st.session_state.last_is_blocked
    weather_pack = st.session_state.last_analysis_weather or {}
    yt_keywords = st.session_state.last_yt_keywords or []

    st.markdown("<div class='custom-card'>", unsafe_allow_html=True)

    if is_blocked:
        st.warning(text_response)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        clean_text_for_sharing = re.sub(r'<[^>]+>', '', text_response).strip()
        whatsapp_msg = f"🛡️ AI કૃષિ કવચ - સ્માર્ટ રિપોર્ટ ({st.session_state.live_location}) 🛡️\n\n{clean_text_for_sharing}\n\nસૌજન્ય: ચિત્રાસર પ્રાથમિક શાળા પ્રોજેક્ટ (જિલ્લા કક્ષા - કઠલાલ)"

        if voice_enabled:
            audio_clean_text = clean_text_for_sharing
            for char in ['*', '#', '_', '-', '🚨', '💡', '🌿', '🧪', '🌾', '📊', '🌦️', '🧮', '📞', '📍', '💬', '📺', '💦', '▶️', '[', ']']:
                audio_clean_text = audio_clean_text.replace(char, '')
            try:
                tts = gTTS(text=f"નમસ્કાર ખેડૂત મિત્ર. તમારો રિપોર્ટ આ મુજબ છે. {audio_clean_text}", lang=target_lang_code)
                fp = io.BytesIO()
                tts.write_to_fp(fp)
                fp.seek(0)
                audio_b64 = base64.b64encode(fp.read()).decode()
                st.markdown(f'''<audio autoplay controls><source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3"></audio>''', unsafe_allow_html=True)
            except:
                pass

        st.markdown(text_response)

        yt_context_map = {
            "gu": "પ્રાકૃતિક ખેતી",
            "hi": "प्राकृतिक खेती",
            "mr": "नैसर्गिक शेती",
            "en": "natural farming"
        }
        yt_context = yt_context_map.get(target_lang_code, "natural farming")

        if yt_keywords:
            st.markdown("---")
            st.markdown(f"<h4 style='text-align: center; color: #b71c1c;'>{ui['yt_title']}</h4>", unsafe_allow_html=True)
            yt_buttons_html = '<div class="action-container">'
            for kw in yt_keywords:
                full_search_term = kw if yt_context.lower() in kw.lower() else f"{kw} {yt_context}"
                yt_query = urllib.parse.quote(full_search_term)
                yt_url = f"https://www.youtube.com/results?search_query={yt_query}&sp=EgIQAQ%3D%3D"
                yt_buttons_html += f'<a href="{yt_url}" target="_blank" class="action-btn btn-yt">▶️ {kw}</a>'
            yt_buttons_html += '</div>'
            st.markdown(yt_buttons_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown(f"<h4 style='text-align: center; color: #1b5e20;'>{ui['dash']}</h4>", unsafe_allow_html=True)

        html_buttons = '<div class="action-container">'
        encoded_msg = urllib.parse.quote(whatsapp_msg)
        html_buttons += f'<div style="flex: 1 1 200px;"><a href="https://api.whatsapp.com/send?text={encoded_msg}" target="_blank" class="action-btn btn-wa" style="display:block; width:100%;">{ui["wa"]}</a><div class="wa-note">{ui["wa_note"]}</div></div>'
        maps_url = "https://www.google.com/maps/search/Agro+center+near+me"
        html_buttons += f'<a href="{maps_url}" target="_blank" class="action-btn btn-map">{ui["agro"]}</a>'
        html_buttons += f'<a href="tel:1551" class="action-btn btn-call">{ui["call"]}</a>'
        html_buttons += f'<a href="https://pmfby.gov.in/" target="_blank" class="action-btn btn-pm">{ui["pm"]}</a>'
        html_buttons += '</div>'
        st.markdown(html_buttons, unsafe_allow_html=True)

        st.write("")
        st.download_button(
            label=ui["dl"],
            data=whatsapp_msg,
            file_name="Crop_Shield_Report.txt",
            mime="text/plain",
            use_container_width=True
        )

        # 🌱 એનાલિસિસ પછી નીચે વૈકલ્પિક સોઈલ મોઈસ્ચર (Satellite + માટીનો ફોટો)
        st.markdown("""
        <div class="soil-prompt-box">
            <div style="font-weight: 800; color: #1b5e20; font-size: 17px; margin-bottom: 6px;">
                🌱 શું તમારે તમારી જમીનમાં રહેલો ભેજ (Soil Moisture) પણ જાણવો છે?
            </div>
            <div style="font-size: 14px; color: #37474f; line-height: 1.5;">
                દવા કે પ્રાકૃતિક દ્રાવણ છાંટવાની માહિતી તો તમને મળી ગઈ, પરંતુ જો તમે <b>સેટેલાઇટ ડેટા + માટીનો ફોટો</b> આપો તો હું જમીનના ભેજનો અંદાજ પણ જણાવી શકું — જેથી તમને <b>દવા છાંટવાની ચોકસાઈ (Spray Accuracy)</b> ની વધુ સારી ખબર પડે. (આ વિકલ્પ વૈકલ્પિક છે)
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("🛰️📸 જમીનનો ભેજ (Satellite + માટીનો ફોટો) તપાસો"):
            sat_val = weather_pack.get("sat_soil_pct")
            if sat_val is not None:
                st.info(f"🛰️ સેટેલાઇટ સપાટી ભેજ અંદાજ (0–1 cm): **~{sat_val}%**")
            else:
                st.info("🛰️ સેટેલાઇટ સપાટી ભેજ ડેટા હાલ લોકેશન મુજબ ચકાસાશે.")

            post_soil_photo = st.file_uploader("ખેતરની માટીનો ફોટો અપલોડ કરો", type=["jpg", "jpeg", "png"], key="post_report_soil_photo")
            if post_soil_photo is not None:
                st.image(post_soil_photo, caption="માટીનો ફોટો", use_container_width=True)

            if st.button("🌱 જમીન ભેજ અને છંટકાવ ચોકસાઈ જાણો", key="btn_check_soil"):
                with st.spinner("🛰️ સેટેલાઇટ અને માટીના ફોટાનું વિશ્લેષણ થઈ રહ્યું છે..."):
                    soil_prompt = f"""
                    You are an Expert Agriculture Scientist. Based on:
                    1. Location: {st.session_state.live_location}
                    2. Weather summary: {weather_pack.get("summary", "N/A")}
                    3. Satellite surface soil moisture estimate (0-1 cm): {sat_val if sat_val is not None else "N/A"}%
                    4. {"A soil photo is attached showing soil color, moisture, and texture." if post_soil_photo is not None else "No soil photo was uploaded; rely on satellite estimate and weather."}

                    Provide a concise, clear, practical response in {target_lang_name} covering:
                    - જમીનનો ભેજ (Satellite + Photo combination; note ~75-88% estimated accuracy when combined with soil photo).
                    - દવા કે પ્રાકૃતિક દ્રાવણ (જીવામૃત, નીમાસ્ત્ર, લીંબડાસ્ત્ર, ખાટી છાશ-હિંગ) છાંટવાની ચોકસાઈ અને પિયત/ભેજ અંગે સીધી સલાહ.
                    """
                    soil_parts = [{"type": "text", "text": soil_prompt}]
                    if post_soil_photo is not None:
                        s_b64 = base64.b64encode(post_soil_photo.getvalue()).decode("utf-8")
                        s_mime = "image/jpeg" if post_soil_photo.name.endswith(("jpg", "jpeg")) else "image/png"
                        soil_parts.append({"type": "image_url", "image_url": {"url": f"data:{s_mime};base64,{s_b64}"}})

                    try:
                        s_resp = requests.post(
                            "https://api.openai.com/v1/chat/completions",
                            headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
                            json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": soil_parts}], "max_tokens": 900, "temperature": 0.3},
                            timeout=25
                        )
                        if s_resp.status_code == 200:
                            st.session_state.soil_moisture_result = s_resp.json()["choices"][0]["message"]["content"]
                        else:
                            st.error("⚠️ સોઈલ મોઈસ્ચર વિશ્લેષણમાં ભૂલ આવી.")
                    except Exception as e:
                        st.error(f"⚠️ Error: {e}")

            if st.session_state.soil_moisture_result:
                st.markdown("---")
                st.markdown(st.session_state.soil_moisture_result)

        st.markdown("</div>", unsafe_allow_html=True)
        st.balloons()

# --- 🧪 લક્ષણો અને પાક મુજબ NPK (નાઈટ્રોજન, ફોસ્ફરસ, પોટાશ) ખ્યાલ — ZERO Paid API Cost ---
st.markdown("<div class='npk-card'>", unsafe_allow_html=True)
st.markdown("<div class='npk-title'>🧪 લક્ષણો અને પાક મુજબ NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય</div>", unsafe_allow_html=True)
st.caption("ફોટો અને API ખર્ચ વગર: પાક અને દેખાતા લક્ષણો પસંદ કરો — કયું તત્વ (N, P કે K) વધુ જરૂરી રહે છે અને કયા પ્રાકૃતિક ઉપાયો યોગ્ય છે તે તરત જાણો.")

npk_col1, npk_col2 = st.columns(2)
with npk_col1:
    npk_crop = st.selectbox(
        "પાક પસંદ કરો:",
        list(CROP_NPK_PRIORITY.keys()),
        key="npk_crop_select"
    )
with npk_col2:
    npk_symptom = st.selectbox(
        "પાક/છોડમાં દેખાતા મુખ્ય લક્ષણો:",
        [
            "જૂના પાંદડામાં પીળાશ / વૃદ્ધિ ધીમી (નાઈટ્રોજન ઘટ સંકેત)",
            "મૂળ/વૃદ્ધિ નબળી / ફૂલ-ખંખર-શિંગ બનવામાં વિલંબ (ફોસ્ફરસ ઘટ સંકેત)",
            "દાંડી નબળી / દાણા-શિંગ-ફળના ભરાવામાં ઘટાડો (પોટાશ ઘટ સંકેત)",
            "સામાન્ય / મિશ્ર લક્ષણો"
        ],
        key="npk_symptom_select"
    )

if st.button("🧪 NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય જુઓ", key="btn_analyze_npk"):
    st.session_state.npk_result = build_symptom_npk_advice(npk_crop, npk_symptom)

if st.session_state.npk_result:
    st.markdown(f"<div class='npk-box'>{st.session_state.npk_result.replace(chr(10), '<br>')}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# --- 🚀 Extra-Ordinary વિકલ્પ: રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર (માત્ર ૨–૩ પ્રાકૃતિક ઉપાયો + પાકની ઉંમર/દિવસો) ---
st.markdown("<div class='booster-card'>", unsafe_allow_html=True)
st.markdown("<div class='booster-title'>🚀 રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર</div>", unsafe_allow_html=True)
st.caption("માત્ર પ્રાકૃતિક ઉપાયો (૨ થી ૩ શ્રેષ્ઠ વિકલ્પો): પાકની ઉંમર (દિવસો) મુજબ રોગ પ્રતિકારક શક્તિ અને ઉત્પાદન બૂસ્ટર પ્લાન — ૧૫-લિટર પંપ/૧-વીઘા માપ, હવામાન અને પશુ સુરક્ષા સાથે.")

col_b1, col_b2 = st.columns(2)
with col_b1:
    booster_crop = st.selectbox(
        "પાક પસંદ કરો:",
        [
            "મગફળી (Groundnut)",
            "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)",
            "ઘઉં (Wheat)",
            "કપાસ (Cotton)",
            "ડાંગર (Paddy)",
            "મકાઈ (Maize)",
            "બાજરી (Millet)",
            "સોયાબીન (Soybean)",
            "એરંડા (Castor)",
            "શાકભાજી — ટામેટા / મરચાં / રીંગણ / ભીંડા / દૂધી-કારેલા",
            "અન્ય પાક / બાગાયત"
        ],
        key="booster_crop_select"
    )
with col_b2:
    crop_age_choice = st.selectbox(
        "પાકની ઉંમર (દિવસોમાં):",
        [
            "૧૫–૨૦ દિવસનો પાક",
            "૨૫–૩૦ દિવસનો પાક",
            "૩૫–૪૫ દિવસનો પાક",
            "૫૦–૬૫+ દિવસનો પાક",
            "ચોક્કસ દિવસ જાતે લખવા છે"
        ],
        key="booster_age_select"
    )

custom_days = ""
if crop_age_choice == "ચોક્કસ દિવસ જાતે લખવા છે":
    custom_days_num = st.number_input("પાક કેટલા દિવસનો થયો છે? (દિવસો):", min_value=1, max_value=365, value=25, step=1, key="booster_custom_days")
    custom_days = f"{custom_days_num} દિવસનો પાક"

effective_crop_age = custom_days if custom_days else crop_age_choice

booster_goal = st.selectbox(
    "મુખ્ય લક્ષ્ય:",
    [
        "રોગ પ્રતિકારક શક્તિ + ફૂલ/ખંખર/શિંગ ખરતું અટકાવવું",
        "દાણા/કંટી/ડોડવા/શિંગનો ભરાવો અને ઉત્પાદન વૃદ્ધિ",
        "નબળા પાકની ઝડપી રિકવરી અને જમીન જીવંતતા"
    ],
    key="booster_goal_select"
)

booster_photo = st.file_uploader("પાકનો ફોટો (વૈકલ્પિક — ઉંમર/લીલાશ ચકાસવા માટે)", type=["jpg", "jpeg", "png"], key="booster_photo_uploader")
if booster_photo is not None:
    st.image(booster_photo, caption="બૂસ્ટર માટે પાકનો ફોટો", use_container_width=True)

if st.button("⚡ પ્રાકૃતિક બૂસ્ટર પ્લાન તૈયાર કરો", key="btn_generate_booster"):
    with st.spinner("🌱 પાકની ઉંમર અને હવામાન મુજબ પ્રાકૃતિક બૂસ્ટર પ્લાન તૈયાર થઈ રહ્યો છે..."):
        b_weather = resolve_coords_and_weather(
            st.session_state.live_location,
            st.session_state.live_lat,
            st.session_state.live_lon
        )
        pulse_note = (
            "If the crop is Pulses/કઠોળ (તુવેર, મગ, અડદ, ચણા), provide a consistent, scientifically aligned growth/pod-filling timeline and timing for pulses (noting similar flowering-to-pod development logic, root nodule/Rhizobium care, and avoiding excess waterlogging or harsh midday spraying)."
            if "કઠોળ" in booster_crop or "Pulses" in booster_crop
            else "Tailor the advice specifically to the selected crop and exact crop age in days."
        )
        booster_prompt = f"""
        You are an Expert Natural Farming & Crop Physiology Scientist presenting at a District-Level Science Fair (Kathlal).
        STRICT RULE: Recommend ONLY 2 to 3 NATURAL / ORGANIC remedies (પ્રાકૃતિક ઉપાયો — NO chemical fertilizers or chemical pesticides). Let the farmer choose whichever of the 2–3 suits them best.

        Create a crisp, accurate, practical, high-impact response in {target_lang_name} for:
        - Crop: {booster_crop}
        - Crop Age (દિવસો): {effective_crop_age}
        - Goal: {booster_goal}
        - Location & Weather: {st.session_state.live_location} | {b_weather.get("summary", "N/A")}
        - Special guidance: {pulse_note}

        Include these exact sections clearly:
        1. **ઉંમર ({effective_crop_age}) મુજબ વૃદ્ધિ તબક્કાની સ્થિતિ:** Explain what the plant/crop at this age ({effective_crop_age}) needs most right now.
        2. **માત્ર ૨ થી ૩ શ્રેષ્ઠ પ્રાકૃતિક બૂસ્ટર ઉપાયો (૧૫ લિટર પંપ અને ૧ વીઘા = ૨૪ ગુંઠા માપ સાથે):** List ONLY 2 or 3 natural remedies (e.g., જીવામૃત, ખાટી છાશ-ગોળ ટોનિક, પંચગવ્ય, ઘનજીવામૃત), each with exact measurement for ONE 15-liter pump and 1 Bigha (3 pumps = 45 liters water), plus how/when to apply.
        3. **હવામાન, ભેજ અને છંટકાવનો યોગ્ય સમય:** How rain probability, humidity, and temperature affect spraying effectiveness.
        4. **સંભવિત ફાયદો (વાસ્તવિક મર્યાદા સાથે):** Note that under favorable weather, soil moisture, and management, natural immunity & yield boosters may support roughly 20–50%+ improvement potential (state clearly this is an estimated potential, not a guaranteed number).
        5. **પશુ સુરક્ષા અને ચારાની સાવચેતી (Livestock Safety):** Clear warning regarding fodder/grazing/crop-residue safety after spraying.
        """
        b_parts = [{"type": "text", "text": booster_prompt}]
        if booster_photo is not None:
            bp_b64 = base64.b64encode(booster_photo.getvalue()).decode("utf-8")
            bp_mime = "image/jpeg" if booster_photo.name.endswith(("jpg", "jpeg")) else "image/png"
            b_parts.append({"type": "image_url", "image_url": {"url": f"data:{bp_mime};base64,{bp_b64}"}})

        try:
            b_resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
                json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": b_parts}], "max_tokens": 1200, "temperature": 0.3},
                timeout=25
            )
            if b_resp.status_code == 200:
                st.session_state.booster_result = b_resp.json()["choices"][0]["message"]["content"]
            else:
                st.error("⚠️ બૂસ્ટર પ્લાન બનાવવામાં ભૂલ આવી.")
        except Exception as e:
            st.error(f"⚠️ Error: {e}")

if st.session_state.booster_result:
    st.markdown("---")
    st.markdown(st.session_state.booster_result)

st.markdown("</div>", unsafe_allow_html=True)
