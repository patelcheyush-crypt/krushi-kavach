import streamlit as st
import streamlit.components.v1 as components
import requests
import base64
from gtts import gTTS
import io
import urllib.parse
import re
import os
import json
import html as html_lib
from datetime import datetime

# PDF માટે અપલોડ કરેલા ફોટા હળવા કરવા Pillow
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ઓટોમેટિક GPS (અક્ષાંશ-રેખાંશ) ટ્રેકિંગ માટે streamlit-js-eval
try:
    from streamlit_js_eval import get_geolocation
    HAS_JS_EVAL = True
except ImportError:
    HAS_JS_EVAL = False

# મેન્યુઅલ GPS બટન માટે streamlit_geolocation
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

/* પ્રીમિયમ ફ્રન્ટ-પેજ બેનર સ્ટાઇલ */
.banner-container { width: 100%; border-radius: 20px; overflow: hidden; box-shadow: 0 8px 25px rgba(27, 94, 32, 0.28); margin-top: -55px; margin-bottom: 18px; border: 3px solid #2e7d32; background: #1b5e20; }
.banner-container img { width: 100%; display: block; object-fit: cover; }
.banner-fallback { background: linear-gradient(135deg, #1b5e20, #2e7d32, #388e3c); padding: 28px 20px; border-radius: 20px; text-align: center; color: white; box-shadow: 0 6px 20px rgba(27, 94, 32, 0.35); margin-top: -55px; margin-bottom: 18px; border: 2px solid #a5d6a7; position: relative; overflow: hidden; }
.banner-fallback h1 { font-size: clamp(28px, 6.5vw, 40px); font-weight: 900; margin: 0; text-shadow: 2px 2px 5px rgba(0,0,0,0.35); color: #ffffff; }
.banner-fallback p { font-size: clamp(14px, 3.2vw, 17px); margin: 6px 0 0 0; font-weight: bold; color: #ffe082; }
.banner-tag { background: rgba(255, 255, 255, 0.16); padding: 4px 12px; border-radius: 20px; display: inline-block; font-size: 13px; font-weight: bold; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.35); color: #ffffff; }

.lang-box { background: #ffffff; padding: 14px 18px; border-radius: 15px; box-shadow: 0 4px 14px rgba(0,0,0,0.06); margin-bottom: 20px; border-left: 5px solid #2e7d32; }
.info-card { background: #ffffff; padding: 20px; border-radius: 15px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); margin-bottom: 25px; border-top: 5px solid #ff9800; text-align: center; }
.info-title { color: #1b5e20; font-size: clamp(20px, 4vw, 24px); font-weight: 900; margin-bottom: 5px; }
.info-highlight { color: #e65100; font-size: clamp(15px, 3.5vw, 18px); font-weight: 800; margin: 8px 0; }
.info-text { font-size: clamp(14px, 3vw, 16px); color: #424242; margin-bottom: 5px; line-height: 1.5; }
.info-date-venue { color: #d32f2f; font-weight: 900; font-size: clamp(15px, 3vw, 17px); margin-bottom: 10px; background-color: #ffebee; padding: 6px 12px; border-radius: 8px; display: inline-block; }
.custom-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #4caf50; }
.seed-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.07); margin-bottom: 25px; border-top: 5px solid #689f38; }
.booster-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #ef6c00; }
.npk-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; border-top: 5px solid #00897b; }
.section-title { color: #1b5e20; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 15px; border-bottom: 2px dashed #c8e6c9; padding-bottom: 10px; }
.seed-title { color: #33691e; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 10px; border-bottom: 2px dashed #dcedc8; padding-bottom: 10px; }
.booster-title { color: #e65100; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #ffe0b2; padding-bottom: 10px; }
.npk-title { color: #00695c; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #b2dfdb; padding-bottom: 10px; }
div.stButton > button:first-child { background: linear-gradient(90deg, #43a047, #2e7d32); color: white; border-radius: 50px; font-size: clamp(15px, 3.8vw, 19px); font-weight: bold; padding: 10px 18px; border: none; box-shadow: 0 6px 15px rgba(46, 125, 50, 0.35); transition: 0.3s; width: 100%; }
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
.npk-box { background: #e0f2f1; border-left: 5px solid #00695c; padding: 15px; border-radius: 12px; margin-top: 12px; line-height: 1.65; color: #1b262c; }
.seed-box { background: #f9fbe7; border-left: 5px solid #558b2f; padding: 16px; border-radius: 12px; margin-top: 14px; line-height: 1.65; color: #1b262c; }
.disclaimer-box { background: #fff8e1; border-left: 5px solid #f57c00; padding: 13px 15px; border-radius: 12px; margin-top: 16px; font-size: 13.5px; color: #4e342e; line-height: 1.55; }
.gps-coords-pill { background: #e8f5e9; border: 1px solid #81c784; color: #1b5e20; padding: 7px 12px; border-radius: 10px; font-size: 13px; font-weight: 700; margin-top: -6px; margin-bottom: 10px; }

/* રાસાયણિક દવા ભાવ + પેક સાઈઝ સરખામણી ટેબલ */
.stMarkdown table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13.5px; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.stMarkdown th { background-color: #2e7d32; color: white; padding: 9px 6px; text-align: left; font-weight: bold; }
.stMarkdown td { padding: 8px 6px; border-bottom: 1px solid #e0e0e0; background-color: #ffffff; color: #212121; }
.stMarkdown tr:nth-child(even) td { background-color: #f1f8e9; }
</style>
""", unsafe_allow_html=True)

# --- સુરક્ષિત Secret રીડર ---
def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

# --- પ્રીમિયમ ફ્રન્ટ-પેજ બેનર ---
def render_top_banner():
    try:
        files_in_dir = os.listdir(".")
        for fname in files_in_dir:
            if fname.lower() in ("banner.png", "banner.jpg", "banner.jpeg", "banner.webp"):
                with open(fname, "rb") as f:
                    b64_banner = base64.b64encode(f.read()).decode("utf-8")
                ext = fname.lower().split(".")[-1]
                mime = "image/png" if ext == "png" else ("image/webp" if ext == "webp" else "image/jpeg")
                st.markdown(f"""
                <div class="banner-container">
                    <img src="data:{mime};base64,{b64_banner}" alt="AI કૃષિ કવચ બેનર">
                </div>
                """, unsafe_allow_html=True)
                return
    except Exception:
        pass

    st.markdown("""
    <div class="banner-fallback">
        <div class="banner-tag">🌾 શ્રી ચિત્રાસર પ્રાથમિક શાળા • જિલ્લા કક્ષાનું વિજ્ઞાન પ્રદર્શન 🌾</div>
        <h1>🛡️ AI કૃષિ કવચ</h1>
        <p>પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક</p>
    </div>
    """, unsafe_allow_html=True)

render_top_banner()

# 🌟 ૧૧ ભાષાઓનું એડવાન્સ સેટિંગ (શુદ્ધ લિપિ, અવાજ અને PDF ફોન્ટ સાથે) 🌟
languages = {
    "ગુજરાતી (Gujarati)": "gu",
    "हिंदी (Hindi)": "hi",
    "English": "en",
    "मराठी (Marathi)": "mr",
    "বাংলা (Bengali)": "bn",
    "తెలుగు (Telugu)": "te",
    "தமிழ் (Tamil)": "ta",
    "ಕನ್ನಡ (Kannada)": "kn",
    "ଓଡ଼ିଆ (Odia)": "or",
    "മലയാളം (Malayalam)": "ml",
    "ਪੰਜਾਬੀ (Punjabi)": "pa"
}

LANG_META = {
    "gu": {
        "en": "Gujarati", "native": "ગુજરાતી", "script": "Gujarati script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Gujarati:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Gujarati', Arial, sans-serif"
    },
    "hi": {
        "en": "Hindi", "native": "हिंदी", "script": "Devanagari script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Devanagari', Arial, sans-serif"
    },
    "en": {
        "en": "English", "native": "English", "script": "English (Latin) script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans', Arial, sans-serif"
    },
    "mr": {
        "en": "Marathi", "native": "मराठी", "script": "Devanagari script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Devanagari', Arial, sans-serif"
    },
    "bn": {
        "en": "Bengali", "native": "বাংলা", "script": "Bengali script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Bengali', Arial, sans-serif"
    },
    "te": {
        "en": "Telugu", "native": "తెలుగు", "script": "Telugu script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Telugu:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Telugu', Arial, sans-serif"
    },
    "ta": {
        "en": "Tamil", "native": "தமிழ்", "script": "Tamil script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Tamil:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Tamil', Arial, sans-serif"
    },
    "kn": {
        "en": "Kannada", "native": "ಕನ್ನಡ", "script": "Kannada script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Kannada:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Kannada', Arial, sans-serif"
    },
    "or": {
        "en": "Odia", "native": "ଓଡ଼ିଆ", "script": "Odia script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Oriya:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Oriya', Arial, sans-serif"
    },
    "ml": {
        "en": "Malayalam", "native": "മലയാളം", "script": "Malayalam script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Malayalam:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Malayalam', Arial, sans-serif"
    },
    "pa": {
        "en": "Punjabi", "native": "ਪੰਜਾਬੀ", "script": "Gurmukhi script",
        "font_url": "https://fonts.googleapis.com/css2?family=Noto+Sans+Gurmukhi:wght@400;700;800;900&display=swap",
        "font_family": "'Noto Sans Gurmukhi', Arial, sans-serif"
    }
}

st.markdown("<div class='lang-box'>", unsafe_allow_html=True)
selected_lang = st.selectbox(
    "🌐 ભાષા પસંદ કરો / भाषा चुनें / Select Language:",
    list(languages.keys()),
    key="main_language_selector"
)
st.markdown("</div>", unsafe_allow_html=True)

target_lang_code = languages[selected_lang]
target_meta = LANG_META.get(target_lang_code, LANG_META["en"])
target_lang_full = f"{target_meta['en']} ({target_meta['native']})"
target_lang_script = target_meta["script"]

how_to_make_phrase_map = {
    "gu": "બનાવવાની રીત", "hi": "बनाने की विधि", "en": "how to make",
    "mr": "बनवण्याची पद्धत", "bn": "তৈরির পদ্ধতি", "te": "తయారీ విధానం",
    "ta": "செய்முறை", "kn": "ತಯಾರಿಸುವ ವಿಧಾನ", "or": "ପ୍ରସ୍ତୁତି ପ୍ରଣାଳୀ",
    "ml": "ഉണ്ടാക്കുന്ന വിധം", "pa": "ਬਣਾਉਣ ਦਾ ਤਰੀਕਾ"
}

yt_context_map = {
    "gu": "પ્રાકૃતિક ખેતી", "hi": "प्राकृतिक खेती", "en": "natural farming",
    "mr": "नैसर्गिक शेती", "bn": "প্রাকৃতিক কৃষি", "te": "సహజ వ్యవసాయం",
    "ta": "இயற்கை விவசாயம்", "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ", "or": "ପ୍ରାକୃତିକ କୃଷି",
    "ml": "പ്രകൃതി കൃഷി", "pa": "ਕੁਦਰਤੀ ਖੇਤੀ"
}

tts_greeting_map = {
    "gu": "નમસ્કાર ખેડૂત મિત્ર. તમારો રિપોર્ટ આ મુજબ છે.",
    "hi": "नमस्कार किसान मित्र। आपकी रिपोर्ट इस प्रकार है।",
    "en": "Hello farmer friend. Here is your crop report.",
    "mr": "नमस्कार शेतकरी मित्र. तुमचा अहवाल खालीलप्रमाणे आहे.",
    "bn": "নমস্কার কৃষক বন্ধু। আপনার রিপোর্ট নিচে দেওয়া হলো।",
    "te": "నమస్కారం రైతు మిత్రమా. మీ నివేదిక ఇలా ఉంది.",
    "ta": "வணக்கம் விவசாய நண்பரே. உங்கள் அறிக்கை இதோ.",
    "kn": "ನಮಸ್ಕಾರ ರೈತ ಮಿತ್ರರೇ. ನಿಮ್ಮ ವರದಿ ಹೀಗಿದೆ.",
    "or": "ନମସ୍କାର କୃଷକ ବନ୍ଧୁ। ଆପଣଙ୍କ ରିପୋର୍ଟ ନିମ୍ନରେ ଅଛି।",
    "ml": "നമസ്കാരം കർഷക സുഹൃത്തേ. നിങ്ങളുടെ റിപ്പോർട്ട് ഇതാണ്.",
    "pa": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਕਿਸਾਨ ਵੀਰੋ। ਤੁਹਾਡੀ ਰਿਪੋਰਟ ਇਸ ਤਰ੍ਹਾਂ ਹੈ।"
}

# 🌟 રિપોર્ટના શીર્ષકો અને પ્રાકૃતિક ઉપાયોના ફરજિયાત નામ ફોર્મેટ 🌟
report_headings_by_lang = {
    "gu": {
        "h1": "પાક/છોડ, રોગની ઓળખ અને તીવ્રતા (%)",
        "h2": "🌿 શ્રેષ્ઠ પ્રાકૃતિક ઉપાયો (બનાવવાની સંપૂર્ણ રીત અને માપ)",
        "h3": "હવામાન, ભેજ અને છંટકાવનો શ્રેષ્ઠ સમય",
        "h4": "પાન પરથી NPK ઊણપ ખ્યાલ (અલગ ખાતરની જરૂર છે કે નહીં?)",
        "h5": "રાસાયણિક દવાઓ (માત્ર કટોકટી વિકલ્પ — એક જ કન્ટેન્ટ, ૩ દવા, કંપની, પેક સાઈઝ અને ઓછાથી વધુ ભાવ)",
        "h6": "માપની ગણતરી અને સાવચેતી (૧ વીઘા = ૨૪ ગુંઠા)",
        "t_cols": "| ક્રમ | દવાનું નામ | કંપનીનું નામ | પેક સાઈઝ (ml/ગ્રામ) | અંદાજિત ભાવ (₹) |",
        "r1": "૧. મુખ્ય સૌથી અસરકારક ઉપાય",
        "r2": "૨. શક્તિશાળી સહાયક ઉપાય",
        "r3": "૩. રોગપ્રતિકારક અને નિવારણ ઉપાય",
        "r_name": "પ્રાકૃતિક ઉપાયનું નામ",
        "r_ing": "જરૂરી સામગ્રી",
        "r_prep": "બનાવવાની અને તૈયાર કરવાની સંપૂર્ણ રીત",
        "r_pump": "૧૫ લિટર પંપમાં ચોક્કસ માપ",
        "r_bigha": "૧ વીઘા (૨૪ ગુંઠા = ૩ પંપ = ૪૫ લિટર પાણી) માટે કુલ માપ",
        "r_spray": "છંટકાવ/ઉપયોગની રીત અને ગાળો",
        "tech_lbl": "ટેકનિકલ કન્ટેન્ટ (Technical Content)",
        "pack_lbl": "સરખામણી માટે પેક સાઈઝ"
    },
    "hi": {
        "h1": "फसल/पौधे, रोग की पहचान और तीव्रता (%)",
        "h2": "🌿 सर्वश्रेष्ठ प्राकृतिक उपाय (बनाने की पूरी विधि और माप)",
        "h3": "मौसम, नमी और छिड़काव का सही समय",
        "h4": "पत्ते से NPK कमी की समझ (क्या अलग खाद की आवश्यकता है?)",
        "h5": "रासायनिक दवाएं (केवल आपातकालीन विकल्प — एक ही कंटेंट, 3 दवाएं, कंपनी, पैक साइज और कम से अधिक भाव)",
        "h6": "माप की गणना और सावधानियां (1 बीघा = 24 गुंठा)",
        "t_cols": "| क्रम | दवा का नाम | कंपनी का नाम | पैक साइज (ml/ग्राम) | अनुमानित भाव (₹) |",
        "r1": "1. मुख्य सबसे असरदार उपाय",
        "r2": "2. शक्तिशाली सहायक उपाय",
        "r3": "3. रोग प्रतिरोधक और निवारण उपाय",
        "r_name": "प्राकृतिक उपाय का नाम",
        "r_ing": "आवश्यक सामग्री",
        "r_prep": "बनाने और तैयार करने की पूरी विधि",
        "r_pump": "15 लीटर पंप में सटीक माप",
        "r_bigha": "1 बीघा (24 गुंठा = 3 पंप = 45 लीटर पानी) के लिए कुल माप",
        "r_spray": "छिड़काव/उपयोग की विधि और अंतराल",
        "tech_lbl": "टेक्निकल कंटेंट (Technical Content)",
        "pack_lbl": "तुलना के लिए पैक साइज"
    },
    "en": {
        "h1": "Crop/Plant, Disease Identification & Severity (%)",
        "h2": "🌿 Best Natural/Organic Remedies (Complete Preparation Method & Dosage)",
        "h3": "Weather, Humidity & Best Spray Time",
        "h4": "Leaf NPK Deficiency Insight (Is Extra Fertilizer Needed?)",
        "h5": "Chemical Medicines (Emergency Fallback Only — Same Content, 3 Medicines, Companies, Pack Size & Low-to-High Price)",
        "h6": "Measurement Calculation & Safety Precautions (1 Bigha = 24 Gundha)",
        "t_cols": "| No. | Medicine Name | Company Name | Pack Size (ml/g) | Est. Price (₹) |",
        "r1": "1. Primary Most Effective Remedy",
        "r2": "2. Strong Supporting Remedy",
        "r3": "3. Immunity & Preventive Remedy",
        "r_name": "Natural Remedy Name",
        "r_ing": "Required Ingredients",
        "r_prep": "Complete Step-by-Step Preparation Method",
        "r_pump": "Exact Dose per 15-Liter Pump",
        "r_bigha": "Total Quantity for 1 Bigha (24 Gundha = 3 Pumps = 45L Water)",
        "r_spray": "Spraying/Application Method & Interval",
        "tech_lbl": "Technical Content",
        "pack_lbl": "Pack Size Compared"
    }
}
rep_h = report_headings_by_lang.get(target_lang_code, report_headings_by_lang["en"])

ui_dict = {
    "gu": {
        "app_brand": "🛡️ AI કૃષિ કવચ",
        "app_tagline": "પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક",
        "school_name": "શ્રી ચિત્રાસર પ્રાથમિક શાળા",
        "school_addr": "મુ. ચિત્રાસર, તા. ખેડા, જી. ખેડા",
        "fair_title": "જિલ્લા કક્ષાનું વિજ્ઞાન, ગણિત અને પર્યાવરણ પ્રદર્શન : ૨૦૨૬-૨૭",
        "venue": "📍 સ્થળ: કઠલાલ",
        "main_topic_lbl": "મુખ્ય વિષય:",
        "main_topic": "ટકાઉ અને વિકસિત ભારત માટે વિજ્ઞાન, ટેકનોલોજી અને ઈનોવેશન",
        "students_lbl": "👨‍🎓 બાળ વૈજ્ઞાનિકો:",
        "student1": "૧. મેઘાબેન દશરથભાઈ સોઢાપરમાર",
        "student2": "૨. ડિમ્પલબેન કાનજીભાઈ ઠાકોર",
        "guide_lbl": "👨‍🏫 માર્ગદર્શક શિક્ષક:",
        "guide_name": "ચેયુષભાઈ એન પટેલ",
        "loc": "📍 લાઈવ લોકેશન:",
        "gps_hint": "📡 સચોટ લાઈવ GPS (અક્ષાંશ-રેખાંશ) ટ્રેક કરવા બાજુના બટન પર ક્લિક કરો:",
        "gps_coords_lbl": "🛰️ સચોટ GPS લોક — અક્ષાંશ (Lat):",
        "gps_lon_lbl": "રેખાંશ (Lon):",
        "manual_loc_ph": "જો લોકેશનમાં સુધારો કરવો હોય તો અહીં લખો:",
        "seed_title": "🌱 વાવણીની શરૂઆત: પ્રાકૃતિક બીજ કોટિંગ",
        "seed_sub": "પ્રાકૃતિક બીજ કોટિંગ અને તેની રીત — બિયારણને ફૂગ, મૂળનો સડો અને જમીનની જીવાતથી બચાવવા તથા મજબૂત ઉગાવા માટે પાક પસંદ કરો:",
        "seed_crop_lbl": "વાવણીનો પાક પસંદ કરો:",
        "seed_kg_lbl": "બિયારણ કેટલા કિલો છે?",
        "seed_btn": "🌱 પ્રાકૃતિક બીજ કોટિંગની રીત જુઓ",
        "seed_yt_btn": "▶️ બીજામૃતથી બીજ કોટિંગ કરવાની રીત (YouTube)",
        "photo": "📸 પાક/છોડનો ફોટો પાડો (AI રોગ નિદાન)",
        "help": "💡 શ્રેષ્ઠ અને ચોક્કસ નિદાન માટે: બીમાર પાન (ઉપર અને નીચેની બાજુ) તથા આખા છોડના ૨ થી ૫ સાફ ફોટા અપલોડ કરો.",
        "btn_up": "અહીં ક્લિક કરી ફોટો પાડો",
        "btn_scan": "🚀 વિશ્લેષણ કરો",
        "scan_msg": "🔍 AI સ્કેન કરી રહ્યું છે...",
        "translate_btn": "🌐 આ રિપોર્ટને ગુજરાતીમાં બદલો અને સાંભળો",
        "translating_msg": "🌐 પસંદ કરેલી ભાષામાં રિપોર્ટ તૈયાર થઈ રહ્યો છે...",
        "yt_title": "🎥 સૂચવેલી પ્રાકૃતિક દવા બનાવવાની રીતના સીધા YouTube વિડિયો",
        "pdf_sec_title": "📄 ફોટા સાથેનો સંપૂર્ણ PDF રિપોર્ટ (ડાઉનલોડ અને WhatsApp શેર)",
        "pdf_dl_btn": "📄 ફોટા સાથેનો રિપોર્ટ PDF બનાવો",
        "pdf_share_btn": "📲 ફોટા સાથેનો PDF WhatsApp માં શેર કરો",
        "pdf_photo_lbl": "📸 ખેડૂતે અપલોડ કરેલો પાક/છોડનો ફોટો",
        "pdf_making": "⏳ ફોટા સાથેનો PDF રિપોર્ટ તૈયાર થઈ રહ્યો છે...",
        "pdf_done_dl": "✅ PDF રિપોર્ટ ડાઉનલોડ થઈ ગયો છે! હવે તમે તેને WhatsApp માં પણ શેર કરી શકો છો.",
        "pdf_done_share": "✅ PDF શેર કરવા માટે તૈયાર છે!",
        "pdf_err": "⚠️ PDF લોડ થઈ રહ્યું છે — ૨ સેકન્ડ પછી ફરી ક્લિક કરો.",
        "dash": "🛠️ ખેડૂત/ગાર્ડન હેલ્પલાઇન ડેશબોર્ડ",
        "wa": "💬 WhatsApp માં ટેક્સ્ટ શેર કરો",
        "wa_note": "(ફોટા સાથે મોકલવા ઉપરનું PDF બટન વાપરો)",
        "agro": "📍 નજીકનો એગ્રો/નર્સરી સ્ટોર",
        "call": "📞 કિસાન કોલ સેન્ટર",
        "pm": "🌾 પાક વીમા યોજના",
        "dl": "📝 સાદો ટેક્સ્ટ રિપોર્ટ (.txt) સેવ કરો",
        "audio": "🔊 ઓડિયો રિપોર્ટ સાંભળો",
        "visitors": "👁️ કુલ મુલાકાતીઓ:",
        "soil_q_title": "🌱 શું તમારે તમારી જમીનમાં રહેલો ભેજ (Soil Moisture) પણ જાણવો છે?",
        "soil_q_desc": "દવા કે પ્રાકૃતિક દ્રાવણ છાંટવાની માહિતી તો તમને મળી ગઈ, પરંતુ જો તમે <b>સેટેલાઇટ ડેટા + માટીનો ફોટો</b> આપો તો હું જમીનના ભેજનો અંદાજ પણ જણાવી શકું — જેથી તમને <b>દવા છાંટવાની ચોકસાઈ (Spray Accuracy)</b> ની વધુ સારી ખબર પડે. (આ વિકલ્પ વૈકલ્પિક છે)",
        "soil_exp": "🛰️📸 જમીનનો ભેજ (Satellite + માટીનો ફોટો) તપાસો",
        "soil_up": "ખેતરની માટીનો ફોટો અપલોડ કરો",
        "soil_btn": "🌱 જમીન ભેજ અને છંટકાવ ચોકસાઈ જાણો",
        "npk_title": "🧪 લક્ષણો અને પાક મુજબ NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય",
        "npk_sub": "ફોટો અને API ખર્ચ વગર: પાક અને દેખાતા લક્ષણો પસંદ કરો — કયું તત્વ (N, P કે K) વધુ જરૂરી રહે છે અને કયા પ્રાકૃતિક ઉપાયો યોગ્ય છે તે તરત જાણો.",
        "npk_crop_lbl": "પાક પસંદ કરો:",
        "npk_sym_lbl": "પાક/છોડમાં દેખાતા મુખ્ય લક્ષણો:",
        "npk_btn": "🧪 NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય જુઓ",
        "booster_title": "🚀 રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર",
        "booster_sub": "માત્ર પ્રાકૃતિક ઉપાયો (૨ થી ૩ શ્રેષ્ઠ વિકલ્પો): પાકની ઉંમર (દિવસો) મુજબ રોગ પ્રતિકારક શક્તિ અને ઉત્પાદન બૂસ્ટર પ્લાન — ૧૫-લિટર પંપ/૧-વીઘા માપ, હવામાન અને પશુ સુરક્ષા સાથે.",
        "booster_crop_lbl": "પાક પસંદ કરો:",
        "booster_age_lbl": "પાકની ઉંમર (દિવસોમાં):",
        "booster_goal_lbl": "મુખ્ય લક્ષ્ય:",
        "booster_photo_lbl": "પાકનો ફોટો (વૈકલ્પિક — ઉંમર/લીલાશ ચકાસવા માટે)",
        "booster_btn": "⚡ પ્રાકૃતિક બૂસ્ટર પ્લાન તૈયાર કરો",
        "ai_disclaimer_title": "⚠️ મહત્વની નોંધ (AI માર્ગદર્શન):",
        "ai_disclaimer_text": "અહીં આપેલા તમામ પરિણામો અને રિપોર્ટ એડવાન્સ આર્ટિફિશિયલ ઇન્ટેલિજન્સ (AI) ના ઉપયોગથી તૈયાર કરવામાં આવ્યા છે. આ ખેડૂતોને પ્રાથમિક માર્ગદર્શન અને સાચી દિશા આપવા માટે છે; વધુ ચોકસાઈ અને ગંભીર પરિસ્થિતિમાં સ્થાનિક કૃષિ નિષ્ણાત અથવા કૃષિ વિજ્ઞાન કેન્દ્ર (KVK) ની સલાહ અવશ્ય લેવી."
    },
    "hi": {
        "app_brand": "🛡️ AI कृषि कवच",
        "app_tagline": "प्राकृतिक पहल से फसल, प्रकृति और पैसों का रक्षक",
        "school_name": "श्री चित्रासर प्राथमिक शाला",
        "school_addr": "मु. चित्रासर, ता. खेड़ा, जिला खेड़ा",
        "fair_title": "जिला स्तरीय विज्ञान, गणित और पर्यावरण प्रदर्शनी : 2026-27",
        "venue": "📍 स्थान: कठलाल",
        "main_topic_lbl": "मुख्य विषय:",
        "main_topic": "टिकाऊ और विकसित भारत के लिए विज्ञान, प्रौद्योगिकी और नवाचार",
        "students_lbl": "👨‍🎓 बाल वैज्ञानिक:",
        "student1": "1. मेघाबेन दशरथभाई सोढापरमार",
        "student2": "2. डिम्पलबेन कानजीभाई ठाकोर",
        "guide_lbl": "👨‍🏫 मार्गदर्शक शिक्षक:",
        "guide_name": "चेयुषभाई एन पटेल",
        "loc": "📍 लाइव लोकेशन:",
        "gps_hint": "📡 सटीक लाइव GPS (अक्षांश-देशांतर) ट्रैक करने के लिए बटन पर क्लिक करें:",
        "gps_coords_lbl": "🛰️ सटीक GPS लॉक — अक्षांश (Lat):",
        "gps_lon_lbl": "देशांतर (Lon):",
        "manual_loc_ph": "यदि लोकेशन में सुधार करना हो तो यहाँ लिखें:",
        "seed_title": "🌱 बुवाई की शुरुआत: प्राकृतिक बीज कोटिंग",
        "seed_sub": "प्राकृतिक बीज कोटिंग और उसकी विधि — बीज को फफूंद, जड़ सड़न और मिट्टी के कीटों से बचाने व मजबूत अंकुरण के लिए फसल चुनें:",
        "seed_crop_lbl": "बुवाई की फसल चुनें:",
        "seed_kg_lbl": "बीज कितने किलो है?",
        "seed_btn": "🌱 प्राकृतिक बीज कोटिंग की विधि देखें",
        "seed_yt_btn": "▶️ बीजामृत से बीज कोटिंग करने की विधि (YouTube)",
        "photo": "📸 फसल/पौधे की फोटो लें (AI रोग निदान)",
        "help": "💡 सर्वोत्तम और सटीक निदान के लिए: बीमार पत्ते (ऊपर और नीचे की तरफ) तथा पूरे पौधे की 2 से 5 साफ फोटो अपलोड करें।",
        "btn_up": "फोटो अपलोड करने के लिए क्लिक करें",
        "btn_scan": "🚀 विश्लेषण करें",
        "scan_msg": "🔍 AI स्कैन कर रहा है...",
        "translate_btn": "🌐 इस रिपोर्ट का हिंदी में अनुवाद करें और सुनें",
        "translating_msg": "🌐 चुनी गई भाषा में रिपोर्ट तैयार हो रही है...",
        "yt_title": "🎥 सुझाई गई प्राकृतिक दवा बनाने की विधि के सीधे YouTube वीडियो",
        "pdf_sec_title": "📄 फोटो सहित संपूर्ण PDF रिपोर्ट (डाउनलोड और WhatsApp शेयर)",
        "pdf_dl_btn": "📄 फोटो सहित रिपोर्ट PDF बनाएं",
        "pdf_share_btn": "📲 फोटो सहित PDF WhatsApp पर शेयर करें",
        "pdf_photo_lbl": "📸 किसान द्वारा अपलोड की गई फसल/पौधे की फोटो",
        "pdf_making": "⏳ फोटो सहित PDF रिपोर्ट तैयार हो रही है...",
        "pdf_done_dl": "✅ PDF रिपोर्ट डाउनलोड हो गई है! अब आप इसे WhatsApp पर भी शेयर कर सकते हैं।",
        "pdf_done_share": "✅ PDF शेयर करने के लिए तैयार है!",
        "pdf_err": "⚠️ PDF लोड हो रहा है — 2 सेकंड बाद फिर क्लिक करें।",
        "dash": "🛠️ किसान/गार्डन हेल्पलाइन डैशबोर्ड",
        "wa": "💬 WhatsApp पर टेक्स्ट शेयर करें",
        "wa_note": "(फोटो सहित भेजने के लिए ऊपर का PDF बटन उपयोग करें)",
        "agro": "📍 नजदीकी एग्रो/नर्सरी स्टोर",
        "call": "📞 किसान कॉल सेंटर",
        "pm": "🌾 फसल बीमा योजना",
        "dl": "📝 साधारण टेक्स्ट रिपोर्ट (.txt) सेव करें",
        "audio": "🔊 ऑडियो रिपोर्ट सुनें",
        "visitors": "👁️ कुल विज़िटर:",
        "soil_q_title": "🌱 क्या आप अपनी मिट्टी की नमी (Soil Moisture) भी जानना चाहते हैं?",
        "soil_q_desc": "दवा या प्राकृतिक घोल के छिड़काव की जानकारी तो मिल गई, लेकिन यदि आप <b>सैटेलाइट डेटा + मिट्टी की फोटो</b> दें तो मिट्टी की नमी का अनुमान भी मिल सकता है — जिससे <b>छिड़काव की सटीकता (Spray Accuracy)</b> बेहतर समझ आती है। (यह विकल्प वैकल्पिक है)",
        "soil_exp": "🛰️📸 मिट्टी की नमी (Satellite + मिट्टी की फोटो) जांचें",
        "soil_up": "खेत की मिट्टी की फोटो अपलोड करें",
        "soil_btn": "🌱 मिट्टी नमी और छिड़काव सटीकता जानें",
        "npk_title": "🧪 लक्षण और फसल अनुसार NPK समझ व प्राकृतिक उपाय",
        "npk_sub": "बिना फोटो और API लागत के: फसल और दिखने वाले लक्षण चुनें — किस तत्व (N, P या K) की अधिक आवश्यकता है और कौन से प्राकृतिक उपाय उपयुक्त हैं तुरंत जानें।",
        "npk_crop_lbl": "फसल चुनें:",
        "npk_sym_lbl": "फसल/पौधे में दिखने वाले मुख्य लक्षण:",
        "npk_btn": "🧪 NPK समझ और प्राकृतिक उपाय देखें",
        "booster_title": "🚀 रोग प्रतिरोधक शक्तिवर्धक और उत्पादन बूस्टर",
        "booster_sub": "केवल प्राकृतिक उपाय (2 से 3 सर्वश्रेष्ठ विकल्प): फसल की उम्र (दिनों) के अनुसार रोग प्रतिरोधक क्षमता और उत्पादन बूस्टर योजना — 15-लीटर पंप/1-बीघा माप, मौसम और पशु सुरक्षा सहित।",
        "booster_crop_lbl": "फसल चुनें:",
        "booster_age_lbl": "फसल की उम्र (दिनों में):",
        "booster_goal_lbl": "मुख्य लक्ष्य:",
        "booster_photo_lbl": "फसल की फोटो (वैकल्पिक — उम्र/हरियाली जांचने के लिए)",
        "booster_btn": "⚡ प्राकृतिक बूस्टर योजना तैयार करें",
        "ai_disclaimer_title": "⚠️ महत्वपूर्ण सूचना (AI मार्गदर्शन):",
        "ai_disclaimer_text": "यहाँ दिए गए सभी परिणाम और रिपोर्ट एडवांस आर्टिफिशियल इंटेलिजेंस (AI) के उपयोग से तैयार किए गए हैं। यह प्रारंभिक मार्गदर्शन के लिए है; अधिक सटीकता और गंभीर स्थिति में स्थानीय कृषि विशेषज्ञ या कृषि विज्ञान केंद्र (KVK) की सलाह अवश्य लें।"
    },
    "en": {
        "app_brand": "🛡️ AI Krushi Kavach",
        "app_tagline": "Protecting Crops, Nature & Money Through Natural Farming",
        "school_name": "Shri Chitrasar Primary School",
        "school_addr": "Mo. Chitrasar, Tal. Kheda, Dist. Kheda",
        "fair_title": "District-Level Science, Mathematics & Environment Exhibition : 2026-27",
        "venue": "📍 Venue: Kathlal",
        "main_topic_lbl": "Main Theme:",
        "main_topic": "Science, Technology and Innovation for a Sustainable and Developed India",
        "students_lbl": "👨‍🎓 Young Scientists:",
        "student1": "1. Meghaben Dashrathbhai Sodhaparmar",
        "student2": "2. Dimpalben Kanjibhai Thakor",
        "guide_lbl": "👨‍🏫 Guide Teacher:",
        "guide_name": "Cheyushbhai N Patel",
        "loc": "📍 Live Location:",
        "gps_hint": "📡 Tap the button to track exact live GPS coordinates (Lat/Lon):",
        "gps_coords_lbl": "🛰️ Exact GPS Locked — Latitude:",
        "gps_lon_lbl": "Longitude:",
        "manual_loc_ph": "Edit location manually if needed:",
        "seed_title": "🌱 Pre-Sowing: Natural Seed Coating",
        "seed_sub": "Natural seed coating and method — select your crop to protect seeds from soil fungus, root rot, and soil pests while boosting germination:",
        "seed_crop_lbl": "Select Crop to Sow:",
        "seed_kg_lbl": "Seed Quantity (kg):",
        "seed_btn": "🌱 View Natural Seed Coating Method",
        "seed_yt_btn": "▶️ How to Do Beejamrut Seed Coating (YouTube)",
        "photo": "📸 Take Crop/Plant Photo (AI Disease Diagnosis)",
        "help": "💡 For best accuracy: Upload 2 to 5 clear photos of affected leaves (top & underside) and the whole plant.",
        "btn_up": "Click here to upload photo",
        "btn_scan": "🚀 Analyze Plant",
        "scan_msg": "🔍 AI is scanning...",
        "translate_btn": "🌐 Translate this report to English & Listen",
        "translating_msg": "🌐 Translating report to selected language...",
        "yt_title": "🎥 Direct YouTube Videos for Recommended Natural Remedies",
        "pdf_sec_title": "📄 Complete PDF Report with Photo (Download & WhatsApp Share)",
        "pdf_dl_btn": "📄 Generate PDF Report with Photo",
        "pdf_share_btn": "📲 Share PDF Report on WhatsApp",
        "pdf_photo_lbl": "📸 Uploaded Crop/Plant Photo",
        "pdf_making": "⏳ Generating PDF report with photo...",
        "pdf_done_dl": "✅ PDF report downloaded! You can now share it on WhatsApp.",
        "pdf_done_share": "✅ PDF ready to share!",
        "pdf_err": "⚠️ PDF engine loading — please click again in 2 seconds.",
        "dash": "🛠️ Farmer/Garden Helpline Dashboard",
        "wa": "💬 Share Text on WhatsApp",
        "wa_note": "(Use the PDF button above to send with photo)",
        "agro": "📍 Nearby Agro/Nursery Store",
        "call": "📞 Kisan Call Center",
        "pm": "🌾 Crop Insurance (PMFBY)",
        "dl": "📝 Save Plain Text Report (.txt)",
        "audio": "🔊 Listen to Audio Report",
        "visitors": "👁️ Total Visitors:",
        "soil_q_title": "🌱 Would you also like to check your Soil Moisture?",
        "soil_q_desc": "You already have the remedy and spraying guidance, and if you provide <b>Satellite Data + Soil Photo</b>, you can also estimate soil moisture — helping understand <b>Spray Accuracy</b> better. (This option is optional)",
        "soil_exp": "🛰️📸 Check Soil Moisture (Satellite + Soil Photo)",
        "soil_up": "Upload a photo of farm soil",
        "soil_btn": "🌱 Check Soil Moisture & Spray Accuracy",
        "npk_title": "🧪 Symptom & Crop-Based NPK Insight and Natural Remedies",
        "npk_sub": "Zero extra photo/API cost: Select crop and visible symptoms to see which nutrient (N, P, or K) needs more focus and which natural remedies fit best.",
        "npk_crop_lbl": "Select Crop:",
        "npk_sym_lbl": "Main Symptoms Seen on Crop/Plant:",
        "npk_btn": "🧪 View NPK Insight & Natural Remedies",
        "booster_title": "🚀 Immunity & Yield Booster",
        "booster_sub": "Natural remedies only (2 to 3 best options): Crop-age (days) based immunity and yield booster plan with 15L pump / 1-Bigha measurements, weather, and livestock safety.",
        "booster_crop_lbl": "Select Crop:",
        "booster_age_lbl": "Crop Age (in Days):",
        "booster_goal_lbl": "Main Goal:",
        "booster_photo_lbl": "Crop Photo (Optional — to check age/greenness)",
        "booster_btn": "⚡ Generate Natural Booster Plan",
        "ai_disclaimer_title": "⚠️ Important Note (AI Guidance):",
        "ai_disclaimer_text": "All results and reports shown here are generated using advanced Artificial Intelligence (AI) for primary farmer guidance. For higher accuracy and severe field conditions, please consult a local agriculture expert or Krishi Vigyan Kendra (KVK)."
    },
    "mr": {
        "app_brand": "🛡️ AI कृषी कवच",
        "app_tagline": "नैसर्गिक शेतीतून पीक, निसर्ग आणि पैशाचे रक्षण",
        "loc": "📍 लाईव्ह लोकेशन:",
        "seed_title": "🌱 पेरणीपूर्वी: नैसर्गिक बीज प्रक्रिया (बीज कोटिंग)",
        "seed_btn": "🌱 नैसर्गिक बीज कोटिंगची पद्धत पहा",
        "photo": "📸 पीक/झाडाचा फोटो घ्या (AI रोग निदान)",
        "btn_scan": "🚀 विश्लेषण करा",
        "scan_msg": "🔍 AI तपासणी करत आहे...",
        "translate_btn": "🌐 हा अहवाल मराठीत भाषांतरित करा आणि ऐका",
        "yt_title": "🎥 सुचवलेल्या नैसर्गिक उपायांसाठी थेट YouTube व्हिडिओ",
        "pdf_sec_title": "📄 फोटोसह संपूर्ण PDF अहवाल (डाउनलोड आणि WhatsApp शेअर)",
        "pdf_dl_btn": "📄 फोटोसह PDF अहवाल तयार करा",
        "pdf_share_btn": "📲 फोटोसह PDF WhatsApp वर शेअर करा",
        "pdf_photo_lbl": "📸 शेतकऱ्याने अपलोड केलेला पीक/झाडाचा फोटो",
        "audio": "🔊 ऑडिओ अहवाल ऐका",
        "npk_title": "🧪 लक्षणे आणि पिकानुसार NPK माहिती व नैसर्गिक उपाय",
        "npk_btn": "🧪 NPK माहिती आणि नैसर्गिक उपाय पहा",
        "booster_title": "🚀 रोगप्रतिकारक शक्तीवर्धक आणि उत्पादन बूस्टर",
        "booster_btn": "⚡ नैसर्गिक बूस्टर योजना तयार करा",
        "ai_disclaimer_title": "⚠️ महत्त्वाची सूचना (AI मार्गदर्शन):",
        "ai_disclaimer_text": "येथे दिलेले सर्व निष्कर्ष आणि अहवाल प्रगत कृत्रिम बुद्धिमत्तेच्या (AI) मदतीने प्राथमिक मार्गदर्शनासाठी तयार केले आहेत. अधिक अचूकतेसाठी स्थानिक कृषी तज्ञ किंवा कृषी विज्ञान केंद्राचा (KVK) सल्ला नक्की घ्या."
    },
    "pa": {
        "app_brand": "🛡️ AI ਕ੍ਰਿਸ਼ੀ ਕਵਚ",
        "app_tagline": "ਕੁਦਰਤੀ ਖੇਤੀ ਨਾਲ ਫ਼ਸਲ, ਕੁਦਰਤ ਅਤੇ ਪੈਸੇ ਦੀ ਰੱਖਿਆ",
        "loc": "📍 ਲਾਈਵ ਲੋਕੇਸ਼ਨ:",
        "seed_title": "🌱 ਬਿਜਾਈ ਤੋਂ ਪਹਿਲਾਂ: ਕੁਦਰਤੀ ਬੀਜ ਕੋਟਿੰਗ",
        "seed_btn": "🌱 ਕੁਦਰਤੀ ਬੀਜ ਕੋਟਿੰਗ ਦਾ ਤਰੀਕਾ ਵੇਖੋ",
        "photo": "📸 ਫ਼ਸਲ/ਪੌਦੇ ਦੀ ਫੋਟੋ ਲਓ (AI ਰੋਗ ਜਾਂਚ)",
        "btn_scan": "🚀 ਵਿਸ਼ਲੇਸ਼ਣ ਕਰੋ",
        "scan_msg": "🔍 AI ਜਾਂਚ ਕਰ ਰਿਹਾ ਹੈ...",
        "translate_btn": "🌐 ਇਸ ਰਿਪੋਰਟ ਦਾ ਪੰਜਾਬੀ ਵਿੱਚ ਅਨੁਵਾਦ ਕਰੋ ਅਤੇ ਸੁਣੋ",
        "yt_title": "🎥 ਸੁਝਾਏ ਕੁਦਰਤੀ ਉਪਾਅ ਬਣਾਉਣ ਦੇ ਸਿੱਧੇ YouTube ਵੀਡੀਓ",
        "pdf_sec_title": "📄 ਫੋਟੋ ਸਮੇਤ ਪੂਰੀ PDF ਰਿਪੋਰਟ (ਡਾਊਨਲੋਡ ਅਤੇ WhatsApp ਸ਼ੇਅਰ)",
        "pdf_dl_btn": "📄 ਫੋਟੋ ਸਮੇਤ PDF ਰਿਪੋਰਟ ਬਣਾਓ",
        "pdf_share_btn": "📲 ਫੋਟੋ ਸਮੇਤ PDF WhatsApp 'ਤੇ ਸ਼ੇਅਰ ਕਰੋ",
        "pdf_photo_lbl": "📸 ਕਿਸਾਨ ਵੱਲੋਂ ਅਪਲੋਡ ਕੀਤੀ ਫ਼ਸਲ ਦੀ ਫੋਟੋ",
        "audio": "🔊 ਆਡੀਓ ਰਿਪੋਰਟ ਸੁਣੋ",
        "npk_title": "🧪 ਲੱਛਣਾਂ ਅਤੇ ਫ਼ਸਲ ਅਨੁਸਾਰ NPK ਜਾਣਕਾਰੀ ਅਤੇ ਕੁਦਰਤੀ ਉਪਾਅ",
        "npk_btn": "🧪 NPK ਜਾਣਕਾਰੀ ਅਤੇ ਕੁਦਰਤੀ ਉਪਾਅ ਵੇਖੋ",
        "booster_title": "🚀 ਰੋਗ-ਪ੍ਰਤੀਰੋਧਕ ਸ਼ਕਤੀ ਅਤੇ ਝਾੜ ਬੂਸਟਰ",
        "booster_btn": "⚡ ਕੁਦਰਤੀ ਬੂਸਟਰ ਪਲਾਨ ਤਿਆਰ ਕਰੋ",
        "ai_disclaimer_title": "⚠️ ਮਹੱਤਵਪੂਰਨ ਨੋਟ (AI ਮਾਰਗਦਰਸ਼ਨ):",
        "ai_disclaimer_text": "ਇੱਥੇ ਦਿੱਤੀ ਗਈ ਸਾਰੀ ਜਾਣਕਾਰੀ ਅਤੇ ਰਿਪੋਰਟ ਐਡਵਾਂਸ ਆਰਟੀਫਿਸ਼ੀਅਲ ਇੰਟੈਲੀਜੈਂਸ (AI) ਰਾਹੀਂ ਮੁੱਢਲੇ ਮਾਰਗਦਰਸ਼ਨ ਲਈ ਤਿਆਰ ਕੀਤੀ ਗਈ ਹੈ। ਵਧੇਰੇ ਸਹੀ ਜਾਣਕਾਰੀ ਲਈ ਖੇਤੀਬਾੜੀ ਮਾਹਿਰ ਜਾਂ KVK ਦੀ ਸਲਾਹ ਜ਼ਰੂਰ ਲਓ।"
    },
    "bn": {
        "app_brand": "🛡️ AI কৃষি কবচ",
        "app_tagline": "প্রাকৃতিক কৃষির মাধ্যমে ফসল, প্রকৃতি ও অর্থের রক্ষক",
        "loc": "📍 লাইভ লোকেশন:",
        "seed_title": "🌱 বপনের আগে: প্রাকৃতিক বীজ কোটিং",
        "seed_btn": "🌱 প্রাকৃতিক বীজ কোটিংয়ের পদ্ধতি দেখুন",
        "photo": "📸 ফসল/গাছের ছবি তুলুন (AI রোগ নির্ণয়)",
        "btn_scan": "🚀 বিশ্লেষণ করুন",
        "scan_msg": "🔍 AI স্ক্যান করছে...",
        "translate_btn": "🌐 এই রিপোর্টটি বাংলায় অনুবাদ করুন এবং শুনুন",
        "yt_title": "🎥 প্রস্তাবিত প্রাকৃতিক প্রতিকার তৈরির সরাসরি YouTube ভিডিও",
        "pdf_sec_title": "📄 ছবি সহ সম্পূর্ণ PDF রিপোর্ট (ডাউনলোড ও WhatsApp শেয়ার)",
        "pdf_dl_btn": "📄 ছবি সহ PDF রিপোর্ট তৈরি করুন",
        "pdf_share_btn": "📲 ছবি সহ PDF WhatsApp-এ শেয়ার করুন",
        "pdf_photo_lbl": "📸 কৃষকের আপলোড করা ফসলের ছবি",
        "audio": "🔊 অডিও রিপোর্ট শুনুন",
        "npk_title": "🧪 লক্ষণ ও ফসল অনুযায়ী NPK ধারণা ও প্রাকৃতিক প্রতিকার",
        "npk_btn": "🧪 NPK ধারণা ও প্রাকৃতিক প্রতিকার দেখুন",
        "booster_title": "🚀 রোগ প্রতিরোধ ক্ষমতা ও ফলন বুস্টার",
        "booster_btn": "⚡ প্রাকৃতিক বুস্টার প্ল্যান তৈরি করুন",
        "ai_disclaimer_title": "⚠️ গুরুত্বপূর্ণ নোট (AI নির্দেশিকা):",
        "ai_disclaimer_text": "এখানে প্রদত্ত সমস্ত ফলাফল এবং রিপোর্ট অ্যাডভান্সড আর্টিফিশিয়াল ইন্টেলিজেন্স (AI) ব্যবহার করে প্রাথমিক নির্দেশনার জন্য তৈরি করা হয়েছে। আরও সঠিক তথ্যের জন্য স্থানীয় কৃষি বিশেষজ্ঞ বা KVK-এর পরামর্শ নিন।"
    },
    "ta": {
        "app_brand": "🛡️ AI கிருஷி கவசம்",
        "app_tagline": "இயற்கை விவசாயத்தால் பயிர், இயற்கை மற்றும் பணத்தைக் காப்போம்",
        "loc": "📍 நேரடி இடம்:",
        "seed_title": "🌱 விதைப்புக்கு முன்: இயற்கை விதை நேர்த்தி",
        "seed_btn": "🌱 இயற்கை விதை நேர்த்தி முறையைப் பார்க்கவும்",
        "photo": "📸 பயிர்/செடி புகைப்படம் எடுக்கவும் (AI நோய் கண்டறிதல்)",
        "btn_scan": "🚀 ஆய்வு செய்க",
        "scan_msg": "🔍 AI ஆய்வு செய்கிறது...",
        "translate_btn": "🌐 இந்த அறிக்கையை தமிழில் மொழிபெயர்த்து கேளுங்கள்",
        "yt_title": "🎥 பரிந்துரைக்கப்பட்ட இயற்கை மருந்து YouTube வீடியோக்கள்",
        "pdf_sec_title": "📄 புகைப்படத்துடன் முழுமையான PDF அறிக்கை",
        "pdf_dl_btn": "📄 புகைப்படத்துடன் PDF உருவாக்கவும்",
        "pdf_share_btn": "📲 PDF-ஐ WhatsApp-இல் பகிரவும்",
        "pdf_photo_lbl": "📸 பதிவேற்றப்பட்ட பயிர் புகைப்படம்",
        "audio": "🔊 ஆடியோ அறிக்கையைக் கேளுங்கள்",
        "npk_title": "🧪 அறிகுறிகள் மற்றும் பயிர் வாரியான NPK & இயற்கை தீர்வு",
        "npk_btn": "🧪 NPK தகவல் மற்றும் இயற்கை தீர்வு காண்க",
        "booster_title": "🚀 நோய் எதிர்ப்பு மற்றும் மகசூல் பூஸ்டர்",
        "booster_btn": "⚡ இயற்கை பூஸ்டர் திட்டம் உருவாக்கவும்",
        "ai_disclaimer_title": "⚠️ முக்கிய குறிப்பு (AI வழிகாட்டுதல்):",
        "ai_disclaimer_text": "இங்கு வழங்கப்படும் அனைத்து முடிவுகளும் மேம்பட்ட செயற்கை நுண்ணறிவு (AI) மூலம் முதன்மை வழிகாட்டுதலுக்காக உருவாக்கப்பட்டவை. கூடுதல் துல்லியத்திற்கு உள்ளூர் வேளாண் நிபுணர் அல்லது KVK-ஐ அணுகவும்."
    },
    "te": {
        "app_brand": "🛡️ AI కృషి కవచ్",
        "app_tagline": "సహజ వ్యవసాయంతో పంట, ప్రకృతి మరియు డబ్బు రక్షణ",
        "loc": "📍 లైవ్ లొకేషన్:",
        "seed_title": "🌱 విత్తడానికి ముందు: సహజ విత్తన కోటింగ్",
        "seed_btn": "🌱 సహజ విత్తన కోటింగ్ విధానం చూడండి",
        "photo": "📸 పంట/మొక్క ఫోటో తీయండి (AI వ్యాధి నిర్ధారణ)",
        "btn_scan": "🚀 విశ్లేషించండి",
        "scan_msg": "🔍 AI స్కాన్ చేస్తోంది...",
        "translate_btn": "🌐 ఈ నివేదికను తెలుగులో అనువదించి వినండి",
        "yt_title": "🎥 సూచించిన సహజ మందుల YouTube వీడియోలు",
        "pdf_sec_title": "📄 ఫోటోతో పూర్తి PDF నివేదిక",
        "pdf_dl_btn": "📄 ఫోటోతో PDF నివేదిక తయారు చేయండి",
        "pdf_share_btn": "📲 PDF ను WhatsApp లో షేర్ చేయండి",
        "pdf_photo_lbl": "📸 అప్‌లోడ్ చేసిన పంట ఫోటో",
        "audio": "🔊 ఆడియో నివేదిక వినండి",
        "npk_title": "🧪 లక్షణాలు మరియు పంట ఆధారిత NPK & సహజ నివారణ",
        "npk_btn": "🧪 NPK సమాచారం మరియు సహజ నివారణ చూడండి",
        "booster_title": "🚀 రోగనిరోధక శక్తి & దిగుబడి బూస్టర్",
        "booster_btn": "⚡ సహజ బూస్టర్ ప్లాన్ తయారు చేయండి",
        "ai_disclaimer_title": "⚠️ ముఖ్య గమనిక (AI మార్గదర్శనం):",
        "ai_disclaimer_text": "ఇక్కడ ఇచ్చిన ఫలితాలు మరియు నివేదికలు అడ్వాన్స్‌డ్ AI సహాయంతో ప్రాథమిక మార్గదర్శనం కోసం రూపొందించబడ్డాయి. మరింత ఖచ్చితత్వం కోసం స్థానిక వ్యవసాయ నిపుణులు లేదా KVK సలహా తీసుకోండి."
    },
    "kn": {
        "app_brand": "🛡️ AI ಕೃಷಿ ಕವಚ",
        "app_tagline": "ನೈಸರ್ಗಿಕ ಕೃಷಿಯಿಂದ ಬೆಳೆ, ಪ್ರಕೃತಿ ಮತ್ತು ಹಣದ ರಕ್ಷಣೆ",
        "loc": "📍 ಲೈವ್ ಸ್ಥಳ:",
        "seed_title": "🌱 ಬಿತ್ತನೆಗೂ ಮುನ್ನ: ನೈಸರ್ಗಿಕ ಬೀಜೋಪಚಾರ",
        "seed_btn": "🌱 ನೈಸರ್ಗಿಕ ಬೀಜೋಪಚಾರ ವಿಧಾನ ನೋಡಿ",
        "photo": "📸 ಬೆಳೆ/ಸಸ್ಯದ ಫೋಟೋ ತೆಗೆಯಿರಿ (AI ರೋಗ ಪತ್ತೆ)",
        "btn_scan": "🚀 ವಿಶ್ಲೇಷಿಸಿ",
        "scan_msg": "🔍 AI ಸ್ಕ್ಯಾನ್ ಮಾಡುತ್ತಿದೆ...",
        "translate_btn": "🌐 ಈ ವರದಿಯನ್ನು ಕನ್ನಡಕ್ಕೆ ಅನುವಾದಿಸಿ ಮತ್ತು ಕೇಳಿ",
        "yt_title": "🎥 ಸೂಚಿಸಿದ ನೈಸರ್ಗಿಕ ಪರಿಹಾರಗಳ YouTube ವೀಡಿಯೊಗಳು",
        "pdf_sec_title": "📄 ಫೋಟೋ ಸಹಿತ ಸಂಪೂರ್ಣ PDF ವರದಿ",
        "pdf_dl_btn": "📄 ಫೋಟೋ ಸಹಿತ PDF ವರದಿ ತಯಾರಿಸಿ",
        "pdf_share_btn": "📲 PDF ಅನ್ನು WhatsApp ನಲ್ಲಿ ಹಂಚಿಕೊಳ್ಳಿ",
        "pdf_photo_lbl": "📸 ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಬೆಳೆ ಫೋಟೋ",
        "audio": "🔊 ಆಡಿಯೋ ವರದಿ ಕೇಳಿ",
        "npk_title": "🧪 ಲಕ್ಷಣಗಳು ಮತ್ತು ಬೆಳೆ ಆಧಾರಿತ NPK & ನೈಸರ್ಗಿಕ ಪರಿಹಾರ",
        "npk_btn": "🧪 NPK ಮಾಹಿತಿ ಮತ್ತು ನೈಸರ್ಗಿಕ ಪರಿಹಾರ ನೋಡಿ",
        "booster_title": "🚀 ರೋಗನಿರೋಧಕ ಶಕ್ತಿ ಮತ್ತು ಇಳುವರಿ ಬೂಸ್ಟರ್",
        "booster_btn": "⚡ ನೈಸರ್ಗಿಕ ಬೂಸ್ಟರ್ ಪ್ಲಾನ್ ರಚಿಸಿ",
        "ai_disclaimer_title": "⚠️ ಪ್ರಮುಖ ಸೂಚನೆ (AI ಮಾರ್ಗದರ್ಶನ):",
        "ai_disclaimer_text": "ಇಲ್ಲಿ ನೀಡಿರುವ ಎಲ್ಲಾ ಫಲಿತಾಂಶಗಳು ಮತ್ತು ವರದಿಗಳನ್ನು ಅಡ್ವಾನ್ಸ್ಡ್ AI ಮೂಲಕ ಪ್ರಾಥಮಿಕ ಮಾರ್ಗದರ್ಶನಕ್ಕಾಗಿ ಸಿದ್ಧಪಡಿಸಲಾಗಿದೆ. ಹೆಚ್ಚಿನ ನಿಖರತೆಗಾಗಿ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರು ಅಥವಾ KVK ಸಲಹೆ ಪಡೆಯಿರಿ."
    },
    "ml": {
        "app_brand": "🛡️ AI കൃഷി കവച്",
        "app_tagline": "പ്രകൃതിദത്ത കൃഷിയിലൂടെ വിള, പ്രകൃതി, പണം എന്നിവയുടെ സംരക്ഷണം",
        "loc": "📍 ലൈവ് ലൊക്കേഷൻ:",
        "seed_title": "🌱 വിതയ്ക്കുന്നതിന് മുമ്പ്: പ്രകൃതിദത്ത വിത്ത് പരിചരണം",
        "seed_btn": "🌱 പ്രകൃതിദത്ത വിത്ത് കോട്ടിംഗ് രീതി കാണുക",
        "photo": "📸 വിള/ചെടിയുടെ ഫോട്ടോ എടുക്കുക (AI രോഗനിർണയം)",
        "btn_scan": "🚀 വിശകലനം ചെയ്യുക",
        "scan_msg": "🔍 AI സ്കാൻ ചെയ്യുന്നു...",
        "translate_btn": "🌐 ഈ റിപ്പോർട്ട് മലയാളത്തിലേക്ക് വിവർത്തനം ചെയ്ത് കേൾക്കുക",
        "yt_title": "🎥 നിർദ്ദേശിച്ച പ്രകൃതിദത്ത പ്രതിവിധികളുടെ YouTube വീഡിയോകൾ",
        "pdf_sec_title": "📄 ഫോട്ടോ സഹിതമുള്ള പൂർണ്ണ PDF റിപ്പോർട്ട്",
        "pdf_dl_btn": "📄 ഫോട്ടോ സഹിതം PDF റിപ്പോർട്ട് നിർമ്മിക്കുക",
        "pdf_share_btn": "📲 PDF WhatsApp-ൽ ഷെയർ ചെയ്യുക",
        "pdf_photo_lbl": "📸 അപ്‌ലോഡ് ചെയ്ത വിളയുടെ ഫോട്ടോ",
        "audio": "🔊 ഓഡിയോ റിപ്പോർട്ട് കേൾക്കുക",
        "npk_title": "🧪 ലക്ഷണങ്ങളും വിളയും അനുസരിച്ച് NPK & പ്രകൃതിദത്ത പരിഹാരം",
        "npk_btn": "🧪 NPK വിവരവും പ്രകൃതിദത്ത പരിഹാരവും കാണുക",
        "booster_title": "🚀 പ്രതിരോധശേഷിയും വിളവ് ബൂസ്റ്ററും",
        "booster_btn": "⚡ പ്രകൃതിദത്ത ബൂസ്റ്റർ പ്ലാൻ തയ്യാറാക്കുക",
        "ai_disclaimer_title": "⚠️ പ്രധാന കുറിപ്പ് (AI മാർഗ്ഗനിർദ്ദേശം):",
        "ai_disclaimer_text": "ഇവിടെ നൽകിയിരിക്കുന്ന ഫലങ്ങളും റിപ്പോർട്ടുകളും പ്രാഥമിക മാർഗ്ഗനിർദ്ദേശത്തിനായി AI ഉപയോഗിച്ച് തയ്യാറാക്കിയതാണ്. കൂടുതൽ കൃത്യതയ്ക്കായി കൃഷി വിദഗ്ധരെയോ KVK-യെയോ സമീപിക്കുക."
    },
    "or": {
        "app_brand": "🛡️ AI କୃଷି କବଚ",
        "app_tagline": "ପ୍ରାକୃତିକ କୃଷି ଦ୍ୱାରା ଫସଲ, ପ୍ରକୃତି ଓ ଅର୍ଥର ସୁରକ୍ଷା",
        "loc": "📍 ଲାଇଭ୍ ଲୋକେସନ୍:",
        "seed_title": "🌱 ବୁଣିବା ପୂର୍ବରୁ: ପ୍ରାକୃତିକ ବିହନ ବିଶୋଧନ",
        "seed_btn": "🌱 ପ୍ରାକୃତିକ ବିହନ କୋଟିଂ ପ୍ରଣାଳୀ ଦେଖନ୍ତୁ",
        "photo": "📸 ଫସଲ/ଗଛର ଫଟୋ ନିଅନ୍ତୁ (AI ରୋଗ ଚିହ୍ନଟ)",
        "btn_scan": "🚀 ବିଶ୍ଳେଷଣ କରନ୍ତୁ",
        "scan_msg": "🔍 AI ସ୍କାନ୍ କରୁଛି...",
        "translate_btn": "🌐 ଏହି ରିପୋର୍ଟକୁ ଓଡ଼ିଆରେ ଅନୁବାଦ କରନ୍ତୁ",
        "yt_title": "🎥 ପ୍ରାକୃତିକ ଉପାୟ ପ୍ରସ୍ତୁତିର ସିଧାସଳଖ YouTube ଭିଡିଓ",
        "pdf_sec_title": "📄 ଫଟୋ ସହିତ ସମ୍ପୂର୍ଣ୍ଣ PDF ରିପୋର୍ଟ",
        "pdf_dl_btn": "📄 ଫଟୋ ସହିତ PDF ରିପୋର୍ଟ ତିଆରି କରନ୍ତୁ",
        "pdf_share_btn": "📲 PDF କୁ WhatsApp ରେ ସେୟାର କରନ୍ତୁ",
        "pdf_photo_lbl": "📸 ଅପଲୋଡ୍ ହୋଇଥିବା ଫସଲର ଫଟୋ",
        "audio": "🔊 ଅଡିଓ ରିପୋର୍ଟ ଶୁଣନ୍ତୁ",
        "npk_title": "🧪 ଲକ୍ଷଣ ଏବଂ ଫସଲ ଅନୁଯାୟୀ NPK ଓ ପ୍ରାକୃତିକ ଉପାୟ",
        "npk_btn": "🧪 NPK ସୂଚନା ଏବଂ ପ୍ରାକୃତିକ ଉପାୟ ଦେଖନ୍ତୁ",
        "booster_title": "🚀 ରୋଗ ପ୍ରତିରୋଧକ ଶକ୍ତି ଓ ଉତ୍ପାଦନ ବୁଷ୍ଟର",
        "booster_btn": "⚡ ପ୍ରାକୃତିକ ବୁଷ୍ଟର ପ୍ଲାନ୍ ପ୍ରସ୍ତୁତ କରନ୍ତୁ",
        "ai_disclaimer_title": "⚠️ ଗୁରୁତ୍ୱପୂର୍ଣ୍ଣ ସୂଚନା (AI ମାର୍ଗଦର୍ଶନ):",
        "ai_disclaimer_text": "ଏଠାରେ ଦିଆଯାଇଥିବା ସମସ୍ତ ଫଳାଫଳ ପ୍ରାଥମିକ ମାର୍ଗଦର୍ଶନ ପାଇଁ AI ଦ୍ୱାରା ପ୍ରସ୍ତୁତ। ଅଧିକ ସଠିକତା ପାଇଁ ସ୍ଥାନୀୟ କୃଷି ବିଶେଷଜ୍ଞ କିମ୍ବା KVK ର ପରାମର୍ଶ ନିଅନ୍ତୁ।"
    }
}
ui = {**ui_dict["en"], **ui_dict.get(target_lang_code, {})}

def render_ai_disclaimer():
    st.markdown(f"""
    <div class="disclaimer-box">
        <b>{ui['ai_disclaimer_title']}</b> {ui['ai_disclaimer_text']}
    </div>
    """, unsafe_allow_html=True)

# --- વિજ્ઞાન મેળાની વિગતો ---
st.markdown(f"""
<div class="info-card">
    <div class="info-title">{ui['school_name']}</div>
    <div class="info-text">{ui['school_addr']}</div>
    <div class="info-highlight">{ui['fair_title']}</div>
    <div class="info-date-venue">{ui['venue']}</div>
    <hr style='border: 1px dashed #e0e0e0; margin: 15px 0;'>
    <div class="info-text"><b>{ui['main_topic_lbl']}</b> {ui['main_topic']}</div>
    <div style="display: flex; justify-content: space-around; flex-wrap: wrap; text-align: left; background: #f9fbe7; padding: 15px; border-radius: 10px; margin-top:15px;">
        <div style="margin-bottom: 10px;"><b>{ui['students_lbl']}</b><br>{ui['student1']}<br>{ui['student2']}</div>
        <div><b>{ui['guide_lbl']}</b><br>{ui['guide_name']}</div>
    </div>
</div>
""", unsafe_allow_html=True)

API_KEY = get_secret("OPENAI_API_KEY", "")
if not API_KEY:
    st.error("⚠️ API Key missing! Add 'OPENAI_API_KEY' in Streamlit secrets.")
    st.stop()

# ==========================================================
# 🌐 જે-તે ભાષા મુજબ શુદ્ધ ખેડૂત શબ્દાવલી નિયમ (ZERO LANGUAGE MIXING)
# ==========================================================
def get_farmer_glossary_rule(lang_code):
    meta = LANG_META.get(lang_code, LANG_META["en"])
    strict_lock = f"""
STRICT SINGLE-LANGUAGE & SCRIPT LOCK (HIGHEST PRIORITY — ZERO MIXING ALLOWED):
- Output EVERY SINGLE WORD (all headings, bullet labels, natural remedy names, ingredients, steps, weather notes, NPK insights, chemical table headers, pack sizes, and safety tips) STRICTLY in **{meta['en']} ({meta['native']})** using **{meta['script']} ONLY**.
- NEVER mix Gujarati, Hindi, or any other regional Indian language script when **{meta['en']}** is selected.
- If any template heading below is shown in English and **{meta['en']}** is NOT English, translate that heading cleanly into **{meta['en']} ({meta['script']})**!
- Use simple, natural, everyday spoken farmer vocabulary in **{meta['en']}** so a rural farmer understands immediately.
- EXPLAIN EVERY SCIENTIFIC / BIO TERM IN SIMPLE BRACKETS in **{meta['en']}**: whenever mentioning bio-inputs like Pseudomonas, Trichoderma viride, Beauveria, Verticillium, or PSB, immediately explain in simple brackets in **{meta['en']}** what it is and that it is available at local agro stores / Krishi Vigyan Kendra (KVK).
"""
    if lang_code == "gu":
        return strict_lock + """
GUJARATI FARMER VOCABULARY ACCURACY (NO MISTRANSLATIONS):
- Cow dung = દેશી ગાયનું તાજું છાણ (ગોબર) — NEVER write "ગાયનું ગંદક", "મળ", or "ગંદકી"!
- Cow urine = દેશી ગાયનું ગૌમૂત્ર | Jaggery = દેશી ગોળ (NEVER write "જીગ્રા" or "જાગરી"!)
- Gram flour / Besan = ચણાનો લોટ (બેસન) | Living soil = શેઢાની જીવંત માટી
- Sour buttermilk = ૭ થી ૧૦ દિવસ જૂની ખાટી છાશ | Neem leaves = લીમડાના લીલા પાન
- Dry ginger powder = સૂંઠ પાવડર | Turmeric = હળદર | Asafoetida = હિંગ
- Jeevamrut reference recipe: ૨૦૦ લિટર પાણી + ૧૦ કિલો દેશી ગાયનું તાજું છાણ + ૫ થી ૧૦ લિટર ગૌમૂત્ર + ૧ થી ૨ કિલો દેશી ગોળ + ૧ થી ૨ કિલો ચણાનો લોટ (બેસન) + ૧ મુઠ્ઠી શેઢાની જીવંત માટી (છાંયડામાં ૪૮ કલાક સવાર-સાંજ હલાવીને કપડાથી ગાળી લેવું).
- Bracket explanation examples: `સ્યુડોમોનાસ (કૃષિ કેન્દ્ર કે એગ્રો દુકાનમાં મળતી કુદરતી જીવાણુ અને ફૂગનાશક દવા)`, `ટ્રાઇકોડર્મા વિરિડી (કૃષિ કેન્દ્ર કે એગ્રો દુકાનમાં મળતી કુદરતી મિત્ર-ફૂગ જે પાકની ખરાબ ફૂગને ખતમ કરે છે)`.
"""
    if lang_code == "hi":
        return strict_lock + """
HINDI FARMER VOCABULARY ACCURACY (PURE DEVANAGARI HINDI ONLY — ZERO GUJARATI WORDS):
- Cow dung = देशी गाय का ताजा गोबर | Cow urine = देशी गाय का गोमूत्र
- Jaggery = देशी गुड़ | Gram flour = चने का बेसन | Living soil = मेड़ की जीवित मिट्टी (बरगद/पीपल के नीचे की मिट्टी)
- Sour buttermilk = 7 से 10 दिन पुरानी खट्टी छाछ | Neem leaves = नीम की हरी पत्तियां
- Dry ginger powder = सोंठ पाउडर | Turmeric = हल्दी | Asafoetida = हींग
- Jeevamrut reference recipe: 200 लीटर पानी + 10 किलो देशी गाय का ताजा गोबर + 5 से 10 लीटर गोमूत्र + 1 से 2 किलो देशी गुड़ + 1 से 2 किलो बेसन + 1 मुट्ठी जीवित मिट्टी (छांव में 48 घंटे सुबह-शाम चलाकर कपड़े से छान लें)।
- Bracket explanation examples: `स्यूडोमोनास (कृषि केंद्र या एग्रो दुकान में मिलने वाली प्राकृतिक जीवाणु व फफूंदनाशक दवा)`, `ट्राइकोडर्मा विरिडी (कृषि केंद्र या एग्रो दुकान में मिलने वाली प्राकृतिक मित्र-फफूंद जो खराब फफूंद को खत्म करती है)`.
"""
    return strict_lock + f"""
NATURAL REMEDY VOCABULARY GUIDANCE FOR {meta['en'].upper()}:
- Use authentic, natural {meta['en']} rural farming words for: fresh desi cow dung, desi cow urine, desi jaggery, gram flour (besan), living soil from under a banyan/peepal tree, 7-10 day old sour buttermilk, fresh neem leaves, dry ginger powder, turmeric, and asafoetida.
- Jeevamrut standard base proportions (write in {meta['en']}): 200L water + 10 kg fresh desi cow dung + 5-10L cow urine + 1-2 kg desi jaggery + 1-2 kg gram flour + 1 handful living soil (ferment 48 hours in shade, stir morning & evening, filter with cotton cloth).
- Write all units (ml, grams, kg, liters, pumps, Bigha) cleanly in {meta['en']} ({meta['script']}).
"""

def translate_block_cached(text_content, target_code, is_html=False):
    if target_code in ("gu", "hi", "en"):
        return text_content
    cache = st.session_state.setdefault("tr_cache", {})
    key = f"{target_code}_{is_html}_{hash(text_content)}"
    if key in cache:
        return cache[key]

    meta = LANG_META[target_code]
    fmt_rule = "Preserve all HTML tags (<b>, <br>, &nbsp;) exactly." if is_html else "Preserve all Markdown formatting (**bold**, bullets, newlines) exactly."
    prompt = (
        f"Translate the following agriculture guidance cleanly into natural farmer-friendly {meta['en']} ({meta['native']}) "
        f"using {meta['script']} ONLY. {fmt_rule} Do not add any extra commentary.\n\n{text_content}"
    )
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
            json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 1200, "temperature": 0.1},
            timeout=25
        )
        if resp.status_code == 200:
            translated = resp.json()["choices"][0]["message"]["content"].strip()
            cache[key] = translated
            return translated
    except Exception:
        pass
    return text_content

def translate_full_report(report_md, target_code):
    meta = LANG_META[target_code]
    prompt = f"""
    Translate the following crop diagnosis report COMPLETELY into natural, pure, farmer-friendly **{meta['en']} ({meta['native']})** using **{meta['script']} ONLY**.
    - Keep ALL Markdown headings (`###`, `####`), bullet points, exact numbers, measurements (15L pump, 1 Bigha = 3 pumps = 45L), and the 5-column chemical comparison Markdown table intact.
    - ZERO mixing of any other Indian language script!
    - On the very last line, output a clean tag with the 3 natural remedy names from Section 2 translated into {meta['en']} ({meta['script']}):
      [YT_SEARCH: <Short Pure Name of Remedy 1> | <Short Pure Name of Remedy 2> | <Short Pure Name of Remedy 3>]

    REPORT TO TRANSLATE:
    {report_md}
    """
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
            json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 4500, "temperature": 0.1},
            timeout=60
        )
        if resp.status_code == 200:
            raw_t = resp.json()["choices"][0]["message"]["content"].strip()
            clean_t, yt_list = extract_and_clean_yt_remedies(raw_t, target_code)
            return clean_t, yt_list
    except Exception:
        pass
    return None, None

# ==========================================================
# 📄 ફોટા સાથેનો પ્રોપર PDF રિપોર્ટ જનરેટર (તમામ ૧૧ લિપિના શુદ્ધ ફોન્ટ સાથે)
# ==========================================================
def prepare_pdf_photo_b64(raw_bytes):
    try:
        if HAS_PIL:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
            img.thumbnail((720, 720))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=78)
            return "image/jpeg", base64.b64encode(buf.getvalue()).decode("utf-8")
    except Exception:
        pass
    return "image/jpeg", base64.b64encode(raw_bytes).decode("utf-8")

def format_inline_md(text):
    escaped = html_lib.escape(text)
    escaped = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', escaped)
    escaped = re.sub(r'\*(.+?)\*', r'<em>\1</em>', escaped)
    return escaped

def markdown_report_to_pdf_html(md_text):
    lines = md_text.splitlines()
    html_parts = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        if line.startswith("|") and "|" in line[1:]:
            table_lines = []
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            if len(table_lines) >= 2:
                headers = [c.strip() for c in table_lines[0].strip("|").split("|")]
                body_start = 2 if re.match(r'^[\|\s:\-]+$', table_lines[1]) else 1
                tbl = ['<table class="pdf-table"><thead><tr>']
                for h in headers:
                    tbl.append(f'<th>{format_inline_md(h)}</th>')
                tbl.append('</tr></thead><tbody>')
                for r_line in table_lines[body_start:]:
                    cells = [c.strip() for c in r_line.strip("|").split("|")]
                    if not any(cells):
                        continue
                    tbl.append('<tr>')
                    for c in cells:
                        tbl.append(f'<td>{format_inline_md(c)}</td>')
                    tbl.append('</tr>')
                tbl.append('</tbody></table>')
                html_parts.append("".join(tbl))
            continue

        if line.startswith("#### "):
            html_parts.append(f'<h4 class="pdf-h4">{format_inline_md(line[5:].strip())}</h4>')
        elif line.startswith("### "):
            html_parts.append(f'<h3 class="pdf-h3">{format_inline_md(line[4:].strip())}</h3>')
        elif line.startswith("## "):
            html_parts.append(f'<h3 class="pdf-h3">{format_inline_md(line[3:].strip())}</h3>')
        elif line.startswith(("- ", "• ", "* ")):
            html_parts.append(f'<div class="pdf-bullet">• {format_inline_md(line[2:].strip())}</div>')
        elif re.match(r'^(\d+|[\u0AE6-\u0AEF]+|[\u0966-\u096F]+|[\u09E6-\u09EF]+|[\u0A66-\u0A6F]+)[\.\)]\s+', line):
            html_parts.append(f'<div class="pdf-bullet">{format_inline_md(line)}</div>')
        else:
            html_parts.append(f'<p class="pdf-p">{format_inline_md(line)}</p>')
        i += 1

    return "\n".join(html_parts)

def render_photo_pdf_widget(report_md, photos_list, location_text, ui_labels, doc_lang_code):
    meta = LANG_META.get(doc_lang_code, LANG_META["en"])
    font_url = meta["font_url"]
    font_family = meta["font_family"]

    now_str = datetime.now().strftime("%d/%m/%Y • %I:%M %p")
    loc_safe = html_lib.escape(location_text or "")
    school_safe = html_lib.escape(ui_labels["school_name"])
    venue_safe = html_lib.escape(ui_labels["venue"])
    brand_safe = html_lib.escape(ui_labels["app_brand"])
    tagline_safe = html_lib.escape(ui_labels["app_tagline"])
    photo_lbl_safe = html_lib.escape(ui_labels["pdf_photo_lbl"])
    disc_title_safe = html_lib.escape(ui_labels["ai_disclaimer_title"])
    disc_text_safe = html_lib.escape(ui_labels["ai_disclaimer_text"])

    photos_html = ""
    if photos_list:
        shown_photos = photos_list[:4]
        img_tags = ""
        max_w = "46%" if len(shown_photos) > 1 else "58%"
        max_h = "155px" if len(shown_photos) > 1 else "195px"
        for mime, b64_data in shown_photos:
            img_tags += (
                f'<img src="data:{mime};base64,{b64_data}" '
                f'style="max-width:{max_w}; max-height:{max_h}; object-fit:contain; '
                f'border-radius:8px; border:2px solid #81c784; background:#ffffff; padding:3px;" />'
            )
        photos_html = f"""
        <div class="pdf-photo-box">
            <div class="pdf-photo-title">{photo_lbl_safe}</div>
            <div class="pdf-photo-grid">{img_tags}</div>
        </div>
        """

    body_html = markdown_report_to_pdf_html(report_md)

    pdf_doc_html = f"""
    <div id="pdf-root" style="width:740px; background:#ffffff; color:#1b262c; font-family:{font_family}; padding:12px 16px; box-sizing:border-box;">
        <style>
            .pdf-header {{
                background: linear-gradient(135deg, #1b5e20, #2e7d32);
                color: #ffffff;
                padding: 12px 16px;
                border-radius: 12px;
                text-align: center;
                margin-bottom: 10px;
                border: 2px solid #1b5e20;
            }}
            .pdf-brand {{ font-size: 24px; font-weight: 900; margin: 0; letter-spacing: 0.3px; }}
            .pdf-tagline {{ font-size: 12px; color: #ffe082; font-weight: 700; margin: 3px 0 6px 0; }}
            .pdf-meta {{
                display: flex; justify-content: space-between; flex-wrap: wrap; gap: 6px;
                background: rgba(255,255,255,0.14); padding: 5px 10px; border-radius: 8px;
                font-size: 11px; color: #ffffff; font-weight: 600;
            }}
            .pdf-photo-box {{
                background: #f1f8e9; border: 1.5px solid #a5d6a7; border-radius: 10px;
                padding: 8px 10px; margin-bottom: 10px; text-align: center;
                page-break-inside: avoid; break-inside: avoid;
            }}
            .pdf-photo-title {{ font-size: 12px; font-weight: 800; color: #1b5e20; margin-bottom: 6px; }}
            .pdf-photo-grid {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; align-items: center; }}
            .pdf-h3 {{
                color: #1b5e20; font-size: 14px; font-weight: 800;
                margin: 10px 0 4px 0; padding: 4px 8px;
                background: #e8f5e9; border-left: 4px solid #2e7d32; border-radius: 4px;
                page-break-after: avoid; break-after: avoid;
            }}
            .pdf-h4 {{
                color: #2e7d32; font-size: 13px; font-weight: 800;
                margin: 8px 0 3px 0; padding-bottom: 2px; border-bottom: 1px dashed #c8e6c9;
                page-break-after: avoid; break-after: avoid;
            }}
            .pdf-bullet {{ font-size: 11.8px; line-height: 1.48; margin: 2px 0 2px 8px; color: #212121; }}
            .pdf-p {{ font-size: 11.8px; line-height: 1.48; margin: 3px 0; color: #212121; }}
            .pdf-table {{
                width: 100%; border-collapse: collapse; margin: 7px 0; font-size: 11.2px;
                page-break-inside: avoid; break-inside: avoid;
            }}
            .pdf-table th {{
                background: #2e7d32; color: #ffffff; padding: 6px 5px;
                text-align: left; border: 1px solid #1b5e20; font-weight: 700;
            }}
            .pdf-table td {{
                padding: 5px; border: 1px solid #cfd8dc; background: #ffffff; color: #212121;
            }}
            .pdf-table tr:nth-child(even) td {{ background: #f1f8e9; }}
            .pdf-disclaimer {{
                background: #fff8e1; border-left: 4px solid #f57c00; border-radius: 6px;
                padding: 8px 10px; margin-top: 10px; font-size: 11px; line-height: 1.45; color: #4e342e;
                page-break-inside: avoid; break-inside: avoid;
            }}
            .pdf-footer {{
                text-align: center; font-size: 10.5px; color: #546e7a;
                margin-top: 8px; padding-top: 6px; border-top: 1px dashed #b0bec5; font-weight: 600;
            }}
        </style>
        <div class="pdf-header">
            <div class="pdf-brand">{brand_safe}</div>
            <div class="pdf-tagline">{tagline_safe}</div>
            <div class="pdf-meta">
                <span>🏫 {school_safe}</span>
                <span>📍 {loc_safe}</span>
                <span>📅 {now_str}</span>
            </div>
        </div>
        {photos_html}
        <div class="pdf-body">{body_html}</div>
        <div class="pdf-disclaimer">
            <strong>{disc_title_safe}</strong> {disc_text_safe}
        </div>
        <div class="pdf-footer">{brand_safe} • {school_safe} • {venue_safe}</div>
    </div>
    """

    pdf_b64 = base64.b64encode(pdf_doc_html.encode("utf-8")).decode("ascii")
    file_stamp = datetime.now().strftime("%Y%m%d_%H%M")
    pdf_filename = f"AI_Krushi_Kavach_Report_{doc_lang_code}_{file_stamp}.pdf"

    widget_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8" />
        <link href="__FONT_URL__" rel="stylesheet">
        <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0; padding: 0; background: #ffffff;
                font-family: __FONT_FAMILY__;
                overflow: hidden;
            }
            #ui-panel {
                position: relative; z-index: 20; background: #f1f8e9;
                border: 2px solid #4caf50; border-radius: 15px;
                padding: 12px 14px; text-align: center; min-height: 148px;
            }
            .panel-title { color: #1b5e20; font-size: 15px; font-weight: 800; margin-bottom: 10px; }
            .btn-row { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
            .pdf-btn {
                flex: 1 1 220px; border: none; border-radius: 12px; padding: 12px 14px;
                font-size: 14.5px; font-weight: 800; color: #ffffff; cursor: pointer;
                box-shadow: 0 4px 12px rgba(0,0,0,0.16); transition: 0.2s; font-family: inherit;
            }
            .pdf-btn:hover { opacity: 0.93; transform: translateY(-1px); }
            .pdf-btn:disabled { opacity: 0.65; cursor: wait; }
            .btn-dl { background: linear-gradient(135deg, #d32f2f, #b71c1c); }
            .btn-sh { background: linear-gradient(135deg, #25D366, #128C7E); }
            #status-msg { margin-top: 8px; font-size: 12.5px; font-weight: 700; color: #1b5e20; min-height: 18px; }
            #pdf-stage { position: absolute; top: 0; left: 0; z-index: 1; width: 740px; background: #ffffff; }
        </style>
    </head>
    <body>
        <div id="ui-panel">
            <div class="panel-title">__TITLE__</div>
            <div class="btn-row">
                <button id="btn-dl" class="pdf-btn btn-dl" onclick="generatePDF('download')">__DL_BTN__</button>
                <button id="btn-sh" class="pdf-btn btn-sh" onclick="generatePDF('share')">__SH_BTN__</button>
            </div>
            <div id="status-msg"></div>
        </div>
        <div id="pdf-stage"></div>

        <script>
            const PDF_B64 = __PDF_B64_JS__;
            const PDF_FILENAME = __PDF_FILENAME_JS__;
            const MSG_MAKING = __MSG_MAKING_JS__;
            const MSG_DONE_DL = __MSG_DONE_DL_JS__;
            const MSG_DONE_SH = __MSG_DONE_SH_JS__;
            const MSG_ERR = __MSG_ERR_JS__;
            const SHARE_TITLE = __SHARE_TITLE_JS__;
            let cachedBlob = null;

            function decodeUtf8Base64(b64) {
                const bin = atob(b64);
                const bytes = new Uint8Array(bin.length);
                for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                return new TextDecoder('utf-8').decode(bytes);
            }

            function triggerBlobDownload(blob) {
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = PDF_FILENAME;
                document.body.appendChild(a);
                a.click();
                a.remove();
                setTimeout(() => URL.revokeObjectURL(url), 4000);
            }

            async function buildPdfBlob() {
                if (cachedBlob) return cachedBlob;
                if (typeof html2pdf === 'undefined') throw new Error("PDF library loading");
                const stage = document.getElementById('pdf-stage');
                stage.innerHTML = decodeUtf8Base64(PDF_B64);

                const imgs = Array.from(stage.querySelectorAll('img'));
                await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(res => { img.onload = res; img.onerror = res; })));
                if (document.fonts && document.fonts.ready) {
                    try { await document.fonts.ready; } catch (e) {}
                }

                const target = stage.querySelector('#pdf-root') || stage;
                const opt = {
                    margin: [6, 6, 8, 6],
                    filename: PDF_FILENAME,
                    image: { type: 'jpeg', quality: 0.92 },
                    html2canvas: { scale: 2, useCORS: true, logging: false, scrollX: 0, scrollY: 0, backgroundColor: '#ffffff' },
                    jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' },
                    pagebreak: { mode: ['css', 'legacy'] }
                };

                const blob = await html2pdf().set(opt).from(target).outputPdf('blob');
                stage.innerHTML = "";
                cachedBlob = blob;
                return blob;
            }

            async function generatePDF(mode) {
                const dlBtn = document.getElementById('btn-dl');
                const shBtn = document.getElementById('btn-sh');
                const status = document.getElementById('status-msg');
                dlBtn.disabled = true;
                shBtn.disabled = true;
                status.style.color = "#e65100";
                status.textContent = MSG_MAKING;

                try {
                    const blob = await buildPdfBlob();
                    if (mode === 'share') {
                        const pdfFile = new File([blob], PDF_FILENAME, { type: 'application/pdf' });
                        if (navigator.canShare && navigator.canShare({ files: [pdfFile] })) {
                            try {
                                await navigator.share({ title: SHARE_TITLE, text: SHARE_TITLE, files: [pdfFile] });
                                status.style.color = "#1b5e20";
                                status.textContent = MSG_DONE_SH;
                                return;
                            } catch (shareErr) {
                                if (shareErr && shareErr.name === 'AbortError') {
                                    status.textContent = "";
                                    return;
                                }
                            }
                        }
                        triggerBlobDownload(blob);
                        status.style.color = "#1b5e20";
                        status.textContent = MSG_DONE_DL;
                    } else {
                        triggerBlobDownload(blob);
                        status.style.color = "#1b5e20";
                        status.textContent = MSG_DONE_DL;
                    }
                } catch (err) {
                    status.style.color = "#c62828";
                    status.textContent = MSG_ERR;
                } finally {
                    dlBtn.disabled = false;
                    shBtn.disabled = false;
                }
            }
        </script>
    </body>
    </html>
    """

    final_widget_html = (
        widget_template
        .replace("__FONT_URL__", font_url)
        .replace("__FONT_FAMILY__", font_family)
        .replace("__TITLE__", html_lib.escape(ui_labels["pdf_sec_title"]))
        .replace("__DL_BTN__", html_lib.escape(ui_labels["pdf_dl_btn"]))
        .replace("__SH_BTN__", html_lib.escape(ui_labels["pdf_share_btn"]))
        .replace("__PDF_B64_JS__", json.dumps(pdf_b64))
        .replace("__PDF_FILENAME_JS__", json.dumps(pdf_filename))
        .replace("__MSG_MAKING_JS__", json.dumps(ui_labels["pdf_making"]))
        .replace("__MSG_DONE_DL_JS__", json.dumps(ui_labels["pdf_done_dl"]))
        .replace("__MSG_DONE_SH_JS__", json.dumps(ui_labels["pdf_done_share"]))
        .replace("__MSG_ERR_JS__", json.dumps(ui_labels["pdf_err"]))
        .replace("__SHARE_TITLE_JS__", json.dumps(f"{ui_labels['app_brand']} - PDF"))
    )
    components.html(final_widget_html, height=168, scrolling=False)

# ==========================================================
# 🌱 પ્રાકૃતિક બીજ કોટિંગ ડેટાબેઝ
# ==========================================================
SEED_COATING_DB = {
    "gu": {
        "મગફળી (Groundnut)": {
            "primary": "બીજામૃત (દેશી ગાયનું તાજું છાણ + ગૌમૂત્ર + કળીચૂનો + શેઢાની જીવંત માટી)",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કૃષિ કેન્દ્ર/એગ્રોમાં મળતી કુદરતી ફૂગનાશક દવા) + રાઇઝોબિયમ અને PSB કલ્ચર (મૂળમાં નાઈટ્રોજનની ગાંઠો વધારવા)",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "મૂળનો સડો (Collar Rot), ઉગસૂક, સફેદ ફૂગ અને જમીનની જીવાત (ઊધઈ/મુંડા) થી શરૂઆતનું રક્ષણ.",
            "power": "ઉગાવાની ટકાવારી ૧૫–૨૫% વધે છે, મૂળ મજબૂત બને છે અને ડોડવા વધુ બેસે છે.",
            "caution": "મગફળીના દાણાની લાલ ફોતરી ન ઉતરે તે માટે હાથથી ખૂબ હળવેથી પટ આપવો; ઘસવા નહીં."
        },
        "સોયાબીન (Soybean)": {
            "primary": "બીજામૃત (દેશી ગાયનું તાજું છાણ + ગૌમૂત્ર + કળીચૂનો + શેઢાની જીવંત માટી)",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + સોયાબીન રાઇઝોબિયમ અને PSB કલ્ચર",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "બીજ સડી જવું, કોલર રોટ, મૂળની ફૂગ અને જમીનમાં કીડા-જીવાતથી બચાવ.",
            "power": "એકસરખો ઝડપી ઉગાવો મળે છે અને છોડમાં શરૂઆતથી જ રોગપ્રતિકારક શક્તિ વધે છે.",
            "caution": "સોયાબીનના દાણા નાજુક હોય છે એટલે બહુ પાણીવાળું ન કરવું; માત્ર હળવો છંટકાવ કરી છાંયડામાં સૂકવવું."
        },
        "કપાસ (Cotton)": {
            "primary": "બીજામૃત + હળદર-રાખનું હળવું રક્ષણાત્મક પડ",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + એઝોટોબેક્ટર અને PSB કલ્ચર",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "મૂળનો સડો (Root Rot), સુકારો (Wilt) અને જમીનની ઊધઈ/જીવાતથી મજબૂત કવચ.",
            "power": "મૂળ ઊંડા ઉતરે છે, છોડની શરૂઆતની ફૂટ મજબૂત બને છે અને ભેજની ખેંચ સામે ટકી શકે છે.",
            "caution": "કોટિંગ કર્યા બાદ ૨૦–૩૦ મિનિટ છાંયડામાં સૂકવીને જ વાવણી કરવી."
        },
        "ઘઉં (Wheat)": {
            "primary": "બીજામૃત + દેશી ગૌમૂત્રનો હળવો પટ",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + એઝોટોબેક્ટર અને PSB કલ્ચર",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "અનાવૃત અંગારિયો (Loose Smut), મૂળનો સડો અને ઊધઈ (Termite) સામે રક્ષણ.",
            "power": "ફૂટ (Tillers) વધુ આવે છે, પાંદડા ઘેરા લીલા રહે છે અને દાણા ભરાવદાર બને છે.",
            "caution": "દાણા એકબીજા સાથે ચોંટે નહીં તે માટે છાંયડામાં ખુલ્લા કરીને સૂકવવા."
        },
        "ડાંગર (Paddy)": {
            "primary": "બીજામૃત (અથવા ધરુના મૂળને ૨૦ મિનિટ બીજામૃતમાં બોળવા)",
            "bio": "સ્યુડોમોનાસ ફ્લોરોસેન્સ (કૃષિ કેન્દ્ર/એગ્રોમાં મળતી કુદરતી જીવાણુ-ફૂગનાશક દવા) / ટ્રાઇકોડર્મા + એઝોસ્પિરિલમ",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "કરમોડી (Blast), સુકારો અને ધરુવાડિયાના ફૂગજન્ય રોગોથી શરૂઆતથી જ બચાવ.",
            "power": "ધરુ મજબૂત અને નિરોગી તૈયાર થાય છે અને ફેરરોપણી પછી ઝડપથી ચોંટી જાય છે.",
            "caution": "ફેરરોપણી વખતે પણ ધરુના મૂળ બીજામૃતમાં બોળીને રોપવાથી બમણો ફાયદો થાય છે."
        },
        "મકાઈ (Maize)": {
            "primary": "બીજામૃત + હિંગ-હળદરનું હળવું દ્રાવણ",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + એઝોટોબેક્ટર અને PSB કલ્ચર",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "તળછારો (Downy Mildew), બીજ સડો અને કીડી/ઊધઈ દ્વારા બીજ ખવાતું અટકે છે.",
            "power": "છોડનું થડ મજબૂત બને છે અને મોટા કદની કંટી બેસે છે.",
            "caution": "વાવણીના ૨–૩ કલાક પહેલાં કોટિંગ કરવું સૌથી ઉત્તમ રહે છે."
        },
        "બાજરી (Millet)": {
            "primary": "બીજામૃત (હળવા છંટકાવ સાથે રાખનું પાતળું પડ)",
            "bio": "ટ્રાઇકોડર્મા (કુદરતી જૈવિક ફૂગનાશક) + એઝોસ્પિરિલમ અને PSB કલ્ચર",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "કૂતુ (Downy Mildew/લીલા કણસલા), અંગારિયો અને જમીનની ફૂગથી બચાવ.",
            "power": "ઓછા વરસાદ કે ગરમીમાં પણ બીજનો ઉગાવો ઝડપી અને શક્તિશાળી થાય છે.",
            "caution": "બાજરીના દાણા ઝીણા હોવાથી બીજામૃત ખૂબ ઓછું છાંટી છૂટા પાડીને સૂકવવા."
        },
        "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)": {
            "primary": "બીજામૃત (ફૂગનાશક કુદરતી કવચ)",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + કઠોળનું રાઇઝોબિયમ અને PSB કલ્ચર",
            "dose_per_kg": (90, 10, 10),
            "pest_shield": "સુકારો (Fusarium Wilt), મૂળનો સડો અને ઉગતા છોડનું કરમાઈ જવું અટકે છે.",
            "power": "મૂળમાં નાઈટ્રોજનની ગાંઠો બમણી બને છે અને ફૂલ-શિંગ વધુ બેસે છે.",
            "caution": "રાસાયણિક ફૂગનાશક સાથે ક્યારેય રાઇઝોબિયમ ભેળવવું નહીં; ફક્ત પ્રાકૃતિક પટ જ આપવો."
        },
        "એરંડા (Castor)": {
            "primary": "બીજામૃત + લીમડાના તેલનો હળવો પટ (૨ મિલી/કિલો)",
            "bio": "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + એઝોટોબેક્ટર અને PSB",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "એરંડાનો સૌથી મોટો દુશ્મન સુકારો (Wilt) અને મૂળના સડા સામે અસરકારક રક્ષણ.",
            "power": "મૂળ તંત્ર મજબૂત બને છે અને મુખ્ય માળ લાંબી તથા ભરાવદાર બને છે.",
            "caution": "કોટિંગ કર્યા પછી બીજને તડકામાં ન મૂકતા છાંયડામાં જ સૂકવવા."
        },
        "શાકભાજી — ટામેટા / મરચાં / રીંગણ / ભીંડા / કારેલા": {
            "primary": "બીજામૃત (નાના બીજ માટે હળવો છંટકાવ)",
            "bio": "ટ્રાઇકોડર્મા વિરિડી + સ્યુડોમોનાસ ફ્લોરોસેન્સ (કૃષિ કેન્દ્રમાં મળતી કુદરતી ફૂગ-જીવાણુ નાશક દવા)",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "ધરુનો સડો (Damping-off), મૂળનો સડો અને શરૂઆતના ફૂગના રોગોથી સંપૂર્ણ રક્ષણ.",
            "power": "મજબૂત, રોગમુક્ત ધરુ તૈયાર થાય છે અને ફળ બેસવાની ક્ષમતા વધે છે.",
            "caution": "શાકભાજીના બીજ નાના (૧૦૦ ગ્રામ કે ઓછા) હોય તો માપ તે મુજબ ૧૦મા ભાગનું કરી લેવું."
        }
    },
    "hi": {
        "मूंगफली (Groundnut)": {
            "primary": "बीजामृत (देशी गाय का ताजा गोबर + गोमूत्र + चूना + जीवित मिट्टी)",
            "bio": "ट्राइकोडर्मा विरिडी (कृषि केंद्र/एग्रो में मिलने वाली जैविक फफूंदनाशक दवा) + राइजोबियम व PSB कल्चर",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "जड़ सड़न (Collar Rot), सफेद फफूंद और दीमक/मिट्टी के कीटों से सुरक्षा।",
            "power": "अंकुरण 15–25% बढ़ता है, जड़ें मजबूत होती हैं और फलियां अधिक बनती हैं।",
            "caution": "मूंगफली के दानों का लाल छिलका न उतरे, इसलिए बहुत हल्के हाथ से कोटिंग करें।"
        },
        "सोयाबीन (Soybean)": {
            "primary": "बीजामृत का हल्का प्राकृतिक लेप",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + सोयाबीन राइजोबियम + PSB कल्चर",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "बीज सड़न, जड़ गलन और मिट्टी की फफूंद से बचाव।",
            "power": "एक समान तेज अंकुरण और शुरुआत से मजबूत रोग प्रतिरोधक क्षमता।",
            "caution": "दाने नाजुक होते हैं, अधिक गीला न करें और छांव में सुखाएं।"
        },
        "कपास (Cotton)": {
            "primary": "बीजामृत + हल्दी-राख का हल्का सुरक्षा कवच",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + एजोटोबैक्टर व PSB कल्चर",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "जड़ सड़न, उकठा (Wilt) और दीमक से बचाव।",
            "power": "गहरी जड़ें, मजबूत फुटाव और नमी की कमी सहने की शक्ति।",
            "caution": "छांव में 20–30 मिनट सुखाकर ही बुवाई करें।"
        },
        "गेहूं (Wheat)": {
            "primary": "बीजामृत + गोमूत्र का हल्का उपचार",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + एजोटोबैक्टर व PSB कल्चर",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "कंडुआ रोग (Loose Smut), जड़ सड़न और दीमक से सुरक्षा।",
            "power": "कल्ले (Tillers) अधिक निकलते हैं और दाने वजनदार बनते हैं।",
            "caution": "दाने चिपके नहीं इसलिए छांव में फैलाकर सुखाएं।"
        },
        "धान (Paddy)": {
            "primary": "बीजामृत (नर्सरी जड़ डुबाकर भी उपयोग करें)",
            "bio": "स्यूडोमोनास (जैविक जीवाणु-फफूंदनाशक दवा) / ट्राइकोडर्मा + एजोस्पिरिलम",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "झुलसा (Blast), बकानी और नर्सरी फफूंद से सुरक्षा।",
            "power": "स्वस्थ नर्सरी और रोपाई के बाद तेज बढ़वार।",
            "caution": "रोपाई के समय जड़ों को 20 मिनट बीजामृत में डुबोएं।"
        },
        "मक्का (Maize)": {
            "primary": "बीजामृत + हल्दी-हींग का हल्का घोल",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + एजोटोबैक्टर व PSB",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "बीज सड़न, तुलासिता और चींटी/दीमक से बचाव।",
            "power": "मजबूत तना और बड़े भुट्टे।",
            "caution": "बुवाई से 2–3 घंटे पहले कोटिंग करें।"
        },
        "बाजरा (Millet)": {
            "primary": "बीजामृत + हल्की राख की परत",
            "bio": "ट्राइकोडर्मा (जैविक फफूंदनाशक) + एजोस्पिरिलम व PSB",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "हरित बाली (Downy Mildew) और मिट्टी की फफूंद से बचाव।",
            "power": "कम पानी में भी तेज व मजबूत अंकुरण।",
            "caution": "दाने छोटे हैं, बहुत कम नमी के साथ कोटिंग करें।"
        },
        "दलहन — तुअर / मूंग / उड़द / चना (Pulses)": {
            "primary": "बीजामृत प्राकृतिक कोटिंग",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + राइजोबियम व PSB कल्चर",
            "dose_per_kg": (90, 10, 10),
            "pest_shield": "उकठा (Wilt) और जड़ सड़न से मजबूत बचाव।",
            "power": "जड़ों में नाइट्रोजन ग्रंथियां दोगुनी होती हैं और अधिक फलियां लगती हैं।",
            "caution": "रासायनिक फफूंदनाशक के साथ बायो-कल्चर न मिलाएं।"
        },
        "अरंडी (Castor)": {
            "primary": "बीजामृत + नीम तेल का हल्का लेप (2 मिली/किग्रा)",
            "bio": "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + एजोटोबैक्टर व PSB",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "अरंडी के उकठा रोग (Wilt) और जड़ सड़न से बचाव।",
            "power": "मजबूत जड़ें और लंबी बाली।",
            "caution": "धूप में नहीं, केवल छांव में सुखाएं।"
        },
        "सब्जियां — टमाटर / मिर्च / बैंगन / भिंडी": {
            "primary": "बीजामृत का हल्का छिड़काव",
            "bio": "ट्राइकोडर्मा विरिडी + स्यूडोमोनास फ्लोरोसेंस (जैविक फफूंद-जीवाणु नाशक दवा)",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "आर्द्र गलन (Damping-off) और नर्सरी फफूंद से सुरक्षा।",
            "power": "स्वस्थ पौध और अधिक फलन।",
            "caution": "कम बीज (100 ग्राम) होने पर मात्रा उसी अनुपात में कम करें।"
        }
    },
    "en": {
        "Groundnut": {
            "primary": "Beejamrut (Fresh Desi Cow Dung + Cow Urine + Lime + Living Soil)",
            "bio": "Trichoderma viride (natural bio-fungicide available at agro/KVK centers) + Rhizobium & PSB Bio-Culture",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "Protects against Collar Rot, root rot fungus, and soil pests like termites.",
            "power": "Boosts germination by 15–25%, strengthens roots, and increases pod set.",
            "caution": "Coat very gently by hand so the thin red seed coat does not peel off."
        },
        "Soybean": {
            "primary": "Beejamrut Natural Seed Coat",
            "bio": "Trichoderma viride (natural bio-fungicide) + Soybean Rhizobium + PSB Culture",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "Prevents seed decay, collar rot, and early soil-borne fungi.",
            "power": "Uniform germination and strong early disease immunity.",
            "caution": "Avoid over-wetting delicate soybean seeds; dry in shade for 20 minutes."
        },
        "Cotton": {
            "primary": "Beejamrut + Light Turmeric-Ash Protective Layer",
            "bio": "Trichoderma viride (natural bio-fungicide) + Azotobacter & PSB Culture",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "Guards against Root Rot, Wilt, and soil termites.",
            "power": "Deeper roots, vigorous seedlings, and better moisture stress tolerance.",
            "caution": "Dry coated seeds in shade for 20–30 minutes before sowing."
        },
        "Wheat": {
            "primary": "Beejamrut + Light Cow Urine Coat",
            "bio": "Trichoderma viride (natural bio-fungicide) + Azotobacter & PSB Culture",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "Protection against Loose Smut, root rot, and termites.",
            "power": "More tillers, lush green vigor, and heavier grains.",
            "caution": "Spread thin in shade so grains do not clump together."
        },
        "Paddy": {
            "primary": "Beejamrut (also dip nursery roots for 20 mins before transplanting)",
            "bio": "Pseudomonas fluorescens (natural bio-bactericide/fungicide) / Trichoderma + Azospirillum",
            "dose_per_kg": (120, 10, 10),
            "pest_shield": "Protects against Blast, Bakanae, and nursery fungal rot.",
            "power": "Healthy seedlings with fast post-transplant establishment.",
            "caution": "Dipping seedling roots in Beejamrut before transplanting doubles protection."
        },
        "Maize": {
            "primary": "Beejamrut + Light Turmeric-Asafoetida Solution",
            "bio": "Trichoderma viride (natural bio-fungicide) + Azotobacter & PSB Culture",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "Prevents seed rot, downy mildew, and ants/termites eating seeds.",
            "power": "Stronger stalks and larger cob development.",
            "caution": "Coat 2–3 hours prior to sowing for best results."
        },
        "Millet": {
            "primary": "Beejamrut + Light Wood Ash Dusting",
            "bio": "Trichoderma (natural bio-fungicide) + Azospirillum & PSB Culture",
            "dose_per_kg": (100, 8, 10),
            "pest_shield": "Protects against Downy Mildew and soil-borne fungus.",
            "power": "Fast, resilient germination even under low moisture.",
            "caution": "Use minimal liquid since millet seeds are small."
        },
        "Pulses — Pigeon Pea / Mung / Urad / Gram": {
            "primary": "Beejamrut Natural Fungus Shield",
            "bio": "Trichoderma viride (natural bio-fungicide) + Pulse Rhizobium & PSB Culture",
            "dose_per_kg": (90, 10, 10),
            "pest_shield": "Strong protection against Fusarium Wilt and root rot.",
            "power": "Doubles nitrogen-fixing root nodules and improves pod setting.",
            "caution": "Never mix chemical fungicides with Rhizobium bio-culture."
        },
        "Castor": {
            "primary": "Beejamrut + Light Neem Oil Coat (2 ml/kg)",
            "bio": "Trichoderma viride (natural bio-fungicide) + Azotobacter & PSB Culture",
            "dose_per_kg": (100, 10, 10),
            "pest_shield": "Defends against Castor Wilt and root rot.",
            "power": "Stronger root system and fuller spikes.",
            "caution": "Always dry coated seeds in shade, never in direct sunlight."
        },
        "Vegetables — Tomato / Chilli / Brinjal / Okra": {
            "primary": "Light Beejamrut Spray Coat",
            "bio": "Trichoderma viride + Pseudomonas fluorescens (natural bio-fungicide/bactericide)",
            "dose_per_kg": (80, 10, 10),
            "pest_shield": "Prevents Damping-off and nursery soil fungus.",
            "power": "Sturdy, disease-free seedlings with higher fruiting capacity.",
            "caution": "Scale dosage down proportionally for small seed packets (e.g., 100g)."
        }
    }
}

def build_seed_coating_html(crop_name, seed_kg, lang_code):
    base_lang = lang_code if lang_code in ("gu", "hi", "en") else "en"
    lang_db = SEED_COATING_DB[base_lang]
    info = lang_db.get(crop_name, list(lang_db.values())[0])
    beej_ml = info["dose_per_kg"][0] * seed_kg
    tri_g = info["dose_per_kg"][1] * seed_kg
    bio_ml = info["dose_per_kg"][2] * seed_kg

    if base_lang == "gu":
        return f"""
        <b>🌱 પસંદ કરેલો પાક:</b> {crop_name} &nbsp;|&nbsp; <b>બિયારણ:</b> {seed_kg} કિલો<br><br>
        <b>૧. પ્રાકૃતિક બીજ કોટિંગ અને તેની રીત:</b><br>
        • <b>મુખ્ય ઘરેલું કોટિંગ:</b> {info['primary']} — <b>કુલ માપ: {beej_ml} મિલી</b> ({seed_kg} કિલો બિયારણ માટે)<br>
        • <b>જૈવિક શક્તિવર્ધક કોટિંગ (વધુ ફાયદા માટે):</b> {info['bio']} — <b>ટ્રાઇકોડર્મા {tri_g} ગ્રામ + જૈવિક કલ્ચર {bio_ml} ગ્રામ/મિલી</b><br><br>
        <b>૨. ફૂગ-જીવાતથી રક્ષણ અને બિયારણની શક્તિ (ફાયદા):</b><br>
        • <b>રોગ-જીવાતથી બચાવ:</b> {info['pest_shield']}<br>
        • <b>મજબૂત ઉગાવો અને ફળદ્રુપતા:</b> {info['power']}<br><br>
        <b>૩. પ્રાકૃતિક બીજ કોટિંગ કરવાની રીત (૪ સરળ પગલાં):</b><br>
        ૧. બિયારણને ચોખ્ખી ફરસ અથવા પ્લાસ્ટિકની તાડપત્રી પર પાથરી દો.<br>
        ૨. તેના પર <b>બીજામૃત ({beej_ml} મિલી)</b> ધીમે-ધીમે છાંટીને હળવા હાથે બધા દાણા પર પાતળું પડ (કોટિંગ) ચઢાવો.<br>
        ૩. ત્યારબાદ <b>ટ્રાઇકોડર્મા / જૈવિક કલ્ચર</b> હળવા હાથે ભેળવી દો, જેથી દરેક બીજ ફરતે કુદરતી રક્ષા કવચ બની જાય.<br>
        ૪. કોટિંગ કરેલા બિયારણને <b>તડકામાં નહીં પણ છાંયડામાં ૨૦ થી ૩૦ મિનિટ</b> સૂકવીને તરત જ વાવણી કરી દો.<br><br>
        <b>⚠️ ખાસ કાળજી:</b> {info['caution']}
        """

    if base_lang == "hi":
        return f"""
        <b>🌱 चुनी गई फसल:</b> {crop_name} &nbsp;|&nbsp; <b>बीज मात्रा:</b> {seed_kg} किग्रा<br><br>
        <b>1️⃣ प्राकृतिक बीज कोटिंग और माप:</b><br>
        • <b>मुख्य घरेलू कोटिंग:</b> {info['primary']} — <b>कुल माप: {beej_ml} मिली</b> ({seed_kg} किग्रा बीज के लिए)<br>
        • <b>जैविक शक्तिवर्धक कोटिंग (अतिरिक्त सुरक्षा के लिए):</b> {info['bio']} — <b>ट्राइकोडर्मा {tri_g} ग्राम + बायो-कल्चर {bio_ml} ग्राम/मिली</b><br><br>
        <b>2️⃣ रोग-कीट से सुरक्षा और बीज की ताकत (फायदा):</b><br>
        • <b>रक्षा:</b> {info['pest_shield']}<br>
        • <b>उपजाऊ शक्ति व अंकुरण:</b> {info['power']}<br><br>
        <b>3️⃣ बीज पर कोटिंग कैसे करें? (4 आसान चरण):</b><br>
        1. बीज को साफ फर्श या प्लास्टिक तिरपाल पर फैला दें।<br>
        2. पहले <b>बीजामृत ({beej_ml} मिली)</b> धीरे-धीरे छिड़ककर हल्के हाथ से सभी दानों पर पतली परत चढ़ाएं।<br>
        3. इसके बाद <b>ट्राइकोडर्मा / जैविक कल्चर</b> मिलाकर हल्के से कोटिंग करें।<br>
        4. बीज को <b>धूप में नहीं, केवल छांव में 20–30 मिनट</b> सुखाकर तुरंत बुवाई कर दें।<br><br>
        <b>⚠️ विशेष सावधानी:</b> {info['caution']}
        """

    en_html = f"""
    <b>🌱 Selected Crop:</b> {crop_name} &nbsp;|&nbsp; <b>Seed Quantity:</b> {seed_kg} kg<br><br>
    <b>1️⃣ Natural Seed Coating & Dosage:</b><br>
    • <b>Primary Homemade Coat:</b> {info['primary']} — <b>Total Dose: {beej_ml} ml</b> (for {seed_kg} kg seed)<br>
    • <b>Bio-Power Coat (Add-on):</b> {info['bio']} — <b>Trichoderma {tri_g} g + Bio-Culture {bio_ml} g/ml</b><br><br>
    <b>2️⃣ Protection & Seed Vigor Benefits:</b><br>
    • <b>Protection:</b> {info['pest_shield']}<br>
    • <b>Germination & Strength:</b> {info['power']}<br><br>
    <b>3️⃣ How to Coat Seeds (4 Simple Steps):</b><br>
    1. Spread seeds evenly on a clean plastic sheet or floor.<br>
    2. Sprinkle <b>Beejamrut ({beej_ml} ml)</b> gradually and gently coat every seed by hand.<br>
    3. Lightly mix <b>Trichoderma / Bio-Culture</b> for root-fungus defense and strong germination.<br>
    4. Dry the coated seeds <b>in SHADE (never direct sunlight) for 20–30 minutes</b> and sow immediately.<br><br>
    <b>⚠️ Special Tip:</b> {info['caution']}
    """
    return translate_block_cached(en_html, lang_code, is_html=True)

# ==========================================================
# 🎥 પ્રાકૃતિક દવાઓ માટે વ્યવસ્થિત YouTube લિંક ઓટો-એક્સટ્રેક્ટર (તમામ ૧૧ ભાષાઓ માટે)
# ==========================================================
KNOWN_NATURAL_REMEDIES = {
    "gu": ["નીમાસ્ત્ર", "બ્રહ્માસ્ત્ર", "અગ્નિઅસ્ત્ર", "દશપર્ણી અર્ક", "ખાટી છાશ", "સુંઠાસ્ત્ર", "જીવામૃત", "પંચગવ્ય", "ટ્રાઇકોડર્મા", "સ્યુડોમોનાસ", "લીમડાનું તેલ", "ગૌમૂત્ર અર્ક"],
    "hi": ["नीमास्त्र", "ब्रह्मास्त्र", "अग्निअस्त्र", "दशपर्णी अर्क", "खट्टी छाछ", "सोंठास्त्र", "जीवामृत", "पंचगव्य", "ट्राइकोडर्मा", "स्यूडोमोनास", "नीम का तेल", "गोमूत्र अर्क"],
    "en": ["Neemastra", "Brahmastra", "Agniastra", "Dashparni Ark", "Sour Buttermilk", "Sunthastra", "Jeevamrut", "Panchagavya", "Trichoderma", "Pseudomonas", "Neem Oil", "Cow Urine Spray"]
}

def extract_and_clean_yt_remedies(text_response, lang_code):
    raw_items = []
    yt_match = re.search(r'\[YT_SEARCH\s*:\s*(.*?)\]', text_response, re.DOTALL | re.IGNORECASE)
    if yt_match:
        raw_yt = yt_match.group(1)
        sep = '|' if '|' in raw_yt else (',' if ',' in raw_yt else '\n')
        for part in raw_yt.split(sep):
            clean = re.sub(r'[*_`#"\'<>•]+', '', part).strip()
            clean = re.sub(r'^\d+[\.\)]\s*', '', clean).strip()
            clean = re.sub(r'\(.*?\)', '', clean).strip()
            clean = re.sub(r'\s+', ' ', clean)
            if len(clean) >= 2:
                raw_items.append(clean)
        text_response = re.sub(r'\*{0,2}\[YT_SEARCH\s*:.*?\]\*{0,2}', '', text_response, flags=re.DOTALL | re.IGNORECASE).strip()

    if not raw_items:
        sec2_match = re.search(r'###\s*2\..*?\n(.*?)(?=\n###\s*3\.|\Z)', text_response, re.DOTALL)
        sec2_text = sec2_match.group(1) if sec2_match else text_response
        for h4 in re.findall(r'^####\s+.*?(?:—|–|-|:)\s*(.+)$', sec2_text, flags=re.MULTILINE):
            clean = re.sub(r'\(.*?\)', '', h4)
            clean = re.sub(r'[*_`#"\'<>•]+', '', clean).strip()
            if len(clean) >= 2:
                raw_items.append(clean)
            if len(raw_items) >= 3:
                break

    if not raw_items:
        remedy_bank = KNOWN_NATURAL_REMEDIES.get(lang_code, KNOWN_NATURAL_REMEDIES["en"])
        for rem in remedy_bank:
            if rem.lower() in text_response.lower() and rem not in raw_items:
                raw_items.append(rem)
            if len(raw_items) >= 3:
                break

    final_remedies = []
    seen = set()
    for item in raw_items:
        norm = item.lower()
        if norm not in seen:
            seen.add(norm)
            final_remedies.append(item)
        if len(final_remedies) >= 3:
            break

    return text_response, final_remedies

def build_clean_yt_button_data(kw, lang_code):
    phrase = how_to_make_phrase_map.get(lang_code, "how to make")
    ctx = yt_context_map.get(lang_code, "natural farming")

    clean_kw = re.sub(r'[*_`#"\'<>•]+', '', kw).strip()
    clean_kw = re.sub(r'\s+', ' ', clean_kw)

    has_how = any(p in clean_kw.lower() for p in [phrase.lower(), "કેવી રીતે", "બનાવવાની", "कैसे बनाएं", "बनाने की", "how to", "method", "पद्धत", "ਤਰੀਕਾ"])
    label_text = clean_kw if has_how else f"{clean_kw} {phrase}"

    search_text = label_text if ctx.lower() in label_text.lower() else f"{label_text} {ctx}"
    yt_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(search_text)}"
    return label_text, yt_url

# ==========================================================
# 🔊 સ્પષ્ટ ઓડિયો (gTTS) જનરેટર — જે ભાષામાં રિપોર્ટ તે જ ભાષાનો અવાજ
# ==========================================================
def build_clean_audio_b64(report_text, lang_code):
    txt = re.sub(r'<[^>]+>', ' ', report_text)
    txt = re.sub(r'^\|[\s:\-\|]+\|$', ' ', txt, flags=re.MULTILINE)
    txt = txt.replace("|", ", ")
    txt = re.sub(r'[#*_`~\[\]<>•▶🛡️📸🌱🧪⚡📍💬📺💦▶️🌿⚠️🛰️🚀📄📲📝🔊👁️🌐]+', ' ', txt)
    txt = re.sub(r'-{2,}|—|–', ', ', txt)
    txt = re.sub(r'\s+', ' ', txt).strip()

    greeting = tts_greeting_map.get(lang_code, tts_greeting_map["en"])
    full_speech = f"{greeting} {txt[:2800]}"

    tld_choice = "co.in" if lang_code == "en" else "com"
    try:
        tts = gTTS(text=full_speech, lang=lang_code, tld=tld_choice)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return base64.b64encode(fp.read()).decode("utf-8"), None
    except ValueError:
        return None, f"Audio voice is not available in gTTS for {LANG_META.get(lang_code, {}).get('en', lang_code)}."
    except Exception:
        try:
            tts = gTTS(text=full_speech, lang=lang_code)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            return base64.b64encode(fp.read()).decode("utf-8"), None
        except Exception:
            return None, None

# 🌟 સચોટ લાઈવ GPS (અક્ષાંશ-રેખાંશ) → ગામ/તાલુકો/જિલ્લો અને હવામાન 🌟
def get_location_from_coords(lat, lon):
    try:
        res = requests.get(
            f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&addressdetails=1",
            headers={"User-Agent": "AI-Krushi-Kavach-ScienceFair/2.0"},
            timeout=5
        ).json()
        addr = res.get("address", {})
        place = addr.get("village") or addr.get("hamlet") or addr.get("suburb") or addr.get("town") or addr.get("city") or ""
        district = addr.get("county") or addr.get("state_district") or ""
        state = addr.get("state") or ""
        parts = []
        for p in (place, district, state):
            p_clean = p.strip()
            if p_clean and all(p_clean.lower() != x.lower() for x in parts):
                parts.append(p_clean)
        if parts:
            return ", ".join(parts[:3])
    except Exception:
        pass

    try:
        res = requests.get(
            f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=en",
            timeout=4
        ).json()
        locality = res.get("locality") or ""
        city = res.get("city") or ""
        state = res.get("principalSubdivision") or ""
        parts = []
        for p in (locality, city, state):
            p_clean = p.strip()
            if p_clean and all(p_clean.lower() != x.lower() for x in parts):
                parts.append(p_clean)
        if parts:
            return ", ".join(parts[:3])
    except Exception:
        pass

    return f"{lat:.5f}, {lon:.5f}"

def get_auto_location():
    try:
        res = requests.get('https://ipapi.co/json/', timeout=3).json()
        if res.get('country_code') == 'IN' and res.get('city'):
            return f"{res['city']}, {res['region']}"
    except Exception:
        pass
    try:
        res = requests.get('http://ip-api.com/json/', timeout=3).json()
        if res.get('status') == 'success' and res.get('countryCode') == 'IN':
            return f"{res.get('city')}, {res.get('regionName')}"
    except Exception:
        pass
    return "Kheda, Gujarat"

def resolve_coords_and_weather(location_text, lat=None, lon=None):
    cache_key = f"{location_text}_{round(lat, 4) if lat is not None else None}_{round(lon, 4) if lon is not None else None}"
    if st.session_state.get("weather_cache_key") == cache_key and st.session_state.get("weather_cache_data"):
        return st.session_state["weather_cache_data"]

    result_data = {
        "lat": lat, "lon": lon, "today_rain": None, "max_rain": None,
        "humidity": None, "temp": None, "wind": None, "sat_soil_pct": None,
        "summary": "Weather details are currently unavailable for this location."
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

            summary = (
                f"GPS Coordinates ({lat:.5f}, {lon:.5f}): "
                f"Today rain probability {today_rain}% (tomorrow {tomorrow_rain}%, 3-day max {max_rain}%), "
                f"current air humidity {curr_humidity if curr_humidity is not None else 'N/A'}%, "
                f"temperature {curr_temp if curr_temp is not None else 'N/A'}°C, "
                f"wind {curr_wind if curr_wind is not None else 'N/A'} km/h."
            )
            result_data = {
                "lat": lat, "lon": lon, "today_rain": today_rain, "max_rain": max_rain,
                "humidity": curr_humidity, "temp": curr_temp, "wind": curr_wind,
                "sat_soil_pct": sat_soil_pct, "summary": summary
            }
    except Exception:
        pass

    st.session_state["weather_cache_key"] = cache_key
    st.session_state["weather_cache_data"] = result_data
    return result_data

def markdown_to_simple_html(md_text):
    html_text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', md_text)
    html_text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', html_text)
    return html_text.replace("\n", "<br>")

# 🧪 પાક મુજબ NPK પ્રાથમિકતા
CROP_NPK_PRIORITY_BY_LANG = {
    "gu": {
        "મગફળી (Groundnut)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "મૂળ, ફૂલ-ખંખર અને ડોડવા/શિંગના વિકાસ માટે ફોસ્ફરસ (P) અને પોટાશ (K) ની ભૂમિકા વધુ મહત્વની રહે છે."),
        "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "મૂળની ગાંઠો નાઈટ્રોજન સ્થિર કરવામાં મદદ કરે છે; ફૂલ-શિંગ અને દાણા ભરાવા માટે P અને K પર વધુ ધ્યાન રાખવું યોગ્ય છે."),
        "ઘઉં (Wheat)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "વૃદ્ધિ/લીલાશ માટે નાઈટ્રોજન (N) અને દાણા ભરાવા/દાંડીની મજબૂતી માટે પોટાશ (K) જરૂરી રહે છે."),
        "કપાસ (Cotton)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "શાખા/વૃદ્ધિ માટે નાઈટ્રોજન (N) અને જીંડવા/ફૂલ ખરતું અટકાવવા પોટાશ (K) મહત્વનો રહે છે."),
        "ડાંગર (Paddy)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "ફૂટ/લીલાશ માટે નાઈટ્રોજન (N) અને દાણાના ભરાવા માટે પોટાશ (K) જરૂરી રહે છે."),
        "મકાઈ (Maize)": ("નાઈટ્રોજન (N) અને ફોસ્ફરસ (P)", "વૃદ્ધિ અને કંટીના વિકાસ માટે નાઈટ્રોજન (N) અને ફોસ્ફરસ (P) ની જરૂરિયાત વધુ રહે છે."),
        "બાજરી (Millet)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "વૃદ્ધિ માટે નાઈટ્રોજન (N) અને ભેજ/તણાવ સામે ટકી રહેવા પોટાશ (K) ઉપયોગી રહે છે."),
        "સોયાબીન (Soybean)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "શિંગ બનવા અને દાણા ભરાવા માટે ફોસ્ફરસ (P) અને પોટાશ (K) મહત્વના રહે છે."),
        "એરંડા (Castor)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "માળ/શાખા વિકાસ અને બીજના ભરાવા માટે નાઈટ્રોજન (N) અને પોટાશ (K) પર ધ્યાન આપવું યોગ્ય રહે છે."),
        "શાકભાજી (Vegetables)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "સતત ફૂલ-ફળ બેસવા અને ગુણવત્તા માટે નાઈટ્રોજન (N) અને પોટાશ (K) જરૂરી રહે છે.")
    },
    "hi": {
        "मूंगफली (Groundnut)": ("फॉस्फोरस (P) और पोटाश (K)", "जड़, फूल-खंखर और फली/दाने के विकास के लिए फॉस्फोरस (P) और पोटाश (K) अधिक महत्वपूर्ण रहते हैं।"),
        "दलहन — तुअर / मूंग / उड़द / चना (Pulses)": ("फॉस्फोरस (P) और पोटाश (K)", "जड़ की ग्रंथियां नाइट्रोजन स्थिर करती हैं; फूल-फली और दाना भराव के लिए P और K पर अधिक ध्यान देना उचित है।"),
        "गेहूं (Wheat)": ("नाइट्रोजन (N) और पोटाश (K)", "वृद्धि/हरियाली के लिए नाइट्रोजन (N) और दाना भराव/मजबूती के लिए पोटाश (K) आवश्यक है।"),
        "कपास (Cotton)": ("नाइट्रोजन (N) और पोटाश (K)", "शाखा/वृद्धि के लिए नाइट्रोजन (N) और फल/फूल झड़ने से बचाने व गुणवत्ता के लिए पोटाश (K) महत्वपूर्ण है।"),
        "धान (Paddy)": ("नाइट्रोजन (N) और पोटाश (K)", "कल्ले/हरियाली के लिए नाइट्रोजन (N) और दाना भराव के लिए पोटाश (K) आवश्यक है।"),
        "मक्का (Maize)": ("नाइट्रोजन (N) और फॉस्फोरस (P)", "वृद्धि और भुट्टे के विकास के लिए नाइट्रोजन (N) और फॉस्फोरस (P) की आवश्यकता अधिक रहती है।"),
        "बाजरा (Millet)": ("नाइट्रोजन (N) और पोटाश (K)", "वृद्धि के लिए नाइट्रोजन (N) और तनाव सहनशीलता के लिए पोटाश (K) उपयोगी है।"),
        "सोयाबीन (Soybean)": ("फॉस्फोरस (P) और पोटाश (K)", "फली बनने और दाना भराव के लिए फॉस्फोरस (P) और पोटाश (K) महत्वपूर्ण हैं।"),
        "अरंडी (Castor)": ("नाइट्रोजन (N) और पोटाश (K)", "शाखा विकास और बीज भराव के लिए नाइट्रोजन (N) और पोटाश (K) पर ध्यान देना उचित है।"),
        "सब्जियां (Vegetables)": ("नाइट्रोजन (N) और पोटाश (K)", "लगातार फूल-फल बनने और गुणवत्ता के लिए नाइट्रोजन (N) और पोटाश (K) आवश्यक हैं।")
    },
    "en": {
        "Groundnut": ("Phosphorus (P) and Potash (K)", "P and K play a key role in root growth, pegging/flowering, and pod filling."),
        "Pulses — Pigeon Pea / Mung / Urad / Gram": ("Phosphorus (P) and Potash (K)", "Root nodules support nitrogen fixation; focus more on P and K for pod set and grain filling."),
        "Wheat": ("Nitrogen (N) and Potash (K)", "N supports vegetative growth/greenness, while K supports grain filling and stem strength."),
        "Cotton": ("Nitrogen (N) and Potash (K)", "N supports canopy growth, while K helps boll retention and fiber/seed quality."),
        "Paddy": ("Nitrogen (N) and Potash (K)", "N supports tillering/greenness, and K supports grain filling and stress resilience."),
        "Maize": ("Nitrogen (N) and Phosphorus (P)", "N and P are especially important for early vigor and cob development."),
        "Millet": ("Nitrogen (N) and Potash (K)", "N supports growth and K supports moisture/heat stress resilience."),
        "Soybean": ("Phosphorus (P) and Potash (K)", "P and K are key for pod formation and seed filling."),
        "Castor": ("Nitrogen (N) and Potash (K)", "N and K support spike/branch growth and seed filling."),
        "Vegetables": ("Nitrogen (N) and Potash (K)", "N and K support continuous flowering, fruiting, and produce quality.")
    }
}

def build_symptom_npk_advice(crop_name, symptom_choice, lang_code):
    base_lang = lang_code if lang_code in ("gu", "hi", "en") else "en"
    crop_map = CROP_NPK_PRIORITY_BY_LANG[base_lang]
    top_elem, crop_note = crop_map.get(crop_name, ("N, P, K", "Balanced nutrition matters across growth stages."))

    if base_lang == "gu":
        if "નાઈટ્રોજન" in symptom_choice or "પીળાશ" in symptom_choice:
            def_title = "નાઈટ્રોજન (N) ની સંભવિત ઊણપનો ખ્યાલ"
            def_reason = "જૂના પાંદડામાં પીળાશ કે વૃદ્ધિ ધીમી પડવી એ નાઈટ્રોજન (N) ની ઘટનો સંકેત હોઈ શકે છે."
            remedies = "1. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧–૧.૫ લિટર ગાળેલું જીવામૃત (૧ વીઘા = ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩–૪.૫ લિટર).\n2. **પંચગવ્ય / ગૌમૂત્ર દ્રાવણ:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી પંચગવ્ય અથવા ૫૦૦ મિલી ગાળેલું ગૌમૂત્ર."
        elif "ફોસ્ફરસ" in symptom_choice or "મૂળ" in symptom_choice:
            def_title = "ફોસ્ફરસ (P) ની સંભવિત ઊણપનો ખ્યાલ"
            def_reason = "નબળો મૂળ વિકાસ કે ફૂલ/શિંગ/ખંખર બનવામાં વિલંબ એ ફોસ્ફરસ (P) ની ઘટનો સંકેત હોઈ શકે છે."
            remedies = "1. **PSB (ફોસ્ફરસ ઓગાળતું જૈવિક કલ્ચર) + સારું કમ્પોસ્ટ / છાણિયું ખાતર:** મૂળ અને ફોસ્ફરસ ઉપલબ્ધતા માટે.\n2. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧ લિટર (૧ વીઘા = ૩ પંપમાં કુલ ૩ લિટર)."
        elif "પોટાશ" in symptom_choice or "ભરાવો" in symptom_choice:
            def_title = "પોટાશ (K) ની સંભવિત ઊણપનો ખ્યાલ"
            def_reason = "દાણા/શિંગ/ફળના ભરાવામાં ઘટાડો કે દાંડી નબળી પડવી એ પોટાશ (K) ની ઘટનો સંકેત હોઈ શકે છે."
            remedies = "1. **શુદ્ધ લાકડાની રાખ (યોગ્ય માપમાં):** ક્ષારીય જમીનમાં વધુ પડતી રાખ ટાળવી.\n2. **પંચગવ્ય / પ્રાકૃતિક બાયો-પોટાશ ટોનિક:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી."
        else:
            def_title = "N, P, K સંતુલન અને પ્રાથમિક લક્ષણ ખ્યાલ"
            def_reason = "લક્ષણો મુજબ N, P અને K નો સંતુલિત પ્રાકૃતિક અભિગમ રાખવો યોગ્ય રહે છે."
            remedies = "1. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧ લિટર (૧ વીઘા = ૩ પંપમાં કુલ ૩ લિટર).\n2. **પંચગવ્ય:** ૧૫ લિટર પંપમાં ૨૫૦ મિલી."
        return f"**પાક:** {crop_name}\n\n**આ પાકમાં વધુ ધ્યાન રાખવા જેવું તત્વ:** **{top_elem}** — {crop_note}\n\n**{def_title}:** {def_reason}\n\n**પ્રાકૃતિક ઉપાયો (૧૫ લિટર પંપ અને ૧ વીઘા = ૨૪ ગુંઠા મુજબ):**\n{remedies}\n\n*નોંધ: આ લક્ષણો પરથી ઝડપી પ્રાથમિક ખ્યાલ છે; ચોક્કસ માટી પરીક્ષણ માટે કૃષિ નિષ્ણાત/કૃષિ વિજ્ઞાન કેન્દ્રનો સંપર્ક કરવો.*"

    if base_lang == "hi":
        if "नाइट्रोजन" in symptom_choice or "पीलापन" in symptom_choice:
            def_title = "नाइट्रोजन (N) की संभावित कमी का संकेत"
            def_reason = "पुरानी पत्तियों में पीलापन या धीमी बढ़वार नाइट्रोजन (N) की कमी का संकेत हो सकता है।"
            remedies = "1. **जीवामृत:** 15 लीटर पंप में 1–1.5 लीटर (1 बीघा = 3 पंप = 45 लीटर पानी में कुल 3–4.5 लीटर)।\n2. **पंचगव्य / गोमूत्र:** 15 लीटर पंप में 250–300 मिली पंचगव्य या 500 मिली छना गोमूत्र।"
        elif "फॉस्फोरस" in symptom_choice or "जड़" in symptom_choice:
            def_title = "फॉस्फोरस (P) की संभावित कमी का संकेत"
            def_reason = "कमजोर जड़ विकास या फूल/फली बनने में देरी फॉस्फोरस (P) की कमी का संकेत हो सकता है।"
            remedies = "1. **PSB (फॉस्फोरस घोलने वाला जैविक कल्चर) + अच्छी सड़ी गोबर खाद/कम्पोस्ट:** जड़ व पोषण उपलब्धता के लिए।\n2. **जीवामृत:** 15 लीटर पंप में 1 लीटर (1 बीघा = 3 पंप में कुल 3 लीटर)।"
        elif "पोटाश" in symptom_choice or "भराव" in symptom_choice:
            def_title = "पोटाश (K) की संभावित कमी का संकेत"
            def_reason = "दाना/फली भराव कम होना या डंठल कमजोर होना पोटाश (K) की कमी का संकेत हो सकता है।"
            remedies = "1. **शुद्ध लकड़ी की राख (नियंत्रित मात्रा):** खारी मिट्टी में अधिक राख से बचें।\n2. **पंचगव्य / जैविक पोटाश घोल:** 15 लीटर पंप में 250–300 मिली।"
        else:
            def_title = "N, P, K संतुलन"
            def_reason = "लक्षणों के अनुसार संतुलित प्राकृतिक प्रबंधन करें।"
            remedies = "1. **जीवामृत:** 15 लीटर पंप में 1 लीटर।\n2. **पंचगव्य:** 15 लीटर पंप में 250 मिली।"
        return f"**फसल:** {crop_name}\n\n**प्रमुख तत्व:** **{top_elem}** — {crop_note}\n\n**{def_title}:** {def_reason}\n\n**प्राकृतिक उपाय (15L पंप / 1 बीघा = 24 गुंठा):**\n{remedies}\n\n*नोट: यह प्राथमिक अनुमान है; सटीक जांच के लिए कृषि विशेषज्ञ या लैब से संपर्क करें।*"

    if "Nitrogen" in symptom_choice or "Yellowing" in symptom_choice:
        def_title = "Possible Nitrogen (N) Deficiency Signal"
        def_reason = "Older leaf yellowing or slow growth can indicate low Nitrogen (N)."
        remedies = "1. **Jeevamrut:** 1–1.5 L per 15L pump (3–4.5 L across 3 pumps per Bigha).\n2. **Panchagavya / Filtered Cow Urine:** 250–300 ml Panchagavya or 500 ml cow urine per 15L pump."
    elif "Phosphorus" in symptom_choice or "Root" in symptom_choice:
        def_title = "Possible Phosphorus (P) Deficiency Signal"
        def_reason = "Weak root growth or delayed flowering/pod set can indicate low Phosphorus (P)."
        remedies = "1. **PSB (Phosphate Solubilizing Bio-Culture) + Well-decomposed Compost/FYM:** Supports phosphorus availability.\n2. **Jeevamrut:** 1 L per 15L pump (3 L per Bigha)."
    elif "Potash" in symptom_choice or "Filling" in symptom_choice:
        def_title = "Possible Potash (K) Deficiency Signal"
        def_reason = "Poor grain/pod filling or weak stems can indicate low Potash (K)."
        remedies = "1. **Clean Wood Ash (Controlled Amount):** Avoid excess on alkaline soils.\n2. **Panchagavya / Bio-Potash Tonic:** 250–300 ml per 15L pump."
    else:
        def_title = "N, P, K Balance"
        def_reason = "Review N, P, and K needs alongside crop stage."
        remedies = "1. **Jeevamrut:** 1 L per 15L pump.\n2. **Panchagavya:** 250 ml per 15L pump."
    en_md = f"**Crop:** {crop_name}\n\n**Priority Nutrients:** **{top_elem}** — {crop_note}\n\n**{def_title}:** {def_reason}\n\n**Natural Remedies (15L Pump / 1 Bigha = 24 Gundha):**\n{remedies}\n\n*Note: Preliminary symptom-based guide; consult an agriculture expert or lab for soil testing.*"
    return translate_block_cached(en_md, lang_code, is_html=False)

# --- Session State ---
for k, v in {
    'live_location': None, 'live_lat': None, 'live_lon': None,
    'last_gps': None, 'gps_locked': False,
    'last_analysis_report': None, 'last_report_lang': None,
    'last_analysis_weather': None, 'last_yt_keywords': [],
    'last_scanned_photos': [],
    'last_is_blocked': False, 'last_audio_b64': None, 'last_audio_lang': None, 'last_audio_err': None,
    'just_scanned': False, 'soil_moisture_result': None,
    'seed_coating_html': None, 'booster_result': None, 'npk_result': None,
    'active_lang_code': target_lang_code
}.items():
    if k not in st.session_state:
        st.session_state[k] = get_auto_location() if k == 'live_location' else v

if st.session_state.active_lang_code != target_lang_code:
    st.session_state.active_lang_code = target_lang_code
    st.session_state.seed_coating_html = None
    st.session_state.npk_result = None
    st.session_state.booster_result = None
    st.session_state.soil_moisture_result = None

if "manual_loc_input" not in st.session_state:
    st.session_state["manual_loc_input"] = st.session_state.live_location

def apply_gps_coords(lat, lon):
    lat_r = round(float(lat), 5)
    lon_r = round(float(lon), 5)
    if st.session_state.last_gps != (lat_r, lon_r):
        st.session_state.last_gps = (lat_r, lon_r)
        st.session_state.live_lat = lat_r
        st.session_state.live_lon = lon_r
        st.session_state.gps_locked = True
        detected_place = get_location_from_coords(lat_r, lon_r)
        st.session_state.live_location = detected_place
        st.session_state["manual_loc_input"] = detected_place

def on_manual_loc_change():
    new_val = st.session_state.get("manual_loc_input", "").strip()
    if new_val and new_val != st.session_state.live_location:
        st.session_state.live_location = new_val
        st.session_state.live_lat = None
        st.session_state.live_lon = None
        st.session_state.gps_locked = False

# --- લાઈવ GPS લોકેશન, ઓડિયો અને વિઝિટર કાર્ડ ---
st.markdown("<div class='custom-card'>", unsafe_allow_html=True)

if HAS_JS_EVAL and not st.session_state.gps_locked:
    try:
        auto_gps = get_geolocation(component_key="auto_gps_tracker")
        if isinstance(auto_gps, dict):
            coords = auto_gps.get("coords") or {}
            a_lat = coords.get("latitude")
            a_lon = coords.get("longitude")
            if a_lat is not None and a_lon is not None:
                apply_gps_coords(a_lat, a_lon)
    except Exception:
        pass

if HAS_GEOLOCATION:
    col_gps_text, col_gps_btn = st.columns([4, 1])
    with col_gps_text:
        st.markdown(f"<p style='margin-top:8px; font-weight:bold; color:#1b5e20;'>{ui['gps_hint']}</p>", unsafe_allow_html=True)
    with col_gps_btn:
        gps_data = streamlit_geolocation()

    if gps_data and gps_data.get("latitude") is not None and gps_data.get("longitude") is not None:
        apply_gps_coords(gps_data["latitude"], gps_data["longitude"])

st.success(f"{ui['loc']} **{st.session_state.live_location}**")

if st.session_state.live_lat is not None and st.session_state.live_lon is not None:
    st.markdown(
        f"<div class='gps-coords-pill'>{ui['gps_coords_lbl']} {st.session_state.live_lat:.5f} &nbsp;|&nbsp; {ui['gps_lon_lbl']} {st.session_state.live_lon:.5f}</div>",
        unsafe_allow_html=True
    )

st.text_input(
    ui['manual_loc_ph'],
    key="manual_loc_input",
    on_change=on_manual_loc_change,
    label_visibility="collapsed"
)

voice_enabled = st.toggle(ui['audio'], value=True)

st.markdown(f"""
<div style='margin-top: 15px; padding-top: 15px; border-top: 1px dashed #c8e6c9; text-align: center;'>
    <span style='font-weight: bold; color: #1b5e20; margin-right: 10px;'>{ui['visitors']}</span>
    <img src="https://api.visitorbadge.io/api/visitors?path=ai_krushi_kavach_project_2026&countColor=%232e7d32" alt="Visitor Count" style="vertical-align: middle;">
</div>
""", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# ==========================================================
# 🌱 ફ્રન્ટ પેજ: વાવણીની શરૂઆત: પ્રાકૃતિક બીજ કોટિંગ
# ==========================================================
st.markdown("<div class='seed-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='seed-title'>{ui['seed_title']}</div>", unsafe_allow_html=True)
st.caption(ui['seed_sub'])

seed_crop_options = list(SEED_COATING_DB.get(target_lang_code, SEED_COATING_DB["en"]).keys())
s_col1, s_col2 = st.columns([2.2, 1])
with s_col1:
    selected_seed_crop = st.selectbox(ui['seed_crop_lbl'], seed_crop_options, key=f"seed_crop_{target_lang_code}")
with s_col2:
    seed_qty_kg = st.number_input(ui['seed_kg_lbl'], min_value=1, max_value=200, value=5, step=1, key="seed_qty_kg")

if st.button(ui['seed_btn'], key="btn_seed_coating"):
    with st.spinner(ui['translating_msg'] if target_lang_code not in ("gu", "hi", "en") else ui['scan_msg']):
        st.session_state.seed_coating_html = build_seed_coating_html(selected_seed_crop, seed_qty_kg, target_lang_code)

if st.session_state.seed_coating_html:
    st.markdown(f"<div class='seed-box'>{st.session_state.seed_coating_html}</div>", unsafe_allow_html=True)
    seed_yt_map = {
        "gu": "બીજામૃત થી બીજ માવજત કરવાની રીત પ્રાકૃતિક ખેતી",
        "hi": "बीजामृत से बीज उपचार करने की विधि प्राकृतिक खेती",
        "mr": "बीजामृत बीज प्रक्रिया कशी करावी नैसर्गिक शेती",
        "pa": "ਬੀਜਾਮ੍ਰਿਤ ਨਾਲ ਬੀਜ ਸੋਧਣ ਦਾ ਤਰੀਕਾ ਕੁਦਰਤੀ ਖੇਤੀ",
        "bn": "বীজামৃত দিয়ে বীজ শোধন পদ্ধতি প্রাকৃতিক কৃষি",
        "ta": "பீஜாமிர்தம் விதை நேர்த்தி செய்முறை இயற்கை விவசாயம்",
        "te": "బీజామృతం విత్తన శుద్ధి తయారీ విధానం సహజ వ్యవసాయం",
        "kn": "ಬೀಜಾಮೃತ ಬೀಜೋಪಚಾರ ಮಾಡುವ ವಿಧಾನ ನೈಸರ್ಗಿಕ ಕೃಷಿ",
        "ml": "ബീജാമൃതം വിത്ത് പരിചരണം ഉണ്ടാക്കുന്ന വിധം പ്രകൃതി കൃഷി",
        "or": "ବୀଜାମୃତ ବିହନ ବିଶୋଧନ ପ୍ରସ୍ତୁତି ପ୍ରଣାଳୀ ପ୍ରାକୃତିକ କୃଷି"
    }
    seed_yt_q = urllib.parse.quote_plus(seed_yt_map.get(target_lang_code, "how to do Beejamrut seed treatment natural farming"))
    st.markdown(
        f'<div class="action-container"><a href="https://www.youtube.com/results?search_query={seed_yt_q}" target="_blank" class="action-btn btn-yt">{ui["seed_yt_btn"]}</a></div>',
        unsafe_allow_html=True
    )

st.markdown("</div>", unsafe_allow_html=True)

# --- 📸 ફોટો અપલોડ (AI રોગ નિદાન) ---
st.markdown(f"<div class='custom-card'><div class='section-title'>{ui['photo']}</div>", unsafe_allow_html=True)
st.info(ui['help'])
uploaded_files = st.file_uploader(ui['btn_up'], type=["jpg", "jpeg", "png"], accept_multiple_files=True, label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)

# --- પ્રોસેસિંગ (ChatGPT GPT-4o-Mini) ---
if uploaded_files:
    image_preview = st.empty()
    with image_preview.container():
        st.markdown(f"<div class='custom-card'><div class='section-title'>🖼 ({len(uploaded_files)})</div>", unsafe_allow_html=True)
        per_row = min(len(uploaded_files), 3)
        for r_start in range(0, len(uploaded_files), per_row):
            row_files = uploaded_files[r_start:r_start + per_row]
            cols = st.columns(len(row_files))
            for idx, file in enumerate(row_files):
                cols[idx].image(file, use_container_
