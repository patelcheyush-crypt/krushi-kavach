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

try:
    from PIL import Image, ImageOps
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from streamlit_js_eval import get_geolocation
    HAS_JS_EVAL = True
except ImportError:
    HAS_JS_EVAL = False

try:
    from streamlit_geolocation import streamlit_geolocation
    HAS_GEOLOCATION = True
except ImportError:
    HAS_GEOLOCATION = False

# --- પેજ સેટિંગ ---
st.set_page_config(page_title="AI કૃષિ કવચ", page_icon="🛡️", layout="centered", initial_sidebar_state="collapsed")

# --- CSS ---
st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.stApp { background-color: #f4f7f6; }
.banner-container { width: 100%; border-radius: 20px; overflow: hidden; box-shadow: 0 8px 25px rgba(27,94,32,0.28); margin-top: -55px; margin-bottom: 18px; border: 3px solid #2e7d32; background: #1b5e20; }
.banner-container img { width: 100%; display: block; object-fit: cover; }
.banner-fallback { background: linear-gradient(135deg, #1b5e20, #2e7d32, #388e3c); padding: 28px 20px; border-radius: 20px; text-align: center; color: white; box-shadow: 0 6px 20px rgba(27,94,32,0.35); margin-top: -55px; margin-bottom: 18px; border: 2px solid #a5d6a7; }
.banner-fallback h1 { font-size: clamp(28px, 6.5vw, 40px); font-weight: 900; margin: 0; color: #fff; }
.banner-fallback p { font-size: clamp(14px, 3.2vw, 17px); margin: 6px 0 0 0; font-weight: bold; color: #ffe082; }
.banner-tag { background: rgba(255,255,255,0.16); padding: 4px 12px; border-radius: 20px; display: inline-block; font-size: 13px; font-weight: bold; margin-bottom: 8px; border: 1px solid rgba(255,255,255,0.35); color: #fff; }
.lang-box { background: #fff; padding: 14px 18px; border-radius: 15px; box-shadow: 0 4px 14px rgba(0,0,0,0.06); margin-bottom: 20px; border-left: 5px solid #2e7d32; }
.info-card { background: #fff; padding: 20px; border-radius: 15px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); margin-bottom: 25px; border-top: 5px solid #ff9800; text-align: center; }
.info-title { color: #1b5e20; font-size: clamp(20px, 4vw, 24px); font-weight: 900; margin-bottom: 5px; }
.info-highlight { color: #e65100; font-size: clamp(15px, 3.5vw, 18px); font-weight: 800; margin: 8px 0; }
.info-text { font-size: clamp(14px, 3vw, 16px); color: #424242; margin-bottom: 5px; line-height: 1.5; }
.info-date-venue { color: #d32f2f; font-weight: 900; font-size: clamp(15px, 3vw, 17px); margin-bottom: 10px; background: #ffebee; padding: 6px 12px; border-radius: 8px; display: inline-block; }
.custom-card, .seed-card, .booster-card, .npk-card { background: #fff; padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.06); margin-bottom: 25px; }
.custom-card { border-top: 5px solid #4caf50; }
.seed-card { border-top: 5px solid #689f38; }
.npk-card { border-top: 5px solid #00897b; }
.booster-card { border-top: 5px solid #ef6c00; }
.section-title { color: #1b5e20; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 15px; border-bottom: 2px dashed #c8e6c9; padding-bottom: 10px; }
.seed-title { color: #33691e; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 10px; border-bottom: 2px dashed #dcedc8; padding-bottom: 10px; }
.npk-title { color: #00695c; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #b2dfdb; padding-bottom: 10px; }
.booster-title { color: #e65100; font-size: clamp(18px, 4vw, 22px); font-weight: bold; margin-bottom: 12px; border-bottom: 2px dashed #ffe0b2; padding-bottom: 10px; }
div.stButton > button:first-child { background: linear-gradient(90deg, #43a047, #2e7d32); color: white; border-radius: 50px; font-size: clamp(15px, 3.8vw, 19px); font-weight: bold; padding: 10px 18px; border: none; box-shadow: 0 6px 15px rgba(46,125,50,0.35); transition: 0.3s; width: 100%; }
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
.scanner-line { position: absolute; top: 0; left: 0; width: 100%; height: 4px; background: #39ff14; box-shadow: 0 0 12px #39ff14, 0 0 24px #39ff14; animation: scan 1.5s infinite linear; }
@keyframes scan { 0% { top: 0%; opacity: 0; } 10% { opacity: 1; } 90% { opacity: 1; } 100% { top: 100%; opacity: 0; } }
.wa-note { text-align: center; font-size: 12px; color: #d32f2f; margin-top: 5px; font-weight: bold; }
.soil-prompt-box { background: #f1f8e9; border-left: 5px solid #2e7d32; padding: 15px; border-radius: 12px; margin-top: 18px; }
.npk-box { background: #e0f2f1; border-left: 5px solid #00695c; padding: 15px; border-radius: 12px; margin-top: 12px; line-height: 1.65; color: #1b262c; }
.seed-box { background: #f9fbe7; border-left: 5px solid #558b2f; padding: 16px; border-radius: 12px; margin-top: 14px; line-height: 1.65; color: #1b262c; }
.disclaimer-box { background: #fff8e1; border-left: 5px solid #f57c00; padding: 13px 15px; border-radius: 12px; margin-top: 16px; font-size: 13.5px; color: #4e342e; line-height: 1.55; }
.gps-coords-pill { background: #e8f5e9; border: 1px solid #81c784; color: #1b5e20; padding: 7px 12px; border-radius: 10px; font-size: 13px; font-weight: 700; margin-top: -6px; margin-bottom: 10px; }
.stMarkdown table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13.5px; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.stMarkdown th { background-color: #2e7d32; color: white; padding: 9px 6px; text-align: left; font-weight: bold; }
.stMarkdown td { padding: 8px 6px; border-bottom: 1px solid #e0e0e0; background-color: #fff; color: #212121; }
.stMarkdown tr:nth-child(even) td { background-color: #f1f8e9; }
</style>
""", unsafe_allow_html=True)

def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

def render_top_banner():
    try:
        for fname in os.listdir("."):
            if fname.lower() in ("banner.png", "banner.jpg", "banner.jpeg", "banner.webp"):
                with open(fname, "rb") as f:
                    b64_b = base64.b64encode(f.read()).decode("utf-8")
                ext = fname.lower().split(".")[-1]
                mime = "image/png" if ext == "png" else ("image/webp" if ext == "webp" else "image/jpeg")
                st.markdown(f'<div class="banner-container"><img src="data:{mime};base64,{b64_b}" alt="AI કૃષિ કવચ બેનર"></div>', unsafe_allow_html=True)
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

# 🌟 ૧૧ ભાષાઓનું સંપૂર્ણ સેટિંગ 🌟
LANGUAGES = {
    "ગુજરાતી (Gujarati)": "gu", "हिंदी (Hindi)": "hi", "English": "en",
    "मराठी (Marathi)": "mr", "বাংলা (Bengali)": "bn", "తెలుగు (Telugu)": "te",
    "தமிழ் (Tamil)": "ta", "ಕನ್ನಡ (Kannada)": "kn", "ଓଡ଼ିଆ (Odia)": "or",
    "മലയാളം (Malayalam)": "ml", "ਪੰਜਾਬੀ (Punjabi)": "pa"
}

LANG_META = {
    "gu": ("Gujarati", "ગુજરાતી", "Gujarati script", "Noto Sans Gujarati"),
    "hi": ("Hindi", "हिंदी", "Devanagari script", "Noto Sans Devanagari"),
    "en": ("English", "English", "English (Latin) script", "Noto Sans"),
    "mr": ("Marathi", "मराठी", "Devanagari script", "Noto Sans Devanagari"),
    "bn": ("Bengali", "বাংলা", "Bengali script", "Noto Sans Bengali"),
    "te": ("Telugu", "తెలుగు", "Telugu script", "Noto Sans Telugu"),
    "ta": ("Tamil", "தமிழ்", "Tamil script", "Noto Sans Tamil"),
    "kn": ("Kannada", "ಕನ್ನಡ", "Kannada script", "Noto Sans Kannada"),
    "or": ("Odia", "ଓଡ଼ିଆ", "Odia script", "Noto Sans Oriya"),
    "ml": ("Malayalam", "മലയാളം", "Malayalam script", "Noto Sans Malayalam"),
    "pa": ("Punjabi", "ਪੰਜਾਬੀ", "Gurmukhi script", "Noto Sans Gurmukhi")
}

HOW_TO_MAKE = {
    "gu": "બનાવવાની રીત", "hi": "बनाने की विधि", "en": "how to make",
    "mr": "बनवण्याची पद्धत", "bn": "তৈরির পদ্ধতি", "te": "తయారీ విధానం",
    "ta": "செய்முறை", "kn": "ತಯಾರಿಸುವ ವಿಧಾನ", "or": "ପ୍ରସ୍ତୁତି ପ୍ରଣାଳୀ",
    "ml": "ഉണ്ടാക്കുന്ന വിധം", "pa": "ਬਣਾਉਣ ਦਾ ਤਰੀਕਾ"
}

YT_CONTEXT = {
    "gu": "પ્રાકૃતિક ખેતી", "hi": "प्राकृतिक खेती", "en": "natural farming",
    "mr": "नैसर्गिक शेती", "bn": "প্রাকৃতিক কৃষি", "te": "సహజ వ్యవసాయం",
    "ta": "இயற்கை விவசாயம்", "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ", "or": "ପ୍ରାକୃତିକ କୃଷି",
    "ml": "പ്രകൃതി കൃഷി", "pa": "ਕੁਦਰਤੀ ਖੇਤੀ"
}

TTS_GREETING = {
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

st.markdown("<div class='lang-box'>", unsafe_allow_html=True)
selected_lang = st.selectbox("🌐 ભાષા પસંદ કરો / भाषा चुनें / Select Language:", list(LANGUAGES.keys()), key="main_language_selector")
st.markdown("</div>", unsafe_allow_html=True)

target_lang_code = LANGUAGES[selected_lang]
t_en, t_native, t_script, t_font = LANG_META.get(target_lang_code, LANG_META["en"])
target_lang_full = f"{t_en} ({t_native})"

REPORT_HEADINGS = {
    "gu": {
        "h1": "પાક/છોડ, રોગની ઓળખ અને તીવ્રતા (%)",
        "h2": "🌿 શ્રેષ્ઠ પ્રાકૃતિક ઉપાયો (બનાવવાની સંપૂર્ણ રીત અને માપ)",
        "h3": "હવામાન, ભેજ અને છંટકાવનો શ્રેષ્ઠ સમય",
        "h4": "પાન પરથી NPK ઊણપ ખ્યાલ (અલગ ખાતરની જરૂર છે કે નહીં?)",
        "h5": "રાસાયણિક દવાઓ (માત્ર કટોકટી વિકલ્પ — એક જ કન્ટેન્ટ, ૩ દવા, કંપની, પેક સાઈઝ અને ઓછાથી વધુ ભાવ)",
        "h6": "માપની ગણતરી અને સાવચેતી (૧ વીઘા = ૨૪ ગુંઠા)",
        "t_cols": "| ક્રમ | દવાનું નામ | કંપનીનું નામ | પેક સાઈઝ (ml/ગ્રામ) | અંદાજિત ભાવ (₹) |",
        "r1": "૧. મુખ્ય સૌથી અસરકારક ઉપાય", "r2": "૨. શક્તિશાળી સહાયક ઉપાય", "r3": "૩. રોગપ્રતિકારક અને નિવારણ ઉપાય",
        "r_name": "પ્રાકૃતિક ઉપાયનું નામ", "r_ing": "જરૂરી સામગ્રી", "r_prep": "બનાવવાની અને તૈયાર કરવાની સંપૂર્ણ રીત",
        "r_pump": "૧૫ લિટર પંપમાં ચોક્કસ માપ", "r_bigha": "૧ વીઘા (૨૪ ગુંઠા = ૩ પંપ = ૪૫ લિટર પાણી) માટે કુલ માપ",
        "r_spray": "છંટકાવ/ઉપયોગની રીત અને ગાળો", "tech_lbl": "ટેકનિકલ કન્ટેન્ટ (Technical Content)", "pack_lbl": "સરખામણી માટે પેક સાઈઝ"
    },
    "hi": {
        "h1": "फसल/पौधे, रोग की पहचान और तीव्रता (%)",
        "h2": "🌿 सर्वश्रेष्ठ प्राकृतिक उपाय (बनाने की पूरी विधि और माप)",
        "h3": "मौसम, नमी और छिड़काव का सही समय",
        "h4": "पत्ते से NPK कमी की समझ (क्या अलग खाद की आवश्यकता है?)",
        "h5": "रासायनिक दवाएं (केवल आपातकालीन विकल्प — एक ही कंटेंट, 3 दवाएं, कंपनी, पैक साइज और कम से अधिक भाव)",
        "h6": "माप की गणना और सावधानियां (1 बीघा = 24 गुंठा)",
        "t_cols": "| क्रम | दवा का नाम | कंपनी का नाम | पैक साइज (ml/ग्राम) | अनुमानित भाव (₹) |",
        "r1": "1. मुख्य सबसे असरदार उपाय", "r2": "2. शक्तिशाली सहायक उपाय", "r3": "3. रोग प्रतिरोधक और निवारण उपाय",
        "r_name": "प्राकृतिक उपाय का नाम", "r_ing": "आवश्यक सामग्री", "r_prep": "बनाने और तैयार करने की पूरी विधि",
        "r_pump": "15 लीटर पंप में सटीक माप", "r_bigha": "1 बीघा (24 गुंठा = 3 पंप = 45 लीटर पानी) के लिए कुल माप",
        "r_spray": "छिड़काव/उपयोग की विधि और अंतराल", "tech_lbl": "टेक्निकल कंटेंट (Technical Content)", "pack_lbl": "तुलना के लिए पैक साइज"
    },
    "en": {
        "h1": "Crop/Plant, Disease Identification & Severity (%)",
        "h2": "🌿 Best Natural/Organic Remedies (Complete Preparation Method & Dosage)",
        "h3": "Weather, Humidity & Best Spray Time",
        "h4": "Leaf NPK Deficiency Insight (Is Extra Fertilizer Needed?)",
        "h5": "Chemical Medicines (Emergency Fallback Only — Same Content, 3 Medicines, Companies, Pack Size & Low-to-High Price)",
        "h6": "Measurement Calculation & Safety Precautions (1 Bigha = 24 Gundha)",
        "t_cols": "| No. | Medicine Name | Company Name | Pack Size (ml/g) | Est. Price (₹) |",
        "r1": "1. Primary Most Effective Remedy", "r2": "2. Strong Supporting Remedy", "r3": "3. Immunity & Preventive Remedy",
        "r_name": "Natural Remedy Name", "r_ing": "Required Ingredients", "r_prep": "Complete Step-by-Step Preparation Method",
        "r_pump": "Exact Dose per 15-Liter Pump", "r_bigha": "Total Quantity for 1 Bigha (24 Gundha = 3 Pumps = 45L Water)",
        "r_spray": "Spraying/Application Method & Interval", "tech_lbl": "Technical Content", "pack_lbl": "Pack Size Compared"
    }
}
rep_h = REPORT_HEADINGS.get(target_lang_code, REPORT_HEADINGS["en"])

UI_DICT = {
    "gu": {
        "app_brand": "🛡️ AI કૃષિ કવચ", "app_tagline": "પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક",
        "school_name": "શ્રી ચિત્રાસર પ્રાથમિક શાળા", "school_addr": "મુ. ચિત્રાસર, તા. ખેડા, જી. ખેડા",
        "fair_title": "જિલ્લા કક્ષાનું વિજ્ઞાન, ગણિત અને પર્યાવરણ પ્રદર્શન : ૨૦૨૬-૨૭", "venue": "📍 સ્થળ: કઠલાલ",
        "main_topic_lbl": "મુખ્ય વિષય:", "main_topic": "ટકાઉ અને વિકસિત ભારત માટે વિજ્ઞાન, ટેકનોલોજી અને ઈનોવેશન",
        "students_lbl": "👨‍🎓 બાળ વૈજ્ઞાનિકો:", "student1": "૧. મેઘાબેન દશરથભાઈ સોઢાપરમાર", "student2": "૨. ડિમ્પલબેન કાનજીભાઈ ઠાકોર",
        "guide_lbl": "👨‍🏫 માર્ગદર્શક શિક્ષક:", "guide_name": "ચેયુષભાઈ એન પટેલ",
        "loc": "📍 લાઈવ લોકેશન:", "gps_hint": "📡 સચોટ લાઈવ GPS (અક્ષાંશ-રેખાંશ) ટ્રેક કરવા બાજુના બટન પર ક્લિક કરો:",
        "gps_coords_lbl": "🛰️ સચોટ GPS લોક — અક્ષાંશ (Lat):", "gps_lon_lbl": "રેખાંશ (Lon):",
        "manual_loc_ph": "જો લોકેશનમાં સુધારો કરવો હોય તો અહીં લખો:",
        "seed_title": "🌱 વાવણીની શરૂઆત: પ્રાકૃતિક બીજ કોટિંગ",
        "seed_sub": "પ્રાકૃતિક બીજ કોટિંગ અને તેની રીત — બિયારણને ફૂગ, મૂળનો સડો અને જમીનની જીવાતથી બચાવવા તથા મજબૂત ઉગાવા માટે પાક પસંદ કરો:",
        "seed_crop_lbl": "વાવણીનો પાક પસંદ કરો:", "seed_kg_lbl": "બિયારણ કેટલા કિલો છે?",
        "seed_btn": "🌱 પ્રાકૃતિક બીજ કોટિંગની રીત જુઓ", "seed_yt_btn": "▶️ બીજામૃતથી બીજ કોટિંગ કરવાની રીત (YouTube)",
        "photo": "📸 પાક/છોડનો ફોટો પાડો (AI રોગ નિદાન)",
        "help": "💡 શ્રેષ્ઠ અને ચોક્કસ નિદાન માટે: બીમાર પાન (ઉપર અને નીચેની બાજુ) તથા આખા છોડના ૨ થી ૫ સાફ ફોટા અપલોડ કરો.",
        "btn_up": "અહીં ક્લિક કરી ફોટો પાડો", "btn_scan": "🚀 વિશ્લેષણ કરો", "scan_msg": "🔍 AI સ્કેન કરી રહ્યું છે...",
        "force_scan_btn": "🌿 ફોટામાં પાંદડું છે — સીધું વિશ્લેષણ કરો",
        "translate_btn": "🌐 આ રિપોર્ટને ગુજરાતીમાં બદલો અને સાંભળો", "translating_msg": "🌐 પસંદ કરેલી ભાષામાં રિપોર્ટ તૈયાર થઈ રહ્યો છે...",
        "yt_title": "🎥 સૂચવેલી પ્રાકૃતિક દવા બનાવવાની રીતના સીધા YouTube વિડિયો",
        "pdf_sec_title": "📄 ફોટા સાથેનો સંપૂર્ણ PDF રિપોર્ટ (ડાઉનલોડ અને WhatsApp શેર)",
        "pdf_dl_btn": "📄 ફોટા સાથેનો રિપોર્ટ PDF બનાવો", "pdf_share_btn": "📲 ફોટા સાથેનો PDF WhatsApp માં શેર કરો",
        "pdf_photo_lbl": "📸 ખેડૂતે અપલોડ કરેલો પાક/છોડનો ફોટો", "pdf_making": "⏳ ફોટા સાથેનો PDF રિપોર્ટ તૈયાર થઈ રહ્યો છે...",
        "pdf_done_dl": "✅ PDF રિપોર્ટ ડાઉનલોડ થઈ ગયો છે! હવે તમે તેને WhatsApp માં પણ શેર કરી શકો છો.",
        "pdf_done_share": "✅ PDF શેર કરવા માટે તૈયાર છે!", "pdf_err": "⚠️ PDF લોડ થઈ રહ્યું છે — ૨ સેકન્ડ પછી ફરી ક્લિક કરો.",
        "dash": "🛠️ ખેડૂત/ગાર્ડન હેલ્પલાઇન ડેશબોર્ડ", "wa": "💬 WhatsApp માં ટેક્સ્ટ શેર કરો",
        "wa_note": "(ફોટા સાથે મોકલવા ઉપરનું PDF બટન વાપરો)", "agro": "📍 નજીકનો એગ્રો/નર્સરી સ્ટોર",
        "call": "📞 કિસાન કોલ સેન્ટર", "pm": "🌾 પાક વીમા યોજના", "dl": "📝 સાદો ટેક્સ્ટ રિપોર્ટ (.txt) સેવ કરો",
        "audio": "🔊 ઓડિયો રિપોર્ટ સાંભળો", "visitors": "👁️ કુલ મુલાકાતીઓ:",
        "soil_q_title": "🌱 શું તમારે તમારી જમીનમાં રહેલો ભેજ (Soil Moisture) પણ જાણવો છે?",
        "soil_q_desc": "દવા કે પ્રાકૃતિક દ્રાવણ છાંટવાની માહિતી તો તમને મળી ગઈ, પરંતુ જો તમે <b>સેટેલાઇટ ડેટા + માટીનો ફોટો</b> આપો તો જમીનના ભેજનો અંદાજ પણ જાણી શકાય — જેથી <b>દવા છાંટવાની ચોકસાઈ (Spray Accuracy)</b> ની વધુ સારી ખબર પડે. (આ વિકલ્પ વૈકલ્પિક છે)",
        "soil_exp": "🛰️📸 જમીનનો ભેજ (Satellite + માટીનો ફોટો) તપાસો", "soil_up": "ખેતરની માટીનો ફોટો અપલોડ કરો",
        "soil_btn": "🌱 જમીન ભેજ અને છંટકાવ ચોકસાઈ જાણો",
        "npk_title": "🧪 લક્ષણો અને પાક મુજબ NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય",
        "npk_sub": "ફોટો અને API ખર્ચ વગર: પાક અને દેખાતા લક્ષણો પસંદ કરો — કયું તત્વ (N, P કે K) વધુ જરૂરી છે અને કયા પ્રાકૃતિક ઉપાયો યોગ્ય છે તે તરત જાણો.",
        "npk_crop_lbl": "પાક પસંદ કરો:", "npk_sym_lbl": "પાક/છોડમાં દેખાતા મુખ્ય લક્ષણો:", "npk_btn": "🧪 NPK ખ્યાલ અને પ્રાકૃતિક ઉપાય જુઓ",
        "booster_title": "🚀 રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર",
        "booster_sub": "માત્ર પ્રાકૃતિક ઉપાયો (૨ થી ૩ શ્રેષ્ઠ વિકલ્પો): પાકની ઉંમર (દિવસો) મુજબ રોગ પ્રતિકારક શક્તિ અને ઉત્પાદન બૂસ્ટર પ્લાન.",
        "booster_crop_lbl": "પાક પસંદ કરો:", "booster_age_lbl": "પાકની ઉંમર (દિવસોમાં):", "booster_goal_lbl": "મુખ્ય લક્ષ્ય:",
        "booster_photo_lbl": "પાકનો ફોટો (વૈકલ્પિક)", "booster_btn": "⚡ પ્રાકૃતિક બૂસ્ટર પ્લાન તૈયાર કરો",
        "ai_disclaimer_title": "⚠️ મહત્વની નોંધ (AI માર્ગદર્શન):",
        "ai_disclaimer_text": "અહીં આપેલા તમામ પરિણામો અને રિપોર્ટ એડવાન્સ આર્ટિફિશિયલ ઇન્ટેલિજન્સ (AI) ના ઉપયોગથી પ્રાથમિક માર્ગદર્શન માટે તૈયાર કરવામાં આવ્યા છે. વધુ ચોકસાઈ અને ગંભીર પરિસ્થિતિમાં સ્થાનિક કૃષિ નિષ્ણાત અથવા કૃષિ વિજ્ઞાન કેન્દ્ર (KVK) ની સલાહ અવશ્ય લેવી."
    },
    "hi": {
        "app_brand": "🛡️ AI कृषि कवच", "app_tagline": "प्राकृतिक पहल से फसल, प्रकृति और पैसों का रक्षक",
        "school_name": "श्री चित्रासर प्राथमिक शाला", "school_addr": "मु. चित्रासर, ता. खेड़ा, जिला खेड़ा",
        "fair_title": "जिला स्तरीय विज्ञान, गणित और पर्यावरण प्रदर्शनी : 2026-27", "venue": "📍 स्थान: कठलाल",
        "main_topic_lbl": "मुख्य विषय:", "main_topic": "टिकाऊ और विकसित भारत के लिए विज्ञान, प्रौद्योगिकी और नवाचार",
        "students_lbl": "👨‍🎓 बाल वैज्ञानिक:", "student1": "1. मेघाबेन दशरथभाई सोढापरमार", "student2": "2. डिम्पलबेन कानजीभाई ठाकोर",
        "guide_lbl": "👨‍🏫 मार्गदर्शक शिक्षक:", "guide_name": "चेयुषभाई एन पटेल",
        "loc": "📍 लाइव लोकेशन:", "gps_hint": "📡 सटीक लाइव GPS (अक्षांश-देशांतर) ट्रैक करने के लिए बटन पर क्लिक करें:",
        "gps_coords_lbl": "🛰️ सटीक GPS लॉक — अक्षांश (Lat):", "gps_lon_lbl": "देशांतर (Lon):",
        "manual_loc_ph": "यदि लोकेशन में सुधार करना हो तो यहाँ लिखें:",
        "seed_title": "🌱 बुवाई की शुरुआत: प्राकृतिक बीज कोटिंग",
        "seed_sub": "प्राकृतिक बीज कोटिंग और उसकी विधि — बीज को फफूंद, जड़ सड़न और मिट्टी के कीटों से बचाने व मजबूत अंकुरण के लिए फसल चुनें:",
        "seed_crop_lbl": "बुवाई की फसल चुनें:", "seed_kg_lbl": "बीज कितने किलो है?",
        "seed_btn": "🌱 प्राकृतिक बीज कोटिंग की विधि देखें", "seed_yt_btn": "▶️ बीजामृत से बीज कोटिंग करने की विधि (YouTube)",
        "photo": "📸 फसल/पौधे की फोटो लें (AI रोग निदान)",
        "help": "💡 सर्वोत्तम और सटीक निदान के लिए: बीमार पत्ते (ऊपर और नीचे की तरफ) तथा पूरे पौधे की 2 से 5 साफ फोटो अपलोड करें।",
        "btn_up": "फोटो अपलोड करने के लिए क्लिक करें", "btn_scan": "🚀 विश्लेषण करें", "scan_msg": "🔍 AI स्कैन कर रहा है...",
        "force_scan_btn": "🌿 फोटो में पत्ता है — सीधा विश्लेषण करें",
        "translate_btn": "🌐 इस रिपोर्ट का हिंदी में अनुवाद करें और सुनें", "translating_msg": "🌐 चुनी गई भाषा में रिपोर्ट तैयार हो रही है...",
        "yt_title": "🎥 सुझाई गई प्राकृतिक दवा बनाने की विधि के सीधे YouTube वीडियो",
        "pdf_sec_title": "📄 फोटो सहित संपूर्ण PDF रिपोर्ट (डाउनलोड और WhatsApp शेयर)",
        "pdf_dl_btn": "📄 फोटो सहित रिपोर्ट PDF बनाएं", "pdf_share_btn": "📲 फोटो सहित PDF WhatsApp पर शेयर करें",
        "pdf_photo_lbl": "📸 किसान द्वारा अपलोड की गई फसल/पौधे की फोटो", "pdf_making": "⏳ फोटो सहित PDF रिपोर्ट तैयार हो रही है...",
        "pdf_done_dl": "✅ PDF रिपोर्ट डाउनलोड हो गई है! अब आप इसे WhatsApp पर भी शेयर कर सकते हैं।",
        "pdf_done_share": "✅ PDF शेयर करने के लिए तैयार है!", "pdf_err": "⚠️ PDF लोड हो रहा है — 2 सेकंड बाद फिर क्लिक करें।",
        "dash": "🛠️ किसान/गार्डन हेल्पलाइन डैशबोर्ड", "wa": "💬 WhatsApp पर टेक्स्ट शेयर करें",
        "wa_note": "(फोटो सहित भेजने के लिए ऊपर का PDF बटन उपयोग करें)", "agro": "📍 नजदीकी एग्रो/नर्सरी स्टोर",
        "call": "📞 किसान कॉल सेंटर", "pm": "🌾 फसल बीमा योजना", "dl": "📝 साधारण टेक्स्ट रिपोर्ट (.txt) सेव करें",
        "audio": "🔊 ऑडियो रिपोर्ट सुनें", "visitors": "👁️ कुल विज़िटर:",
        "soil_q_title": "🌱 क्या आप अपनी मिट्टी की नमी (Soil Moisture) भी जानना चाहते हैं?",
        "soil_q_desc": "दवा या प्राकृतिक घोल के छिड़काव की जानकारी मिल गई, लेकिन <b>सैटेलाइट डेटा + मिट्टी की फोटो</b> देकर मिट्टी की नमी और <b>छिड़काव सटीकता</b> भी जान सकते हैं। (वैकल्पिक)",
        "soil_exp": "🛰️📸 मिट्टी की नमी (Satellite + मिट्टी की फोटो) जांचें", "soil_up": "खेत की मिट्टी की फोटो अपलोड करें",
        "soil_btn": "🌱 मिट्टी नमी और छिड़काव सटीकता जानें",
        "npk_title": "🧪 लक्षण और फसल अनुसार NPK समझ व प्राकृतिक उपाय",
        "npk_sub": "बिना फोटो और API लागत के: फसल और दिखने वाले लक्षण चुनें — किस तत्व (N, P या K) की आवश्यकता है तुरंत जानें।",
        "npk_crop_lbl": "फसल चुनें:", "npk_sym_lbl": "फसल/पौधे में दिखने वाले मुख्य लक्षण:", "npk_btn": "🧪 NPK समझ और प्राकृतिक उपाय देखें",
        "booster_title": "🚀 रोग प्रतिरोधक शक्तिवर्धक और उत्पादन बूस्टर",
        "booster_sub": "केवल प्राकृतिक उपाय (2 से 3 सर्वश्रेष्ठ विकल्प): फसल की उम्र (दिनों) के अनुसार रोग प्रतिरोधक क्षमता और उत्पादन बूस्टर योजना।",
        "booster_crop_lbl": "फसल चुनें:", "booster_age_lbl": "फसल की उम्र (दिनों में):", "booster_goal_lbl": "मुख्य लक्ष्य:",
        "booster_photo_lbl": "फसल की फोटो (वैकल्पिक)", "booster_btn": "⚡ प्राकृतिक बूस्टर योजना तैयार करें",
        "ai_disclaimer_title": "⚠️ महत्वपूर्ण सूचना (AI मार्गदर्शन):",
        "ai_disclaimer_text": "यहाँ दिए गए सभी परिणाम और रिपोर्ट एडवांस आर्टिफिशियल इंटेलिजेंस (AI) से प्रारंभिक मार्गदर्शन के लिए तैयार किए गए हैं। अधिक सटीकता और गंभीर स्थिति में स्थानीय कृषि विशेषज्ञ या कृषि विज्ञान केंद्र (KVK) की सलाह अवश्य लें।"
    },
    "en": {
        "app_brand": "🛡️ AI Krushi Kavach", "app_tagline": "Protecting Crops, Nature & Money Through Natural Farming",
        "school_name": "Shri Chitrasar Primary School", "school_addr": "Mo. Chitrasar, Tal. Kheda, Dist. Kheda",
        "fair_title": "District-Level Science, Mathematics & Environment Exhibition : 2026-27", "venue": "📍 Venue: Kathlal",
        "main_topic_lbl": "Main Theme:", "main_topic": "Science, Technology and Innovation for a Sustainable and Developed India",
        "students_lbl": "👨‍🎓 Young Scientists:", "student1": "1. Meghaben Dashrathbhai Sodhaparmar", "student2": "2. Dimpalben Kanjibhai Thakor",
        "guide_lbl": "👨‍🏫 Guide Teacher:", "guide_name": "Cheyushbhai N Patel",
        "loc": "📍 Live Location:", "gps_hint": "📡 Tap the button to track exact live GPS coordinates (Lat/Lon):",
        "gps_coords_lbl": "🛰️ Exact GPS Locked — Latitude:", "gps_lon_lbl": "Longitude:",
        "manual_loc_ph": "Edit location manually if needed:",
        "seed_title": "🌱 Pre-Sowing: Natural Seed Coating",
        "seed_sub": "Natural seed coating and method — select your crop to protect seeds from soil fungus, root rot, and soil pests:",
        "seed_crop_lbl": "Select Crop to Sow:", "seed_kg_lbl": "Seed Quantity (kg):",
        "seed_btn": "🌱 View Natural Seed Coating Method", "seed_yt_btn": "▶️ How to Do Beejamrut Seed Coating (YouTube)",
        "photo": "📸 Take Crop/Plant Photo (AI Disease Diagnosis)",
        "help": "💡 For best accuracy: Upload 2 to 5 clear photos of affected leaves (top & underside) and the whole plant.",
        "btn_up": "Click here to upload photo", "btn_scan": "🚀 Analyze Plant", "scan_msg": "🔍 AI is scanning...",
        "force_scan_btn": "🌿 Leaf is visible — Analyze directly",
        "translate_btn": "🌐 Translate this report to English & Listen", "translating_msg": "🌐 Translating report to selected language...",
        "yt_title": "🎥 Direct YouTube Videos for Recommended Natural Remedies",
        "pdf_sec_title": "📄 Complete PDF Report with Photo (Download & WhatsApp Share)",
        "pdf_dl_btn": "📄 Generate PDF Report with Photo", "pdf_share_btn": "📲 Share PDF Report on WhatsApp",
        "pdf_photo_lbl": "📸 Uploaded Crop/Plant Photo", "pdf_making": "⏳ Generating PDF report with photo...",
        "pdf_done_dl": "✅ PDF report downloaded! You can now share it on WhatsApp.",
        "pdf_done_share": "✅ PDF ready to share!", "pdf_err": "⚠️ PDF engine loading — please click again in 2 seconds.",
        "dash": "🛠️ Farmer/Garden Helpline Dashboard", "wa": "💬 Share Text on WhatsApp",
        "wa_note": "(Use the PDF button above to send with photo)", "agro": "📍 Nearby Agro/Nursery Store",
        "call": "📞 Kisan Call Center", "pm": "🌾 Crop Insurance (PMFBY)", "dl": "📝 Save Plain Text Report (.txt)",
        "audio": "🔊 Listen to Audio Report", "visitors": "👁️ Total Visitors:",
        "soil_q_title": "🌱 Would you also like to check your Soil Moisture?",
        "soil_q_desc": "Provide <b>Satellite Data + Soil Photo</b> to also estimate soil moisture and <b>Spray Accuracy</b>. (Optional)",
        "soil_exp": "🛰️📸 Check Soil Moisture (Satellite + Soil Photo)", "soil_up": "Upload a photo of farm soil",
        "soil_btn": "🌱 Check Soil Moisture & Spray Accuracy",
        "npk_title": "🧪 Symptom & Crop-Based NPK Insight and Natural Remedies",
        "npk_sub": "Zero extra API cost: Select crop and visible symptoms to see which nutrient (N, P, or K) needs focus.",
        "npk_crop_lbl": "Select Crop:", "npk_sym_lbl": "Main Symptoms Seen on Crop/Plant:", "npk_btn": "🧪 View NPK Insight & Natural Remedies",
        "booster_title": "🚀 Immunity & Yield Booster",
        "booster_sub": "Natural remedies only (2 to 3 best options): Crop-age based immunity and yield booster plan.",
        "booster_crop_lbl": "Select Crop:", "booster_age_lbl": "Crop Age (in Days):", "booster_goal_lbl": "Main Goal:",
        "booster_photo_lbl": "Crop Photo (Optional)", "booster_btn": "⚡ Generate Natural Booster Plan",
        "ai_disclaimer_title": "⚠️ Important Note (AI Guidance):",
        "ai_disclaimer_text": "All results and reports shown here are generated using advanced Artificial Intelligence (AI) for primary farmer guidance. For higher accuracy and severe conditions, please consult a local agriculture expert or Krishi Vigyan Kendra (KVK)."
    },
    "mr": {"app_brand": "🛡️ AI कृषी कवच", "seed_title": "🌱 पेरणीपूर्वी: नैसर्गिक बीज कोटिंग", "seed_btn": "🌱 नैसर्गिक बीज कोटिंग पद्धत पहा", "photo": "📸 पीक/झाडाचा फोटो घ्या (AI रोग निदान)", "btn_scan": "🚀 विश्लेषण करा", "force_scan_btn": "🌿 फोटोत पान आहे — थेट विश्लेषण करा", "translate_btn": "🌐 हा अहवाल मराठीत भाषांतरित करा आणि ऐका", "pdf_dl_btn": "📄 फोटोसह PDF अहवाल तयार करा", "pdf_share_btn": "📲 PDF WhatsApp वर शेअर करा", "audio": "🔊 ऑडिओ अहवाल ऐका"},
    "pa": {"app_brand": "🛡️ AI ਕ੍ਰਿਸ਼ੀ ਕਵਚ", "seed_title": "🌱 ਬਿਜਾਈ ਤੋਂ ਪਹਿਲਾਂ: ਕੁਦਰਤੀ ਬੀਜ ਕੋਟਿੰਗ", "seed_btn": "🌱 ਕੁਦਰਤੀ ਬੀਜ ਕੋਟਿੰਗ ਤਰੀਕਾ ਵੇਖੋ", "photo": "📸 ਫ਼ਸਲ/ਪੌਦੇ ਦੀ ਫੋਟੋ ਲਓ (AI ਰੋਗ ਜਾਂਚ)", "btn_scan": "🚀 ਵਿਸ਼ਲੇਸ਼ਣ ਕਰੋ", "force_scan_btn": "🌿 ਫੋਟੋ ਵਿੱਚ ਪੱਤਾ ਹੈ — ਸਿੱਧਾ ਵਿਸ਼ਲੇਸ਼ਣ ਕਰੋ", "translate_btn": "🌐 ਇਸ ਰਿਪੋਰਟ ਦਾ ਪੰਜਾਬੀ ਵਿੱਚ ਅਨੁਵਾਦ ਕਰੋ ਅਤੇ ਸੁਣੋ", "pdf_dl_btn": "📄 ਫੋਟੋ ਸਮੇਤ PDF ਰਿਪੋਰਟ ਬਣਾਓ", "pdf_share_btn": "📲 PDF WhatsApp 'ਤੇ ਸ਼ੇਅਰ ਕਰੋ", "audio": "🔊 ਆਡੀਓ ਰਿਪੋਰਟ ਸੁਣੋ"},
    "bn": {"app_brand": "🛡️ AI কৃষি কবচ", "seed_title": "🌱 বপনের আগে: প্রাকৃতিক বীজ কোটিং", "seed_btn": "🌱 প্রাকৃতিক বীজ কোটিং পদ্ধতি দেখুন", "photo": "📸 ফসল/গাছের ছবি তুলুন (AI রোগ নির্ণয়)", "btn_scan": "🚀 বিশ্লেষণ করুন", "force_scan_btn": "🌿 ছবিতে পাতা আছে — সরাসরি বিশ্লেষণ করুন", "translate_btn": "🌐 এই রিপোর্টটি বাংলায় অনুবাদ করুন এবং শুনুন", "pdf_dl_btn": "📄 ছবি সহ PDF রিপোর্ট তৈরি করুন", "pdf_share_btn": "📲 PDF WhatsApp-এ শেয়ার করুন", "audio": "🔊 অডিও রিপোর্ট শুনুন"},
    "ta": {"app_brand": "🛡️ AI கிருஷி கவசம்", "seed_title": "🌱 விதைப்புக்கு முன்: இயற்கை விதை நேர்த்தி", "seed_btn": "🌱 இயற்கை விதை நேர்த்தி முறை காண்க", "photo": "📸 பயிர் புகைப்படம் எடுக்கவும் (AI நோய் கண்டறிதல்)", "btn_scan": "🚀 ஆய்வு செய்க", "force_scan_btn": "🌿 இலை தெரிகிறது — நேரடியாக ஆய்வு செய்க", "translate_btn": "🌐 இந்த அறிக்கையை தமிழில் மொழிபெயர்த்து கேளுங்கள்", "pdf_dl_btn": "📄 புகைப்படத்துடன் PDF உருவாக்கவும்", "pdf_share_btn": "📲 PDF WhatsApp-இல் பகிரவும்", "audio": "🔊 ஆடியோ அறிக்கை கேளுங்கள்"},
    "te": {"app_brand": "🛡️ AI కృషి కవచ్", "seed_title": "🌱 విత్తడానికి ముందు: సహజ విత్తన కోటింగ్", "seed_btn": "🌱 సహజ విత్తన కోటింగ్ విధానం చూడండి", "photo": "📸 పంట ఫోటో తీయండి (AI వ్యాధి నిర్ధారణ)", "btn_scan": "🚀 విశ్లేషించండి", "force_scan_btn": "🌿 ఆకు కనిపిస్తోంది — నేరుగా విశ్లేషించండి", "translate_btn": "🌐 ఈ నివేదికను తెలుగులో అనువదించి వినండి", "pdf_dl_btn": "📄 ఫోటోతో PDF తయారు చేయండి", "pdf_share_btn": "📲 PDF WhatsApp లో షేర్ చేయండి", "audio": "🔊 ఆడియో నివేదిక వినండి"},
    "kn": {"app_brand": "🛡️ AI ಕೃಷಿ ಕವಚ", "seed_title": "🌱 ಬಿತ್ತನೆಗೂ ಮುನ್ನ: ನೈಸರ್ಗಿಕ ಬೀಜೋಪಚಾರ", "seed_btn": "🌱 ನೈಸರ್ಗಿಕ ಬೀಜೋಪಚಾರ ವಿಧಾನ ನೋಡಿ", "photo": "📸 ಬೆಳೆ ಫೋಟೋ ತೆಗೆಯಿರಿ (AI ರೋಗ ಪತ್ತೆ)", "btn_scan": "🚀 ವಿಶ್ಲೇಷಿಸಿ", "force_scan_btn": "🌿 ಎಲೆ ಕಾಣಿಸುತ್ತಿದೆ — ನೇರವಾಗಿ ವಿಶ್ಲೇಷಿಸಿ", "translate_btn": "🌐 ಈ ವರದಿಯನ್ನು ಕನ್ನಡಕ್ಕೆ ಅನುವಾದಿಸಿ ಮತ್ತು ಕೇಳಿ", "pdf_dl_btn": "📄 ಫೋಟೋ ಸಹಿತ PDF ತಯಾರಿಸಿ", "pdf_share_btn": "📲 PDF WhatsApp ನಲ್ಲಿ ಹಂಚಿಕೊಳ್ಳಿ", "audio": "🔊 ಆಡಿಯೋ ವರದಿ ಕೇಳಿ"},
    "ml": {"app_brand": "🛡️ AI കൃഷി കവച്", "seed_title": "🌱 വിതയ്ക്കുന്നതിന് മുമ്പ്: പ്രകൃതിദത്ത വിത്ത് കോട്ടിംഗ്", "seed_btn": "🌱 വിത്ത് കോട്ടിംഗ് രീതി കാണുക", "photo": "📸 വിളയുടെ ഫോട്ടോ എടുക്കുക (AI രോഗനിർണയം)", "btn_scan": "🚀 വിശകലനം ചെയ്യുക", "force_scan_btn": "🌿 ഇല കാണുന്നുണ്ട് — നേരിട്ട് വിശകലനം ചെയ്യുക", "translate_btn": "🌐 ഈ റിപ്പോർട്ട് മലയാളത്തിലേക്ക് വിവർത്തനം ചെയ്ത് കേൾക്കുക", "pdf_dl_btn": "📄 ഫോട്ടോ സഹിതം PDF നിർമ്മിക്കുക", "pdf_share_btn": "📲 PDF WhatsApp-ൽ ഷെയർ ചെയ്യുക", "audio": "🔊 ഓഡിയോ റിപ്പോർട്ട് കേൾക്കുക"},
    "or": {"app_brand": "🛡️ AI କୃଷି କବଚ", "seed_title": "🌱 ବୁଣିବା ପୂର୍ବରୁ: ପ୍ରାକୃତିକ ବିହନ କୋଟିଂ", "seed_btn": "🌱 ବିହନ କୋଟିଂ ପ୍ରଣାଳୀ ଦେଖନ୍ତୁ", "photo": "📸 ଫସଲର ଫଟୋ ନିଅନ୍ତୁ (AI ରୋଗ ଚିହ୍ନଟ)", "btn_scan": "🚀 ବିଶ୍ଳେଷଣ କରନ୍ତୁ", "force_scan_btn": "🌿 ପତ୍ର ଅଛି — ସିଧା ବିଶ୍ଳେଷଣ କରନ୍ତୁ", "translate_btn": "🌐 ଏହି ରିପୋର୍ଟକୁ ଓଡ଼ିଆରେ ଅନୁବାଦ କରନ୍ତୁ", "pdf_dl_btn": "📄 ଫଟୋ ସହିତ PDF ତିଆରି କରନ୍ତୁ", "pdf_share_btn": "📲 PDF WhatsApp ରେ ସେୟାର କରନ୍ତୁ", "audio": "🔊 ଅଡିଓ ରିପୋର୍ଟ ଶୁଣନ୍ତୁ"}
}
ui = {**UI_DICT["en"], **UI_DICT.get(target_lang_code, {})}

def render_ai_disclaimer():
    st.markdown(f"<div class='disclaimer-box'><b>{ui['ai_disclaimer_title']}</b> {ui['ai_disclaimer_text']}</div>", unsafe_allow_html=True)

# --- વિજ્ઞાન મેળાની વિગતો ---
st.markdown(f"""
<div class="info-card">
    <div class="info-title">{ui['school_name']}</div>
    <div class="info-text">{ui['school_addr']}</div>
    <div class="info-highlight">{ui['fair_title']}</div>
    <div class="info-date-venue">{ui['venue']}</div>
    <hr style='border: 1px dashed #e0e0e0; margin: 15px 0;'>
    <div class="info-text"><b>{ui['main_topic_lbl']}</b> {ui['main_topic']}</div>
    <div style="display:flex; justify-content:space-around; flex-wrap:wrap; text-align:left; background:#f9fbe7; padding:15px; border-radius:10px; margin-top:15px;">
        <div style="margin-bottom:10px;"><b>{ui['students_lbl']}</b><br>{ui['student1']}<br>{ui['student2']}</div>
        <div><b>{ui['guide_lbl']}</b><br>{ui['guide_name']}</div>
    </div>
</div>
""", unsafe_allow_html=True)

API_KEY = get_secret("OPENAI_API_KEY", "")
if not API_KEY:
    st.error("⚠️ API Key missing! Add 'OPENAI_API_KEY' in Streamlit secrets.")
    st.stop()

# ==========================================================
# 🖼️ ફોટો Auto-Rotate (EXIF ફિક્સ) + RGBA-to-White-RGB ઓપ્ટિમાઇઝર
# ==========================================================
def prepare_img_b64(raw_bytes, fallback_name="img.jpg", max_side=1024, quality=86):
    try:
        if HAS_PIL:
            img = Image.open(io.BytesIO(raw_bytes))
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                bg.paste(img, mask=img.split()[-1] if "A" in img.mode else None)
                img = bg
            else:
                img = img.convert("RGB")
            img.thumbnail((max_side, max_side))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality)
            return "image/jpeg", base64.b64encode(buf.getvalue()).decode("utf-8")
    except Exception:
        pass
    ext = fallback_name.lower().split(".")[-1]
    mime = "image/png" if ext == "png" else ("image/webp" if ext == "webp" else "image/jpeg")
    return mime, base64.b64encode(raw_bytes).decode("utf-8")

# ==========================================================
# 🌐 જે-તે ભાષા મુજબ શુદ્ધ ખેડૂત શબ્દાવલી નિયમ (ZERO LANGUAGE MIXING)
# ==========================================================
def get_farmer_glossary_rule(lang_code):
    en_n, nat_n, scr_n, _ = LANG_META.get(lang_code, LANG_META["en"])
    base_lock = f"""
STRICT SINGLE-LANGUAGE & SCRIPT LOCK (ZERO MIXING ALLOWED):
- Output EVERY SINGLE WORD (headings, bullet labels, natural remedy names, ingredients, steps, weather, NPK, chemical table headers, pack sizes, safety tips) STRICTLY in **{en_n} ({nat_n})** using **{scr_n} ONLY**.
- NEVER mix Gujarati, Hindi, or any other regional script when **{en_n}** is selected.
- If any template label is in English and **{en_n}** is NOT English, translate it cleanly into **{en_n} ({scr_n})**.
- Use pure everyday spoken farmer vocabulary in **{en_n}**.
- Whenever mentioning ANY scientific/bio input (Pseudomonas, Trichoderma viride, Beauveria, Verticillium, PSB), IMMEDIATELY explain in simple brackets in **{en_n}** what it is and that farmers get it from agro stores / Krishi Vigyan Kendra (KVK).
"""
    if lang_code == "gu":
        return base_lock + """
GUJARATI FARMER VOCABULARY (NO MISTRANSLATIONS):
- Cow dung = દેશી ગાયનું તાજું છાણ (ગોબર) — NEVER write "ગાયનું ગંદક", "મળ", or "ગંદકી"!
- Cow urine = દેશી ગાયનું ગૌમૂત્ર | Jaggery = દેશી ગોળ (NEVER write "જીગ્રા" or "જાગરી"!)
- Gram flour = ચણાનો લોટ (બેસન) | Living soil = શેઢાની જીવંત માટી | Sour buttermilk = ૭-૧૦ દિવસ જૂની ખાટી છાશ
- Neem leaves = લીમડાના લીલા પાન | Dry ginger = સૂંઠ પાવડર | Turmeric = હળદર | Asafoetida = હિંગ
- Jeevamrut reference: ૨૦૦ લિટર પાણી + ૧૦ કિલો દેશી ગાયનું તાજું છાણ + ૫-૧૦ લિટર ગૌમૂત્ર + ૧-૨ કિલો દેશી ગોળ + ૧-૨ કિલો ચણાનો લોટ + ૧ મુઠ્ઠી શેઢાની જીવંત માટી (૪૮ કલાક છાંયડામાં હલાવી ગાળી લેવું).
- Bracket examples: `સ્યુડોમોનાસ (કૃષિ કેન્દ્ર કે એગ્રોમાં મળતી કુદરતી જીવાણુ-ફૂગનાશક દવા)`, `ટ્રાઇકોડર્મા વિરિડી (કૃષિ કેન્દ્ર/એગ્રોમાં મળતી કુદરતી મિત્ર-ફૂગ જે ખરાબ ફૂગને ખતમ કરે છે)`.
"""
    if lang_code == "hi":
        return base_lock + """
HINDI FARMER VOCABULARY (PURE DEVANAGARI HINDI ONLY — ZERO GUJARATI WORDS):
- Cow dung = देशी गाय का ताजा गोबर | Cow urine = देशी गाय का गोमूत्र | Jaggery = देशी गुड़
- Gram flour = चने का बेसन | Living soil = मेड़ की जीवित मिट्टी | Sour buttermilk = 7-10 दिन पुरानी खट्टी छाछ
- Neem leaves = नीम की हरी पत्तियां | Dry ginger = सोंठ पाउडर | Turmeric = हल्दी | Asafoetida = हींग
- Jeevamrut reference: 200 लीटर पानी + 10 किलो देशी गाय का ताजा गोबर + 5-10 लीटर गोमूत्र + 1-2 किलो देशी गुड़ + 1-2 किलो बेसन + 1 मुट्ठी जीवित मिट्टी (48 घंटे छांव में चलाकर कपड़े से छान लें)।
- Bracket examples: `स्यूडोमोनास (कृषि केंद्र या एग्रो दुकान में मिलने वाली प्राकृतिक जीवाणु व फफूंदनाशक दवा)`, `ट्राइकोडर्मा विरिडी (कृषि केंद्र/एग्रो में मिलने वाली प्राकृतिक मित्र-फफूंद जो खराब फफूंद को खत्म करती है)`.
"""
    return base_lock + f"""
VOCABULARY FOR {en_n.upper()}:
- Use authentic rural {en_n} words for: fresh desi cow dung, cow urine, desi jaggery, gram flour (besan), living soil, 7-10 day sour buttermilk, neem leaves, dry ginger powder, turmeric, asafoetida.
- Jeevamrut base recipe (in {en_n}): 200L water + 10 kg fresh desi cow dung + 5-10L cow urine + 1-2 kg desi jaggery + 1-2 kg gram flour + 1 handful living soil (ferment 48h in shade, stir twice daily, filter).
"""

def translate_block_cached(text_content, target_code, is_html=False):
    if target_code in ("gu", "hi", "en"):
        return text_content
    cache = st.session_state.setdefault("tr_cache", {})
    key = f"{target_code}_{is_html}_{hash(text_content)}"
    if key in cache:
        return cache[key]
    en_n, nat_n, scr_n, _ = LANG_META[target_code]
    fmt = "Preserve all HTML tags (<b>, <br>, &nbsp;) exactly." if is_html else "Preserve all Markdown (**bold**, bullets, newlines) exactly."
    prompt = f"Translate cleanly into farmer-friendly {en_n} ({nat_n}) using {scr_n} ONLY. {fmt}\n\n{text_content}"
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
            json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 1200, "temperature": 0.1},
            timeout=25
        )
        if resp.status_code == 200:
            tr = resp.json()["choices"][0]["message"]["content"].strip()
            cache[key] = tr
            return tr
    except Exception:
        pass
    return text_content

def translate_full_report(report_md, target_code):
    en_n, nat_n, scr_n, _ = LANG_META[target_code]
    prompt = f"""
    Translate this crop report COMPLETELY into pure, natural, farmer-friendly **{en_n} ({nat_n})** using **{scr_n} ONLY** (ZERO mixing of other scripts).
    Keep ALL headings (`###`, `####`), bullets, measurements (15L pump, 1 Bigha = 3 pumps = 45L), and the 5-column chemical Markdown table intact.
    On the very last line output:
    [YT_SEARCH: <Remedy 1 pure name in {en_n}> | <Remedy 2 pure name in {en_n}> | <Remedy 3 pure name in {en_n}>]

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
            return extract_and_clean_yt_remedies(raw_t, target_code)
    except Exception:
        pass
    return None, None

# ==========================================================
# 📄 ફોટા સાથેનો પ્રોપર PDF જનરેટર (તમામ ૧૧ લિપિના ફોન્ટ સાથે)
# ==========================================================
def format_inline_md(text):
    esc = html_lib.escape(text)
    esc = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc)
    esc = re.sub(r'\*(.+?)\*', r'<em>\1</em>', esc)
    return esc

def markdown_report_to_pdf_html(md_text):
    lines = md_text.splitlines()
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i].strip()
        if not ln:
            i += 1
            continue
        if ln.startswith("|") and "|" in ln[1:]:
            tlines = []
            while i < n and lines[i].strip().startswith("|"):
                tlines.append(lines[i].strip())
                i += 1
            if len(tlines) >= 2:
                hdrs = [c.strip() for c in tlines[0].strip("|").split("|")]
                bstart = 2 if re.match(r'^[\|\s:\-]+$', tlines[1]) else 1
                tbl = ['<table class="pdf-table"><thead><tr>'] + [f'<th>{format_inline_md(h)}</th>' for h in hdrs] + ['</tr></thead><tbody>']
                for rl in tlines[bstart:]:
                    cells = [c.strip() for c in rl.strip("|").split("|")]
                    if any(cells):
                        tbl.append('<tr>' + ''.join(f'<td>{format_inline_md(c)}</td>' for c in cells) + '</tr>')
                tbl.append('</tbody></table>')
                out.append("".join(tbl))
            continue
        if ln.startswith("#### "):
            out.append(f'<h4 class="pdf-h4">{format_inline_md(ln[5:].strip())}</h4>')
        elif ln.startswith("### "):
            out.append(f'<h3 class="pdf-h3">{format_inline_md(ln[4:].strip())}</h3>')
        elif ln.startswith("## "):
            out.append(f'<h3 class="pdf-h3">{format_inline_md(ln[3:].strip())}</h3>')
        elif ln.startswith(("- ", "• ", "* ")):
            out.append(f'<div class="pdf-bullet">• {format_inline_md(ln[2:].strip())}</div>')
        elif re.match(r'^(\d+|[\u0AE6-\u0AEF]+|[\u0966-\u096F]+|[\u09E6-\u09EF]+|[\u0A66-\u0A6F]+)[\.\)]\s+', ln):
            out.append(f'<div class="pdf-bullet">{format_inline_md(ln)}</div>')
        else:
            out.append(f'<p class="pdf-p">{format_inline_md(ln)}</p>')
        i += 1
    return "\n".join(out)

def render_photo_pdf_widget(report_md, photos_list, location_text, ui_labels, doc_lang_code):
    _, _, _, font_name = LANG_META.get(doc_lang_code, LANG_META["en"])
    font_url = f"https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(font_name)}:wght@400;700;800&display=swap"
    font_family = f"'{font_name}', Arial, sans-serif"

    now_str = datetime.now().strftime("%d/%m/%Y • %I:%M %p")
    loc_safe = html_lib.escape(location_text or "")
    school_safe = html_lib.escape(ui_labels["school_name"])
    venue_safe = html_lib.escape(ui_labels["venue"])
    brand_safe = html_lib.escape(ui_labels["app_brand"])
    tagline_safe = html_lib.escape(ui_labels["app_tagline"])
    photo_lbl_safe = html_lib.escape(ui_labels["pdf_photo_lbl"])
    disc_t = html_lib.escape(ui_labels["ai_disclaimer_title"])
    disc_b = html_lib.escape(ui_labels["ai_disclaimer_text"])

    photos_html = ""
    if photos_list:
        shown = photos_list[:4]
        mw, mh = ("46%", "155px") if len(shown) > 1 else ("58%", "195px")
        imgs = "".join(
            f'<img src="data:{m};base64,{b}" style="max-width:{mw};max-height:{mh};object-fit:contain;border-radius:8px;border:2px solid #81c784;background:#fff;padding:3px;" />'
            for m, b in shown
        )
        photos_html = f'<div class="pdf-photo-box"><div class="pdf-photo-title">{photo_lbl_safe}</div><div class="pdf-photo-grid">{imgs}</div></div>'

    body_html = markdown_report_to_pdf_html(report_md)

    pdf_doc_html = f"""
    <div id="pdf-root" style="width:740px;background:#fff;color:#1b262c;font-family:{font_family};padding:12px 16px;box-sizing:border-box;">
        <style>
            .pdf-header {{ background:linear-gradient(135deg,#1b5e20,#2e7d32);color:#fff;padding:12px 16px;border-radius:12px;text-align:center;margin-bottom:10px;border:2px solid #1b5e20; }}
            .pdf-brand {{ font-size:24px;font-weight:900;margin:0; }}
            .pdf-tagline {{ font-size:12px;color:#ffe082;font-weight:700;margin:3px 0 6px 0; }}
            .pdf-meta {{ display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;background:rgba(255,255,255,0.14);padding:5px 10px;border-radius:8px;font-size:11px;color:#fff;font-weight:600; }}
            .pdf-photo-box {{ background:#f1f8e9;border:1.5px solid #a5d6a7;border-radius:10px;padding:8px 10px;margin-bottom:10px;text-align:center;page-break-inside:avoid; }}
            .pdf-photo-title {{ font-size:12px;font-weight:800;color:#1b5e20;margin-bottom:6px; }}
            .pdf-photo-grid {{ display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center; }}
            .pdf-h3 {{ color:#1b5e20;font-size:14px;font-weight:800;margin:10px 0 4px 0;padding:4px 8px;background:#e8f5e9;border-left:4px solid #2e7d32;border-radius:4px;page-break-after:avoid; }}
            .pdf-h4 {{ color:#2e7d32;font-size:13px;font-weight:800;margin:8px 0 3px 0;padding-bottom:2px;border-bottom:1px dashed #c8e6c9;page-break-after:avoid; }}
            .pdf-bullet, .pdf-p {{ font-size:11.8px;line-height:1.48;margin:2px 0 2px 6px;color:#212121; }}
            .pdf-table {{ width:100%;border-collapse:collapse;margin:7px 0;font-size:11.2px;page-break-inside:avoid; }}
            .pdf-table th {{ background:#2e7d32;color:#fff;padding:6px 5px;text-align:left;border:1px solid #1b5e20; }}
            .pdf-table td {{ padding:5px;border:1px solid #cfd8dc;background:#fff;color:#212121; }}
            .pdf-table tr:nth-child(even) td {{ background:#f1f8e9; }}
            .pdf-disclaimer {{ background:#fff8e1;border-left:4px solid #f57c00;border-radius:6px;padding:8px 10px;margin-top:10px;font-size:11px;line-height:1.45;color:#4e342e;page-break-inside:avoid; }}
            .pdf-footer {{ text-align:center;font-size:10.5px;color:#546e7a;margin-top:8px;padding-top:6px;border-top:1px dashed #b0bec5;font-weight:600; }}
        </style>
        <div class="pdf-header">
            <div class="pdf-brand">{brand_safe}</div>
            <div class="pdf-tagline">{tagline_safe}</div>
            <div class="pdf-meta"><span>🏫 {school_safe}</span><span>📍 {loc_safe}</span><span>📅 {now_str}</span></div>
        </div>
        {photos_html}
        <div>{body_html}</div>
        <div class="pdf-disclaimer"><strong>{disc_t}</strong> {disc_b}</div>
        <div class="pdf-footer">{brand_safe} • {school_safe} • {venue_safe}</div>
    </div>
    """

    pdf_b64 = base64.b64encode(pdf_doc_html.encode("utf-8")).decode("ascii")
    pdf_filename = f"AI_Krushi_Kavach_Report_{doc_lang_code}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"

    tpl = """<!DOCTYPE html><html><head><meta charset="utf-8" />
    <link href="__FONT_URL__" rel="stylesheet">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
    <style>
        * { box-sizing:border-box; }
        body { margin:0; padding:0; background:#fff; font-family:__FONT_FAMILY__; overflow:hidden; }
        #ui-panel { position:relative; z-index:20; background:#f1f8e9; border:2px solid #4caf50; border-radius:15px; padding:12px 14px; text-align:center; min-height:148px; }
        .panel-title { color:#1b5e20; font-size:15px; font-weight:800; margin-bottom:10px; }
        .btn-row { display:flex; flex-wrap:wrap; gap:10px; justify-content:center; }
        .pdf-btn { flex:1 1 220px; border:none; border-radius:12px; padding:12px 14px; font-size:14.5px; font-weight:800; color:#fff; cursor:pointer; box-shadow:0 4px 12px rgba(0,0,0,0.16); font-family:inherit; }
        .pdf-btn:disabled { opacity:0.65; cursor:wait; }
        .btn-dl { background:linear-gradient(135deg,#d32f2f,#b71c1c); }
        .btn-sh { background:linear-gradient(135deg,#25D366,#128C7E); }
        #status-msg { margin-top:8px; font-size:12.5px; font-weight:700; color:#1b5e20; min-height:18px; }
        #pdf-stage { position:absolute; top:0; left:0; z-index:1; width:740px; background:#fff; }
    </style></head><body>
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
        const PDF_B64 = __PDF_B64_JS__, PDF_FILENAME = __PDF_FILENAME_JS__;
        const MSG_MAKING = __MSG_MAKING_JS__, MSG_DONE_DL = __MSG_DONE_DL_JS__, MSG_DONE_SH = __MSG_DONE_SH_JS__, MSG_ERR = __MSG_ERR_JS__, SHARE_TITLE = __SHARE_TITLE_JS__;
        let cachedBlob = null;
        function decodeB64(b64){ const bin=atob(b64), bytes=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) bytes[i]=bin.charCodeAt(i); return new TextDecoder('utf-8').decode(bytes); }
        function dlBlob(blob){ const u=URL.createObjectURL(blob), a=document.createElement('a'); a.href=u; a.download=PDF_FILENAME; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u),4000); }
        async function buildBlob(){
            if(cachedBlob) return cachedBlob;
            if(typeof html2pdf==='undefined') throw new Error("loading");
            const stg=document.getElementById('pdf-stage'); stg.innerHTML=decodeB64(PDF_B64);
            const imgs=Array.from(stg.querySelectorAll('img'));
            await Promise.all(imgs.map(im=>im.complete?Promise.resolve():new Promise(r=>{im.onload=r;im.onerror=r;})));
            if(document.fonts&&document.fonts.ready){ try{await document.fonts.ready;}catch(e){} }
            const opt={ margin:[6,6,8,6], filename:PDF_FILENAME, image:{type:'jpeg',quality:0.92}, html2canvas:{scale:2,useCORS:true,logging:false,scrollX:0,scrollY:0,backgroundColor:'#ffffff'}, jsPDF:{unit:'mm',format:'a4',orientation:'portrait'}, pagebreak:{mode:['css','legacy']} };
            const blob=await html2pdf().set(opt).from(stg.querySelector('#pdf-root')||stg).outputPdf('blob');
            stg.innerHTML=""; cachedBlob=blob; return blob;
        }
        async function generatePDF(mode){
            const b1=document.getElementById('btn-dl'), b2=document.getElementById('btn-sh'), st=document.getElementById('status-msg');
            b1.disabled=true; b2.disabled=true; st.style.color="#e65100"; st.textContent=MSG_MAKING;
            try{
                const blob=await buildBlob();
                if(mode==='share'){
                    const f=new File([blob],PDF_FILENAME,{type:'application/pdf'});
                    if(navigator.canShare&&navigator.canShare({files:[f]})){
                        try{ await navigator.share({title:SHARE_TITLE,text:SHARE_TITLE,files:[f]}); st.style.color="#1b5e20"; st.textContent=MSG_DONE_SH; return; }
                        catch(e){ if(e&&e.name==='AbortError'){ st.textContent=""; return; } }
                    }
                }
                dlBlob(blob); st.style.color="#1b5e20"; st.textContent=MSG_DONE_DL;
            }catch(e){ st.style.color="#c62828"; st.textContent=MSG_ERR; }
            finally{ b1.disabled=false; b2.disabled=false; }
        }
    </script></body></html>"""

    html_out = (
        tpl.replace("__FONT_URL__", font_url).replace("__FONT_FAMILY__", font_family)
        .replace("__TITLE__", html_lib.escape(ui_labels["pdf_sec_title"]))
        .replace("__DL_BTN__", html_lib.escape(ui_labels["pdf_dl_btn"]))
        .replace("__SH_BTN__", html_lib.escape(ui_labels["pdf_share_btn"]))
        .replace("__PDF_B64_JS__", json.dumps(pdf_b64)).replace("__PDF_FILENAME_JS__", json.dumps(pdf_filename))
        .replace("__MSG_MAKING_JS__", json.dumps(ui_labels["pdf_making"])).replace("__MSG_DONE_DL_JS__", json.dumps(ui_labels["pdf_done_dl"]))
        .replace("__MSG_DONE_SH_JS__", json.dumps(ui_labels["pdf_done_share"])).replace("__MSG_ERR_JS__", json.dumps(ui_labels["pdf_err"]))
        .replace("__SHARE_TITLE_JS__", json.dumps(f"{ui_labels['app_brand']} - PDF"))
    )
    components.html(html_out, height=168, scrolling=False)

# ==========================================================
# 🌱 પ્રાકૃતિક બીજ કોટિંગ ડેટાબેઝ
# ==========================================================
SEED_DB = {
    "gu": {
        "મગફળી (Groundnut)": ("બીજામૃત (દેશી ગાયનું તાજું છાણ + ગૌમૂત્ર + કળીચૂનો + શેઢાની જીવંત માટી)", "ટ્રાઇકોડર્મા વિરિડી (કૃષિ કેન્દ્ર/એગ્રોમાં મળતી કુદરતી ફૂગનાશક દવા) + રાઇઝોબિયમ અને PSB કલ્ચર", (100,10,10), "મૂળનો સડો, ઉગસૂક, સફેદ ફૂગ અને ઊધઈ/મુંડાથી શરૂઆતનું રક્ષણ.", "ઉગાવો ૧૫-૨૫% વધે છે, મૂળ મજબૂત બને છે અને ડોડવા વધુ બેસે છે.", "લાલ ફોતરી ન ઉતરે તે માટે હાથથી ખૂબ હળવેથી પટ આપવો."),
        "સોયાબીન (Soybean)": ("બીજામૃત (દેશી ગાયનું તાજું છાણ + ગૌમૂત્ર + કળીચૂનો + જીવંત માટી)", "ટ્રાઇકોડર્મા વિરિડી (કુદરતી જૈવિક ફૂગનાશક) + સોયાબીન રાઇઝોબિયમ અને PSB", (80,10,10), "બીજ સડો, કોલર રોટ અને મૂળની ફૂગથી બચાવ.", "એકસરખો ઝડપી ઉગાવો અને શરૂઆતથી મજબૂત રોગપ્રતિકારક શક્તિ.", "દાણા નાજુક હોય છે એટલે હળવો છંટકાવ કરી છાંયડામાં સૂકવવું."),
        "કપાસ (Cotton)": ("બીજામૃત + હળદર-રાખનું હળવું રક્ષણાત્મક પડ", "ટ્રાઇકોડર્મા વિરિડી (કુદરતી ફૂગનાશક) + એઝોટોબેક્ટર અને PSB", (120,10,10), "મૂળનો સડો, સુકારો અને ઊધઈથી મજબૂત કવચ.", "મૂળ ઊંડા ઉતરે છે અને છોડની શરૂઆતની ફૂટ મજબૂત બને છે.", "૨૦-૩૦ મિનિટ છાંયડામાં સૂકવીને જ વાવણી કરવી."),
        "ઘઉં (Wheat)": ("બીજામૃત + દેશી ગૌમૂત્રનો હળવો પટ", "ટ્રાઇકોડર્મા વિરિડી (કુદરતી ફૂગનાશક) + એઝોટોબેક્ટર અને PSB", (100,8,10), "અંગારિયો (Loose Smut), મૂળનો સડો અને ઊધઈથી રક્ષણ.", "ફૂટ (Tillers) વધુ આવે છે અને દાણા ભરાવદાર બને છે.", "દાણા ચોંટે નહીં તે માટે છાંયડામાં ખુલ્લા કરીને સૂકવવા."),
        "ડાંગર (Paddy)": ("બીજામૃત (અથવા ધરુના મૂળ ૨૦ મિનિટ બીજામૃતમાં બોળવા)", "સ્યુડોમોનાસ (કૃષિ કેન્દ્ર/એગ્રોમાં મળતી કુદરતી જીવાણુ-ફૂગનાશક દવા) + એઝોસ્પિરિલમ", (120,10,10), "કરમોડી (Blast), સુકારો અને ધરુવાડિયાની ફૂગથી બચાવ.", "ધરુ નિરોગી તૈયાર થાય છે અને ફેરરોપણી પછી ઝડપથી ચોંટે છે.", "ફેરરોપણી વખતે પણ ધરુના મૂળ બીજામૃતમાં બોળવા."),
        "મકાઈ (Maize)": ("બીજામૃત + હિંગ-હળદરનું હળવું દ્રાવણ", "ટ્રાઇકોડર્મા વિરિડી (કુદરતી ફૂગનાશક) + એઝોટોબેક્ટર અને PSB", (100,10,10), "તળછારો, બીજ સડો અને કીડી/ઊધઈથી બચાવ.", "થડ મજબૂત બને છે અને મોટા કદની કંટી બેસે છે.", "વાવણીના ૨-૩ કલાક પહેલાં કોટિંગ કરવું ઉત્તમ છે."),
        "બાજરી (Millet)": ("બીજામૃત + રાખનું પાતળું પડ", "ટ્રાઇકોડર્મા (કુદરતી ફૂગનાશક) + એઝોસ્પિરિલમ અને PSB", (100,8,10), "કૂતુ (Downy Mildew), અંગારિયો અને જમીનની ફૂગથી બચાવ.", "ઓછા ભેજ કે ગરમીમાં પણ ઝડપી ઉગાવો થાય છે.", "દાણા ઝીણા હોવાથી બીજામૃત ઓછું છાંટી છૂટા પાડવા."),
        "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)": ("બીજામૃત (કુદરતી ફૂગનાશક કવચ)", "ટ્રાઇકોડર્મા વિરિડી + કઠોળનું રાઇઝોબિયમ અને PSB", (90,10,10), "સુકારો (Wilt) અને મૂળના સડાથી મજબૂત રક્ષણ.", "મૂળમાં નાઈટ્રોજન ગાંઠો બમણી બને છે અને શિંગ વધુ બેસે છે.", "રાસાયણિક ફૂગનાશક સાથે રાઇઝોબિયમ ક્યારેય ન ભેળવવું."),
        "એરંડા (Castor)": ("બીજામૃત + લીમડાના તેલનો હળવો પટ (૨ મિલી/કિલો)", "ટ્રાઇકોડર્મા વિરિડી + એઝોટોબેક્ટર અને PSB", (100,10,10), "સુકારો (Wilt) અને મૂળના સડા સામે અસરકારક રક્ષણ.", "મૂળ તંત્ર મજબૂત બને છે અને માળ ભરાવદાર બને છે.", "કોટિંગ કરેલા બીજ છાંયડામાં જ સૂકવવા."),
        "શાકભાજી — ટામેટા / મરચાં / રીંગણ / ભીંડા / કારેલા": ("બીજામૃત (હળવો છંટકાવ)", "ટ્રાઇકોડર્મા વિરિડી + સ્યુડોમોનાસ (કુદરતી ફૂગ-જીવાણુ નાશક)", (80,10,10), "ધરુનો સડો (Damping-off) અને મૂળની ફૂગથી રક્ષણ.", "રોગમુક્ત મજબૂત ધરુ અને વધુ ફળ બેસે છે.", "૧૦૦ ગ્રામ જેવા નાના પેકેટ માટે માપ ૧૦મા ભાગનું કરી લેવું.")
    },
    "hi": {
        "मूंगफली (Groundnut)": ("बीजामृत (देशी गाय का ताजा गोबर + गोमूत्र + चूना + जीवित मिट्टी)", "ट्राइकोडर्मा विरिडी (कृषि केंद्र/एग्रो में मिलने वाली जैविक फफूंदनाशक दवा) + राइजोबियम व PSB", (100,10,10), "जड़ सड़न, सफेद फफूंद और दीमक से सुरक्षा।", "अंकुरण 15-25% बढ़ता है और फलियां अधिक लगती हैं।", "लाल छिलका न उतरे इसलिए हल्के हाथ से कोटिंग करें।"),
        "सोयाबीन (Soybean)": ("बीजामृत का हल्का प्राकृतिक लेप", "ट्राइकोडर्मा विरिडी (जैविक फफूंदनाशक) + सोयाबीन राइजोबियम व PSB", (80,10,10), "बीज सड़न, जड़ गलन और मिट्टी की फफूंद से बचाव।", "एक समान तेज अंकुरण और मजबूत रोग प्रतिरोधक क्षमता।", "दाने नाजुक हैं, अधिक गीला न करें और छांव में सुखाएं।"),
        "कपास (Cotton)": ("बीजामृत + हल्दी-राख का सुरक्षा कवच", "ट्राइकोडर्मा विरिडी + एजोटोबैक्टर व PSB", (120,10,10), "जड़ सड़न, उकठा (Wilt) और दीमक से बचाव।", "गहरी जड़ें और मजबूत शुरुआती फुटाव।", "छांव में 20-30 मिनट सुखाकर ही बुवाई करें।"),
        "गेहूं (Wheat)": ("बीजामृत + गोमूत्र का हल्का उपचार", "ट्राइकोडर्मा विरिडी + एजोटोबैक्टर व PSB", (100,8,10), "कंडुआ रोग, जड़ सड़न और दीमक से सुरक्षा।", "कल्ले अधिक निकलते हैं और दाने वजनदार बनते हैं।", "छांव में फैलाकर सुखाएं ताकि दाने चिपकें नहीं।"),
        "धान (Paddy)": ("बीजामृत (नर्सरी जड़ 20 मिनट डुबोएं)", "स्यूडोमोनास (जैविक जीवाणु-फफूंदनाशक दवा) + एजोस्पिरिलम", (120,10,10), "झुलसा (Blast) और नर्सरी फफूंद से सुरक्षा।", "स्वस्थ नर्सरी और रोपाई के बाद तेज बढ़वार।", "रोपाई के समय जड़ों को बीजामृत में डुबोएं।"),
        "मक्का (Maize)": ("बीजामृत + हल्दी-हींग का हल्का घोल", "ट्राइकोडर्मा विरिडी + एजोटोबैक्टर व PSB", (100,10,10), "बीज सड़न, तुलासिता और चींटी/दीमक से बचाव।", "मजबूत तना और बड़े भुट्टे।", "बुवाई से 2-3 घंटे पहले कोटिंग करें।"),
        "बाजरा (Millet)": ("बीजामृत + हल्की राख की परत", "ट्राइकोडर्मा + एजोस्पिरिलम व PSB", (100,8,10), "हरित बाली और मिट्टी की फफूंद से बचाव।", "कम नमी में भी तेज अंकुरण।", "दाने छोटे हैं, कम नमी के साथ कोटिंग करें।"),
        "दलहन — तुअर / मूंग / उड़द / चना (Pulses)": ("बीजामृत प्राकृतिक कोटिंग", "ट्राइकोडर्मा विरिडी + राइजोबियम व PSB", (90,10,10), "उकठा (Wilt) और जड़ सड़न से मजबूत बचाव।", "जड़ों में नाइट्रोजन ग्रंथियां दोगुनी होती हैं।", "रासायनिक फफूंदनाशक के साथ बायो-कल्चर न मिलाएं।"),
        "अरंडी (Castor)": ("बीजामृत + नीम तेल (2 मिली/किग्रा)", "ट्राइकोडर्मा विरिडी + एजोटोबैक्टर व PSB", (100,10,10), "अरंडी के उकठा रोग और जड़ सड़न से बचाव।", "मजबूत जड़ें और लंबी बाली।", "धूप में नहीं, केवल छांव में सुखाएं।"),
        "सब्जियां — टमाटर / मिर्च / बैंगन / भिंडी": ("बीजामृत का हल्का छिड़काव", "ट्राइकोडर्मा विरिडी + स्यूडोमोनास (जैविक फफूंद-जीवाणु नाशक)", (80,10,10), "आर्द्र गलन (Damping-off) और नर्सरी फफूंद से सुरक्षा।", "स्वस्थ पौध और अधिक फलन।", "100 ग्राम बीज के लिए मात्रा 10वें हिस्से जितनी रखें।")
    },
    "en": {
        "Groundnut": ("Beejamrut (Fresh Desi Cow Dung + Cow Urine + Lime + Living Soil)", "Trichoderma viride (natural bio-fungicide at agro/KVK) + Rhizobium & PSB", (100,10,10), "Guards against Collar Rot, root fungus, and termites.", "Boosts germination 15-25% with stronger roots and pods.", "Coat gently by hand so red seed skin does not peel."),
        "Soybean": ("Beejamrut Natural Seed Coat", "Trichoderma viride (bio-fungicide) + Soybean Rhizobium & PSB", (80,10,10), "Prevents seed decay, collar rot, and soil fungi.", "Uniform germination and strong early immunity.", "Avoid over-wetting; dry in shade for 20 minutes."),
        "Cotton": ("Beejamrut + Light Turmeric-Ash Coat", "Trichoderma viride + Azotobacter & PSB", (120,10,10), "Guards against Root Rot, Wilt, and soil termites.", "Deeper roots and better stress tolerance.", "Dry coated seeds in shade for 20-30 mins before sowing."),
        "Wheat": ("Beejamrut + Light Cow Urine Coat", "Trichoderma viride + Azotobacter & PSB", (100,8,10), "Guards against Loose Smut, root rot, and termites.", "More tillers and heavier grains.", "Spread thin in shade so grains do not clump."),
        "Paddy": ("Beejamrut (also dip nursery roots 20 mins)", "Pseudomonas (natural bio-bactericide/fungicide) + Azospirillum", (120,10,10), "Protects against Blast and nursery fungal rot.", "Healthy seedlings and fast establishment.", "Dip seedling roots in Beejamrut before transplanting."),
        "Maize": ("Beejamrut + Light Turmeric-Asafoetida Coat", "Trichoderma viride + Azotobacter & PSB", (100,10,10), "Prevents seed rot, downy mildew, and termites.", "Stronger stalks and larger cobs.", "Coat 2-3 hours before sowing."),
        "Millet": ("Beejamrut + Light Wood Ash Dusting", "Trichoderma + Azospirillum & PSB", (100,8,10), "Protects against Downy Mildew and soil fungus.", "Fast resilient germination under low moisture.", "Use minimal liquid since seeds are small."),
        "Pulses — Pigeon Pea / Mung / Urad / Gram": ("Beejamrut Natural Fungus Shield", "Trichoderma viride + Pulse Rhizobium & PSB", (90,10,10), "Strong protection against Fusarium Wilt and root rot.", "Doubles nitrogen-fixing root nodules.", "Never mix chemical fungicides with Rhizobium."),
        "Castor": ("Beejamrut + Light Neem Oil (2 ml/kg)", "Trichoderma viride + Azotobacter & PSB", (100,10,10), "Defends against Castor Wilt and root rot.", "Stronger root system and fuller spikes.", "Dry in shade, never in direct sunlight."),
        "Vegetables — Tomato / Chilli / Brinjal / Okra": ("Light Beejamrut Spray Coat", "Trichoderma viride + Pseudomonas (natural bio-fungicide/bactericide)", (80,10,10), "Prevents Damping-off and nursery fungus.", "Sturdy disease-free seedlings.", "Scale dosage down for small 100g packets.")
    }
}

def build_seed_coating_html(crop_name, seed_kg, lang_code):
    bl = lang_code if lang_code in ("gu", "hi", "en") else "en"
    primary, bio, (d1, d2, d3), shield, power, caution = SEED_DB[bl].get(crop_name, list(SEED_DB[bl].values())[0])
    beej_ml, tri_g, bio_ml = d1 * seed_kg, d2 * seed_kg, d3 * seed_kg
    if bl == "gu":
        return f"<b>🌱 પસંદ કરેલો પાક:</b> {crop_name} &nbsp;|&nbsp; <b>બિયારણ:</b> {seed_kg} કિલો<br><br><b>૧. પ્રાકૃતિક બીજ કોટિંગ અને તેની રીત:</b><br>• <b>મુખ્ય ઘરેલું કોટિંગ:</b> {primary} — <b>કુલ માપ: {beej_ml} મિલી</b> ({seed_kg} કિલો માટે)<br>• <b>જૈવિક શક્તિવર્ધક કોટિંગ:</b> {bio} — <b>ટ્રાઇકોડર્મા {tri_g} ગ્રામ + જૈવિક કલ્ચર {bio_ml} ગ્રામ/મિલી</b><br><br><b>૨. ફાયદા:</b><br>• <b>રક્ષણ:</b> {shield}<br>• <b>ઉગાવો અને શક્તિ:</b> {power}<br><br><b>૩. પ્રાકૃતિક બીજ કોટિંગ કરવાની રીત (૪ પગલાં):</b><br>૧. બિયારણને ચોખ્ખી ફરસ કે તાડપત્રી પર પાથરો.<br>૨. <b>બીજામૃત ({beej_ml} મિલી)</b> ધીમે-ધીમે છાંટી હળવા હાથે દાણા પર પાતળું પડ ચઢાવો.<br>૩. ત્યારબાદ <b>ટ્રાઇકોડર્મા / જૈવિક કલ્ચર</b> હળવા હાથે ભેળવી દો.<br>૪. બીજને <b>તડકામાં નહીં પણ છાંયડામાં ૨૦-૩૦ મિનિટ</b> સૂકવીને તરત વાવણી કરો.<br><br><b>⚠️ ખાસ કાળજી:</b> {caution}"
    if bl == "hi":
        return f"<b>🌱 चुनी गई फसल:</b> {crop_name} &nbsp;|&nbsp; <b>बीज मात्रा:</b> {seed_kg} किग्रा<br><br><b>1️⃣ प्राकृतिक बीज कोटिंग और माप:</b><br>• <b>मुख्य घरेलू कोटिंग:</b> {primary} — <b>कुल माप: {beej_ml} मिली</b> ({seed_kg} किग्रा के लिए)<br>• <b>जैविक शक्तिवर्धक कोटिंग:</b> {bio} — <b>ट्राइकोडर्मा {tri_g} ग्राम + बायो-कल्चर {bio_ml} ग्राम/मिली</b><br><br><b>2️⃣ फायदे:</b><br>• <b>रक्षा:</b> {shield}<br>• <b>अंकुरण व ताकत:</b> {power}<br><br><b>3️⃣ बीज पर कोटिंग कैसे करें? (4 चरण):</b><br>1. बीज को साफ फर्श या तिरपाल पर फैला दें।<br>2. <b>बीजामृत ({beej_ml} मिली)</b> धीरे-धीरे छिड़ककर हल्के हाथ से पतली परत चढ़ाएं।<br>3. इसके बाद <b>ट्राइकोडर्मा / जैविक कल्चर</b> हल्के से मिलाएं।<br>4. बीज को <b>धूप में नहीं, केवल छांव में 20-30 मिनट</b> सुखाकर बुवाई करें।<br><br><b>⚠️ विशेष सावधानी:</b> {caution}"
    en_html = f"<b>🌱 Selected Crop:</b> {crop_name} &nbsp;|&nbsp; <b>Seed Quantity:</b> {seed_kg} kg<br><br><b>1️⃣ Natural Seed Coating & Dosage:</b><br>• <b>Primary Homemade Coat:</b> {primary} — <b>Total Dose: {beej_ml} ml</b> (for {seed_kg} kg)<br>• <b>Bio-Power Coat:</b> {bio} — <b>Trichoderma {tri_g} g + Bio-Culture {bio_ml} g/ml</b><br><br><b>2️⃣ Benefits:</b><br>• <b>Protection:</b> {shield}<br>• <b>Germination & Strength:</b> {power}<br><br><b>3️⃣ How to Coat Seeds (4 Steps):</b><br>1. Spread seeds on a clean sheet.<br>2. Sprinkle <b>Beejamrut ({beej_ml} ml)</b> gently and coat evenly.<br>3. Lightly mix <b>Trichoderma / Bio-Culture</b>.<br>4. Dry coated seeds <b>in SHADE for 20-30 minutes</b> and sow immediately.<br><br><b>⚠️ Tip:</b> {caution}"
    return translate_block_cached(en_html, lang_code, is_html=True)

# ==========================================================
# 🎥 YouTube લિંક એક્સટ્રેક્ટર અને 🔊 શુદ્ધ ઓડિયો જનરેટર
# ==========================================================
KNOWN_REMEDIES = {
    "gu": ["નીમાસ્ત્ર", "બ્રહ્માસ્ત્ર", "અગ્નિઅસ્ત્ર", "દશપર્ણી અર્ક", "ખાટી છાશ", "સુંઠાસ્ત્ર", "જીવામૃત", "પંચગવ્ય", "ટ્રાઇકોડર્મા", "સ્યુડોમોનાસ", "લીમડાનું તેલ"],
    "hi": ["नीमास्त्र", "ब्रह्मास्त्र", "अग्निअस्त्र", "दशपर्णी अर्क", "खट्टी छाछ", "सोंठास्त्र", "जीवामृत", "पंचगव्य", "ट्राइकोडर्मा", "स्यूडोमोनास", "नीम का तेल"],
    "en": ["Neemastra", "Brahmastra", "Agniastra", "Dashparni Ark", "Sour Buttermilk", "Sunthastra", "Jeevamrut", "Panchagavya", "Trichoderma", "Pseudomonas", "Neem Oil"]
}

def extract_and_clean_yt_remedies(text_response, lang_code):
    raw_items = []
    m = re.search(r'\[YT_SEARCH\s*:\s*(.*?)\]', text_response, re.DOTALL | re.IGNORECASE)
    if m:
        raw_yt = m.group(1)
        sep = '|' if '|' in raw_yt else (',' if ',' in raw_yt else '\n')
        for part in raw_yt.split(sep):
            c = re.sub(r'\s+', ' ', re.sub(r'\(.*?\)', '', re.sub(r'^\d+[\.\)]\s*', '', re.sub(r'[*_`#"\'<>•]+', '', part).strip()))).strip()
            if len(c) >= 2:
                raw_items.append(c)
        text_response = re.sub(r'\*{0,2}\[YT_SEARCH\s*:.*?\]\*{0,2}', '', text_response, flags=re.DOTALL | re.IGNORECASE).strip()

    if not raw_items:
        sec2 = re.search(r'###\s*2\..*?\n(.*?)(?=\n###\s*3\.|\Z)', text_response, re.DOTALL)
        area = sec2.group(1) if sec2 else text_response
        for h4 in re.findall(r'^####\s+.*?(?:—|–|-|:)\s*(.+)$', area, flags=re.MULTILINE):
            c = re.sub(r'[*_`#"\'<>•]+', '', re.sub(r'\(.*?\)', '', h4)).strip()
            if len(c) >= 2:
                raw_items.append(c)
            if len(raw_items) >= 3:
                break

    if not raw_items:
        for rem in KNOWN_REMEDIES.get(lang_code, KNOWN_REMEDIES["en"]):
            if rem.lower() in text_response.lower() and rem not in raw_items:
                raw_items.append(rem)
            if len(raw_items) >= 3:
                break

    final, seen = [], set()
    for it in raw_items:
        if it.lower() not in seen:
            seen.add(it.lower())
            final.append(it)
        if len(final) >= 3:
            break
    return text_response, final

def build_clean_yt_button_data(kw, lang_code):
    phrase = HOW_TO_MAKE.get(lang_code, "how to make")
    ctx = YT_CONTEXT.get(lang_code, "natural farming")
    ckw = re.sub(r'\s+', ' ', re.sub(r'[*_`#"\'<>•]+', '', kw)).strip()
    has_h = any(p in ckw.lower() for p in [phrase.lower(), "કેવી રીતે", "બનાવવાની", "कैसे बनाएं", "बनाने की", "how to", "method", "पद्धत", "ਤਰੀਕਾ"])
    lbl = ckw if has_h else f"{ckw} {phrase}"
    q = lbl if ctx.lower() in lbl.lower() else f"{lbl} {ctx}"
    return lbl, f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(q)}"

def build_clean_audio_b64(report_text, lang_code):
    txt = re.sub(r'<[^>]+>', ' ', report_text)
    txt = re.sub(r'^\|[\s:\-\|]+\|$', ' ', txt, flags=re.MULTILINE).replace("|", ", ")
    txt = re.sub(r'[#*_`~\[\]<>•▶🛡️📸🌱🧪⚡📍💬📺💦▶️🌿⚠️🛰️🚀📄📲📝🔊👁️🌐]+', ' ', txt)
    txt = re.sub(r'\s+', ' ', re.sub(r'-{2,}|—|–', ', ', txt)).strip()
    speech = f"{TTS_GREETING.get(lang_code, TTS_GREETING['en'])} {txt[:2800]}"
    tld = "co.in" if lang_code == "en" else "com"
    try:
        fp = io.BytesIO()
        gTTS(text=speech, lang=lang_code, tld=tld).write_to_fp(fp)
        fp.seek(0)
        return base64.b64encode(fp.read()).decode("utf-8"), None
    except ValueError:
        return None, f"Voice audio is not supported by gTTS for {LANG_META.get(lang_code, ('',))[0]}."
    except Exception:
        try:
            fp = io.BytesIO()
            gTTS(text=speech, lang=lang_code).write_to_fp(fp)
            fp.seek(0)
            return base64.b64encode(fp.read()).decode("utf-8"), None
        except Exception:
            return None, None

# ==========================================================
# 🛰️ સચોટ GPS લોકેશન અને હવામાન
# ==========================================================
def get_location_from_coords(lat, lon):
    try:
        res = requests.get(f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&addressdetails=1", headers={"User-Agent": "AI-Krushi-Kavach/2.0"}, timeout=5).json()
        addr = res.get("address", {})
        place = addr.get("village") or addr.get("hamlet") or addr.get("suburb") or addr.get("town") or addr.get("city") or ""
        dist = addr.get("county") or addr.get("state_district") or ""
        state = addr.get("state") or ""
        parts = []
        for p in (place, dist, state):
            pc = p.strip()
            if pc and all(pc.lower() != x.lower() for x in parts):
                parts.append(pc)
        if parts:
            return ", ".join(parts[:3])
    except Exception:
        pass
    try:
        res = requests.get(f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=en", timeout=4).json()
        parts = []
        for p in (res.get("locality") or "", res.get("city") or "", res.get("principalSubdivision") or ""):
            pc = p.strip()
            if pc and all(pc.lower() != x.lower() for x in parts):
                parts.append(pc)
        if parts:
            return ", ".join(parts[:3])
    except Exception:
        pass
    return f"{lat:.5f}, {lon:.5f}"

def get_auto_location():
    for url, ckey, rkey in [
        ("https://ipapi.co/json/", "city", "region"),
        ("http://ip-api.com/json/", "city", "regionName")
    ]:
        try:
            r = requests.get(url, timeout=3).json()
            if (r.get("country_code") == "IN" or r.get("countryCode") == "IN") and r.get(ckey):
                return f"{r[ckey]}, {r.get(rkey, '')}".strip(", ")
        except Exception:
            pass
    return "Kheda, Gujarat"

def resolve_coords_and_weather(location_text, lat=None, lon=None):
    ck = f"{location_text}_{round(lat,4) if lat is not None else None}_{round(lon,4) if lon is not None else None}"
    if st.session_state.get("weather_cache_key") == ck and st.session_state.get("weather_cache_data"):
        return st.session_state["weather_cache_data"]
    out = {"lat": lat, "lon": lon, "sat_soil_pct": None, "summary": "Weather details currently unavailable."}
    try:
        if lat is None or lon is None:
            g = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(location_text)}&count=1", timeout=5).json()
            if g.get("results"):
                lat, lon = g["results"][0]["latitude"], g["results"][0]["longitude"]
        if lat is not None and lon is not None:
            w = requests.get(
                f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                f"&current=relative_humidity_2m,temperature_2m,wind_speed_10m"
                f"&hourly=soil_moisture_0_to_1cm&daily=precipitation_probability_max&timezone=auto&forecast_days=3",
                timeout=6
            ).json()
            rains = w.get("daily", {}).get("precipitation_probability_max") or [0, 0, 0]
            r0 = rains[0] if len(rains) > 0 else 0
            r1 = rains[1] if len(rains) > 1 else 0
            rmax = max(rains) if rains else 0
            curr = w.get("current", {})
            slist = [x for x in w.get("hourly", {}).get("soil_moisture_0_to_1cm", [])[:6] if x is not None]
            sat_pct = round(min(max((sum(slist)/len(slist))*180, 5.0), 95.0), 1) if slist else None
            out = {
                "lat": lat, "lon": lon, "sat_soil_pct": sat_pct,
                "summary": f"GPS ({lat:.5f}, {lon:.5f}): Today rain {r0}% (tomorrow {r1}%, 3-day max {rmax}%), humidity {curr.get('relative_humidity_2m','N/A')}%, temp {curr.get('temperature_2m','N/A')}°C, wind {curr.get('wind_speed_10m','N/A')} km/h."
            }
    except Exception:
        pass
    st.session_state["weather_cache_key"] = ck
    st.session_state["weather_cache_data"] = out
    return out

def md_to_html(md_text):
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', md_text)).replace("\n", "<br>")

# ==========================================================
# 🔍 મુખ્ય પાંદડા સ્કેન ફંક્શન (System + User split — ZERO ખોટા બ્લોક)
# ==========================================================
def run_crop_ai_scan(scan_imgs, w_pack, lang_code, force_analyze=False):
    en_n, nat_n, scr_n, _ = LANG_META.get(lang_code, LANG_META["en"])
    lang_full = f"{en_n} ({nat_n})"
    rh = REPORT_HEADINGS.get(lang_code, REPORT_HEADINGS["en"])
    glossary = get_farmer_glossary_rule(lang_code)

    if force_analyze:
        scope_rule = "The user has confirmed this photo shows a crop/plant leaf. Focus directly on the leaf/plant region in the image and ALWAYS provide the complete crop diagnosis and natural remedy report. Do NOT output [GUARDRAIL_BLOCKED]."
    else:
        scope_rule = f"""
IMAGE ACCEPTANCE POLICY (ALWAYS PREFER ANALYZING LEAVES):
- Your PRIMARY job is to diagnose the crop/plant leaf shown in the photo(s).
- ALWAYS ACCEPT AND ANALYZE if ANY leaf, crop, plant, stem, bud, flower, pod, or fruit is visible ANYWHERE in the photo — INCLUDING:
  * A leaf held in a farmer's hand or fingers (ignore the hand, focus on the leaf).
  * A leaf with a blurry field, soil, grass, table, or sky background.
  * A heavily diseased, yellow, brown, spotted, curled, or dry leaf.
  * A photo of a leaf taken from a printed poster, chart, book, or phone/computer screen during exhibition demo.
- ONLY output `[GUARDRAIL_BLOCKED]` (on line 1, followed by a brief polite message in {lang_full} asking for a leaf photo) if there is LITERALLY NO leaf, crop, or plant anywhere in any image (for example: ONLY a human face/selfie, ONLY an empty palm/arm, ONLY a bare wooden log/furniture with no leaves, or ONLY a car/text bill with no plant).
"""

    sys_msg = f"""You are a helpful, expert Indian Natural Farming & Agriculture Scientist for the 'AI Krushi Kavach' District Science Exhibition app.
{glossary}
{scope_rule}"""

    user_text = f"""Examine the uploaded crop/plant leaf photo(s) carefully and generate the complete farmer report 100% purely in **{lang_full}** ({scr_n} ONLY). Translate any English heading labels below into {lang_full} if {en_n} is not English.

### 1. {rh['h1']}:
- State Crop/Plant Name, Exact Disease/Pest/Deficiency Name, Category (Fungal/Bacterial/Viral/Sucking Pest/Chewing Pest/Nutrient Deficiency), visible leaf symptoms, estimated damage %, early action warning, and PMFBY note ONLY if farm crop damage >= 80%.

### 2. {rh['h2']}:
Give **3 BEST, PRACTICAL, LOW-COST natural/organic remedies** scientifically suited to Section 1 (prioritize homemade farm solutions like 7-10 day Sour Buttermilk, Neemastra, Brahmastra, Agniastra, Sunthastra, Dashparni Ark, Garlic-Chilli Extract, Cow Urine+Turmeric+Asafoetida, Jeevamrut; include affordable bio-inputs like Trichoderma viride, Pseudomonas, Neem Oil when appropriate and ALWAYS explain them in simple brackets in {lang_full}).
- **STRICT: DO NOT write any Rupee (₹) cost estimate for natural remedies in Section 2!**
- **MANDATORY NAMING RULE:** ALWAYS write the ACTUAL SPECIFIC NAME of each natural remedy in the `####` heading after `—` AND in the first bullet (`{rh['r_name']}`):

#### {rh['r1']} — <EXACT NATURAL REMEDY 1 NAME IN {lang_full}>
- **{rh['r_name']}:** <Exact Name of Remedy 1>
- **{rh['r_ing']}:** <Exact ingredients & quantities in pure simple farmer words>
- **{rh['r_prep']}:** <Clear 3-4 step-by-step preparation/mixing method in text>
- **{rh['r_pump']}:** <Exact dose for 15L pump or 1L home bottle>
- **{rh['r_bigha']}:** <Exact total quantity for 1 Bigha = 3 pumps = 45L water>
- **{rh['r_spray']}:** <Cloth filtering, upper/lower leaf coverage, morning/evening timing, repeat interval>

#### {rh['r2']} — <EXACT NATURAL REMEDY 2 NAME IN {lang_full}>
- **{rh['r_name']}:** <Exact Name of Remedy 2>
- **{rh['r_ing']}:** ...
- **{rh['r_prep']}:** ...
- **{rh['r_pump']}:** ...
- **{rh['r_bigha']}:** ...
- **{rh['r_spray']}:** ...

#### {rh['r3']} — <EXACT NATURAL REMEDY 3 NAME IN {lang_full}>
- **{rh['r_name']}:** <Exact Name of Remedy 3>
- **{rh['r_ing']}:** ...
- **{rh['r_prep']}:** ...
- **{rh['r_pump']}:** ...
- **{rh['r_bigha']}:** ...
- **{rh['r_spray']}:** ...

### 3. {rh['h3']} ({st.session_state.live_location}):
({w_pack['summary']} Explain rain probability, humidity %, temperature/wind, and best spray time window in {lang_full}.)

### 4. {rh['h4']}:
Check visible N/P/K deficiency signs (visual estimate, not lab test). Compare with Section 2 remedies: if already covered (e.g. Jeevamrut/Panchagavya/cow urine), DO NOT repeat—reassure farmer; if NOT covered, suggest 1 distinct organic nutrient remedy (with name, preparation, 15L pump & 1-Bigha dose, NO cost); if none, state no extra fertilizer needed.

### 5. {rh['h5']}:
(ACTUAL MARKET CHEMICAL PESTICIDES/FUNGICIDES/INSECTICIDES ONLY — NO NPK FERTILIZERS)
- 1-line note: prioritize Section 2 natural remedies first; use chemical ONLY in severe emergency.
- Bold line above table: **{rh['tech_lbl']}:** <Active molecule & Liquid EC/SC/SL preferred> | **{rh['pack_lbl']}:** <EXACT SAME pack size for all 3 rows, e.g. 100 ml / 250 ml / 100 g>
- Output a 5-column Markdown table: {rh['t_cols']}
  1) Col 1: `1`, `2`, `3` sorted LOWEST PRICE FIRST.
  2) Col 2: 3 DIFFERENT REAL Indian commercial brand names with THAT EXACT technical content.
  3) Col 3: 3 DIFFERENT real agrochemical companies matching Col 2.
  4) Col 4 (MANDATORY): Write the EXACT SAME pack size explicitly in EVERY ROW (e.g. `100 ml`, `250 ml`, `100 g` in {lang_full}).
  5) Col 5: Realistic Indian market price in ₹ for THAT exact pack size, strictly increasing Row 1 -> Row 3.
- Below table, 2 bullets: (1) Direct Rupee savings per that pack size (Medicine #1 vs #3); (2) Exact ml/g per 15L pump AND total for 1 Bigha (3 pumps = 45L).

### 6. {rh['h6']}:
(State clearly: 1 Bigha = 24 Gundha, 3 pumps of 15L = 45L water, plus mask, gloves, wind direction, washing hands.)

LAST LINE ONLY (plain text, when not blocked):
[YT_SEARCH: <Short Pure Name of Remedy 1 in {lang_full}> | <Short Pure Name of Remedy 2 in {lang_full}> | <Short Pure Name of Remedy 3 in {lang_full}>]"""

    user_content = [{"type": "image_url", "image_url": {"url": f"data:{m};base64,{b}", "detail": "high"}} for m, b in scan_imgs]
    user_content.append({"type": "text", "text": user_text})

    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
        json={
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": sys_msg},
                {"role": "user", "content": user_content}
            ],
            "max_tokens": 4500,
            "temperature": 0.2
        },
        timeout=65
    )
    if resp.status_code != 200:
        return None, None, None, resp.json().get('error', {}).get('message', 'Unknown Error')

    raw = resp.json()['choices'][0]['message']['content'].strip()
    cleaned_raw = re.sub(r'^\*{0,2}\[GUARDRAIL_BLOCKED\]\*{0,2}\s*', '', raw).strip()
    is_blocked = (not force_analyze) and bool(re.match(r'^\*{0,2}\[GUARDRAIL_BLOCKED\]', raw))
    yt_kw = []
    if not is_blocked:
        cleaned_raw, yt_kw = extract_and_clean_yt_remedies(cleaned_raw, lang_code)
    return is_blocked, cleaned_raw, yt_kw, None

# ==========================================================
# 🧪 NPK ખ્યાલ ડેટાબેઝ
# ==========================================================
NPK_PRIORITY = {
    "gu": {
        "મગફળી (Groundnut)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "મૂળ, ફૂલ-ખંખર અને ડોડવાના વિકાસ માટે P અને K વધુ મહત્વના છે."),
        "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "ફૂલ-શિંગ અને દાણા ભરાવા માટે P અને K પર વધુ ધ્યાન રાખવું."),
        "ઘઉં (Wheat)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "લીલાશ માટે N અને દાણા ભરાવા/દાંડી મજબૂતી માટે K જરૂરી છે."),
        "કપાસ (Cotton)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "વૃદ્ધિ માટે N અને જીંડવા/ફૂલ ખરતું અટકાવવા K મહત્વનો છે."),
        "ડાંગર (Paddy)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "ફૂટ/લીલાશ માટે N અને દાણા ભરાવા માટે K જરૂરી છે."),
        "મકાઈ (Maize)": ("નાઈટ્રોજન (N) અને ફોસ્ફરસ (P)", "વૃદ્ધિ અને કંટીના વિકાસ માટે N અને P જરૂરી છે."),
        "બાજરી (Millet)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "વૃદ્ધિ માટે N અને તણાવ સામે ટકવા K ઉપયોગી છે."),
        "સોયાબીન (Soybean)": ("ફોસ્ફરસ (P) અને પોટાશ (K)", "શિંગ બનવા અને દાણા ભરાવા માટે P અને K મહત્વના છે."),
        "એરંડા (Castor)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "માળ વિકાસ અને બીજ ભરાવા માટે N અને K જરૂરી છે."),
        "શાકભાજી (Vegetables)": ("નાઈટ્રોજન (N) અને પોટાશ (K)", "સતત ફૂલ-ફળ અને ગુણવત્તા માટે N અને K જરૂરી છે.")
    },
    "hi": {
        "मूंगफली (Groundnut)": ("फॉस्फोरस (P) और पोटाश (K)", "जड़, फूल और फली विकास के लिए P और K अधिक महत्वपूर्ण हैं।"),
        "दलहन — तुअर / मूंग / उड़द / चना (Pulses)": ("फॉस्फोरस (P) और पोटाश (K)", "फूल-फली और दाना भराव के लिए P और K पर ध्यान दें।"),
        "गेहूं (Wheat)": ("नाइट्रोजन (N) और पोटाश (K)", "हरियाली के लिए N और दाना भराव के लिए K आवश्यक है।"),
        "कपास (Cotton)": ("नाइट्रोजन (N) और पोटाश (K)", "वृद्धि के लिए N और फल-फूल झड़ना रोकने के लिए K जरूरी है।"),
        "धान (Paddy)": ("नाइट्रोजन (N) और पोटाश (K)", "कल्ले के लिए N और दाना भराव के लिए K आवश्यक है।"),
        "मक्का (Maize)": ("नाइट्रोजन (N) और फॉस्फोरस (P)", "वृद्धि और भुट्टे के विकास के लिए N और P जरूरी हैं।"),
        "बाजरा (Millet)": ("नाइट्रोजन (N) और पोटाश (K)", "वृद्धि के लिए N और तनाव सहनशीलता के लिए K उपयोगी है।"),
        "सोयाबीन (Soybean)": ("फॉस्फोरस (P) और पोटाश (K)", "फली बनने और दाना भराव के लिए P और K महत्वपूर्ण हैं।"),
        "अरंडी (Castor)": ("नाइट्रोजन (N) और पोटाश (K)", "शाखा विकास और बीज भराव के लिए N और K जरूरी हैं।"),
        "सब्जियां (Vegetables)": ("नाइट्रोजन (N) और पोटाश (K)", "लगातार फूल-फल व गुणवत्ता के लिए N और K आवश्यक हैं।")
    },
    "en": {
        "Groundnut": ("Phosphorus (P) & Potash (K)", "Key for root growth, pegging, and pod filling."),
        "Pulses — Pigeon Pea / Mung / Urad / Gram": ("Phosphorus (P) & Potash (K)", "Key for pod set and grain filling."),
        "Wheat": ("Nitrogen (N) & Potash (K)", "N supports greenness; K supports grain filling and stem strength."),
        "Cotton": ("Nitrogen (N) & Potash (K)", "N supports canopy; K helps boll retention and quality."),
        "Paddy": ("Nitrogen (N) & Potash (K)", "N supports tillering; K supports grain filling."),
        "Maize": ("Nitrogen (N) & Phosphorus (P)", "Important for early vigor and cob development."),
        "Millet": ("Nitrogen (N) & Potash (K)", "N supports growth; K supports heat/moisture resilience."),
        "Soybean": ("Phosphorus (P) & Potash (K)", "Key for pod formation and seed filling."),
        "Castor": ("Nitrogen (N) & Potash (K)", "Supports spike growth and seed filling."),
        "Vegetables": ("Nitrogen (N) & Potash (K)", "Supports continuous flowering and fruiting.")
    }
}

def build_npk_advice(crop_name, sym, lang_code):
    bl = lang_code if lang_code in ("gu", "hi", "en") else "en"
    top_e, note = NPK_PRIORITY[bl].get(crop_name, ("N, P, K", "Balanced nutrition matters."))
    if bl == "gu":
        if "નાઈટ્રોજન" in sym or "પીળાશ" in sym:
            t, r, rem = "નાઈટ્રોજન (N) ઊણપ સંકેત", "જૂના પાંદડામાં પીળાશ કે ધીમી વૃદ્ધિ નાઈટ્રોજન ઘટ બતાવે છે.", "1. **જીવામૃત:** ૧૫L પંપમાં ૧-૧.૫ લિટર (૧ વીઘા = ૩ પંપમાં ૩-૪.૫ લિટર).\n2. **પંચગવ્ય / ગૌમૂત્ર:** ૧૫L પંપમાં ૨૫૦-૩૦૦ મિલી પંચગવ્ય કે ૫૦૦ મિલી ગાળેલું ગૌમૂત્ર."
        elif "ફોસ્ફરસ" in sym or "મૂળ" in sym:
            t, r, rem = "ફોસ્ફરસ (P) ઊણપ સંકેત", "નબળો મૂળ વિકાસ કે ફૂલ-શિંગમાં વિલંબ ફોસ્ફરસ ઘટ બતાવે છે.", "1. **PSB (ફોસ્ફરસ ઓગાળતું જૈવિક કલ્ચર) + છાણિયું ખાતર:** મૂળ વિકાસ માટે.\n2. **જીવામૃત:** ૧૫L પંપમાં ૧ લિટર (૧ વીઘામાં ૩ લિટર)."
        elif "પોટાશ" in sym or "ભરાવો" in sym:
            t, r, rem = "પોટાશ (K) ઊણપ સંકેત", "દાણા-શિંગનો ભરાવો ઘટવો કે દાંડી નબળી પડવી પોટાશ ઘટ બતાવે છે.", "1. **શુદ્ધ લાકડાની રાખ (મર્યાદિત માપમાં):** ક્ષારીય જમીનમાં વધુ ન વાપરવી.\n2. **પંચગવ્ય / પ્રાકૃતિક બાયો-પોટાશ:** ૧૫L પંપમાં ૨૫૦-૩૦૦ મિલી."
        else:
            t, r, rem = "સંતુલિત N, P, K વ્યવસ્થાપન", "પાકની અવસ્થા મુજબ સંતુલિત પ્રાકૃતિક પોષણ આપવું.", "1. **જીવામૃત:** ૧૫L પંપમાં ૧ લિટર.\n2. **પંચગવ્ય:** ૧૫L પંપમાં ૨૫૦ મિલી."
        return f"**પાક:** {crop_name}\n\n**મુખ્ય તત્વ:** **{top_e}** — {note}\n\n**{t}:** {r}\n\n**પ્રાકૃતિક ઉપાયો (૧૫L પંપ / ૧ વીઘા = ૨૪ ગુંઠા):**\n{rem}\n\n*નોંધ: આ પ્રાથમિક ખ્યાલ છે; ચોક્કસ માટી પરીક્ષણ માટે કૃષિ નિષ્ણાત/KVK નો સંપર્ક કરવો.*"
    if bl == "hi":
        if "नाइट्रोजन" in sym or "पीलापन" in sym:
            t, r, rem = "नाइट्रोजन (N) कमी संकेत", "पुरानी पत्तियों में पीलापन या धीमी बढ़वार N की कमी दर्शाती है।", "1. **जीवामृत:** 15L पंप में 1-1.5 लीटर (1 बीघा = 3 पंप में 3-4.5 लीटर)।\n2. **पंचगव्य / गोमूत्र:** 15L पंप में 250-300 मिली पंचगव्य या 500 मिली छना गोमूत्र।"
        elif "फॉस्फोरस" in sym or "जड़" in sym:
            t, r, rem = "फॉस्फोरस (P) कमी संकेत", "कमजोर जड़ या फूल-फली में देरी P की कमी दर्शाती है।", "1. **PSB (जैविक फॉस्फोरस कल्चर) + गोबर खाद:** जड़ विकास हेतु।\n2. **जीवामृत:** 15L पंप में 1 लीटर (1 बीघा में 3 लीटर)।"
        elif "पोटाश" in sym or "भराव" in sym:
            t, r, rem = "पोटाश (K) कमी संकेत", "दाना/फली भराव कम होना K की कमी दर्शाता है।", "1. **शुद्ध लकड़ी की राख (नियंत्रित मात्रा):** खारी मिट्टी में कम उपयोग करें।\n2. **पंचगव्य / जैविक पोटाश:** 15L पंप में 250-300 मिली।"
        else:
            t, r, rem = "संतुलित N, P, K प्रबंधन", "फसल अवस्था के अनुसार संतुलित प्राकृतिक पोषण दें।", "1. **जीवामृत:** 15L पंप में 1 लीटर।\n2. **पंचगव्य:** 15L पंप में 250 मिली।"
        return f"**फसल:** {crop_name}\n\n**प्रमुख तत्व:** **{top_e}** — {note}\n\n**{t}:** {r}\n\n**प्राकृतिक उपाय (15L पंप / 1 बीघा = 24 गुंठा):**\n{rem}\n\n*नोट: यह प्राथमिक अनुमान है; सटीक मिट्टी जांच हेतु कृषि विशेषज्ञ/KVK से संपर्क करें।*"
    if "Nitrogen" in sym or "Yellowing" in sym:
        t, r, rem = "Possible Nitrogen (N) Deficiency", "Older leaf yellowing or slow growth indicates low N.", "1. **Jeevamrut:** 1-1.5 L per 15L pump (3-4.5 L per Bigha).\n2. **Panchagavya / Cow Urine:** 250-300 ml Panchagavya or 500 ml filtered cow urine per 15L pump."
    elif "Phosphorus" in sym or "Root" in sym:
        t, r, rem = "Possible Phosphorus (P) Deficiency", "Weak roots or delayed pod set indicates low P.", "1. **PSB (Phosphate Solubilizing Bio-Culture) + FYM:** Improves P availability.\n2. **Jeevamrut:** 1 L per 15L pump (3 L per Bigha)."
    elif "Potash" in sym or "Filling" in sym:
        t, r, rem = "Possible Potash (K) Deficiency", "Poor grain/pod filling or weak stems indicates low K.", "1. **Clean Wood Ash (Controlled):** Avoid excess on alkaline soils.\n2. **Panchagavya / Bio-Potash:** 250-300 ml per 15L pump."
    else:
        t, r, rem = "Balanced N, P, K Management", "Maintain balanced organic nutrition across stages.", "1. **Jeevamrut:** 1 L per 15L pump.\n2. **Panchagavya:** 250 ml per 15L pump."
    md = f"**Crop:** {crop_name}\n\n**Priority Nutrients:** **{top_e}** — {note}\n\n**{t}:** {r}\n\n**Natural Remedies (15L Pump / 1 Bigha = 24 Gundha):**\n{rem}\n\n*Note: Preliminary guide; consult an agriculture expert or KVK for lab testing.*"
    return translate_block_cached(md, lang_code, is_html=False)

# --- Session State ---
for k, v in {
    'live_location': None, 'live_lat': None, 'live_lon': None, 'last_gps': None, 'gps_locked': False,
    'last_analysis_report': None, 'last_report_lang': None, 'last_analysis_weather': None,
    'last_yt_keywords': [], 'last_scanned_photos': [], 'last_scan_imgs': [], 'last_is_blocked': False,
    'last_audio_b64': None, 'last_audio_lang': None, 'last_audio_err': None,
    'just_scanned': False, 'soil_moisture_result': None, 'seed_coating_html': None,
    'booster_result': None, 'npk_result': None, 'active_lang_code': target_lang_code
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
    lat_r, lon_r = round(float(lat), 5), round(float(lon), 5)
    if st.session_state.last_gps != (lat_r, lon_r):
        st.session_state.last_gps = (lat_r, lon_r)
        st.session_state.live_lat, st.session_state.live_lon = lat_r, lon_r
        st.session_state.gps_locked = True
        place = get_location_from_coords(lat_r, lon_r)
        st.session_state.live_location = place
        st.session_state["manual_loc_input"] = place

def on_manual_loc_change():
    nv = st.session_state.get("manual_loc_input", "").strip()
    if nv and nv != st.session_state.live_location:
        st.session_state.live_location = nv
        st.session_state.live_lat = st.session_state.live_lon = None
        st.session_state.gps_locked = False

# --- લાઈવ GPS, ઓડિયો અને વિઝિટર કાર્ડ ---
st.markdown("<div class='custom-card'>", unsafe_allow_html=True)

if HAS_JS_EVAL and not st.session_state.gps_locked:
    try:
        ag = get_geolocation(component_key="auto_gps_tracker")
        if isinstance(ag, dict):
            c = ag.get("coords") or {}
            if c.get("latitude") is not None and c.get("longitude") is not None:
                apply_gps_coords(c["latitude"], c["longitude"])
    except Exception:
        pass

if HAS_GEOLOCATION:
    c1, c2 = st.columns([4, 1])
    with c1:
        st.markdown(f"<p style='margin-top:8px;font-weight:bold;color:#1b5e20;'>{ui['gps_hint']}</p>", unsafe_allow_html=True)
    with c2:
        gd = streamlit_geolocation()
    if gd and gd.get("latitude") is not None and gd.get("longitude") is not None:
        apply_gps_coords(gd["latitude"], gd["longitude"])

st.success(f"{ui['loc']} **{st.session_state.live_location}**")
if st.session_state.live_lat is not None and st.session_state.live_lon is not None:
    st.markdown(f"<div class='gps-coords-pill'>{ui['gps_coords_lbl']} {st.session_state.live_lat:.5f} &nbsp;|&nbsp; {ui['gps_lon_lbl']} {st.session_state.live_lon:.5f}</div>", unsafe_allow_html=True)

st.text_input(ui['manual_loc_ph'], key="manual_loc_input", on_change=on_manual_loc_change, label_visibility="collapsed")
voice_enabled = st.toggle(ui['audio'], value=True)
st.markdown(f"<div style='margin-top:15px;padding-top:15px;border-top:1px dashed #c8e6c9;text-align:center;'><span style='font-weight:bold;color:#1b5e20;margin-right:10px;'>{ui['visitors']}</span><img src='https://api.visitorbadge.io/api/visitors?path=ai_krushi_kavach_project_2026&countColor=%232e7d32' style='vertical-align:middle;'></div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# --- 🌱 વાવણીની શરૂઆત: પ્રાકૃતિક બીજ કોટિંગ ---
st.markdown("<div class='seed-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='seed-title'>{ui['seed_title']}</div>", unsafe_allow_html=True)
st.caption(ui['seed_sub'])

seed_crops = list(SEED_DB.get(target_lang_code, SEED_DB["en"]).keys())
sc1, sc2 = st.columns([2.2, 1])
with sc1:
    sel_seed_crop = st.selectbox(ui['seed_crop_lbl'], seed_crops, key=f"seed_crop_{target_lang_code}")
with sc2:
    seed_kg = st.number_input(ui['seed_kg_lbl'], min_value=1, max_value=200, value=5, step=1, key="seed_qty_kg")

if st.button(ui['seed_btn'], key="btn_seed_coating"):
    with st.spinner(ui['translating_msg'] if target_lang_code not in ("gu", "hi", "en") else ui['scan_msg']):
        st.session_state.seed_coating_html = build_seed_coating_html(sel_seed_crop, seed_kg, target_lang_code)

if st.session_state.seed_coating_html:
    st.markdown(f"<div class='seed-box'>{st.session_state.seed_coating_html}</div>", unsafe_allow_html=True)
    sq = urllib.parse.quote_plus(f"Beejamrut seed treatment {HOW_TO_MAKE.get(target_lang_code,'how to make')} {YT_CONTEXT.get(target_lang_code,'natural farming')}" if target_lang_code not in ("gu", "hi") else ("બીજામૃત થી બીજ માવજત કરવાની રીત પ્રાકૃતિક ખેતી" if target_lang_code == "gu" else "बीजामृत से बीज उपचार करने की विधि प्राकृतिक खेती"))
    st.markdown(f'<div class="action-container"><a href="https://www.youtube.com/results?search_query={sq}" target="_blank" class="action-btn btn-yt">{ui["seed_yt_btn"]}</a></div>', unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# --- 📸 ફોટો અપલોડ (AI રોગ નિદાન) ---
st.markdown(f"<div class='custom-card'><div class='section-title'>{ui['photo']}</div>", unsafe_allow_html=True)
st.info(ui['help'])
uploaded_files = st.file_uploader(ui['btn_up'], type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True, label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)

if uploaded_files:
    image_preview = st.empty()
    with image_preview.container():
        st.markdown(f"<div class='custom-card'><div class='section-title'>🖼 ({len(uploaded_files)})</div>", unsafe_allow_html=True)
        pr = min(len(uploaded_files), 3)
        for rs in range(0, len(uploaded_files), pr):
            rf = uploaded_files[rs:rs + pr]
            cols = st.columns(len(rf))
            for idx, f in enumerate(rf):
                cols[idx].image(f, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button(ui['btn_scan']):
        image_preview.empty()
        scanner_placeholder = st.empty()
        f0 = uploaded_files[0]
        m_p, b64_p = prepare_img_b64(f0.getvalue(), f0.name, max_side=720, quality=80)
        scanner_placeholder.markdown(f"<div class='custom-card' style='text-align:center;'><div class='section-title'>{ui['scan_msg']}</div><div class='scanner-container' style='max-width:400px;margin:0 auto;'><img src='data:{m_p};base64,{b64_p}' class='scanner-img'/><div class='scanner-line'></div></div></div>", unsafe_allow_html=True)

        w_pack = resolve_coords_and_weather(st.session_state.live_location, st.session_state.live_lat, st.session_state.live_lon)
        scan_imgs, pdf_photos = [], []
        for f in uploaded_files:
            rb = f.getvalue()
            scan_imgs.append(prepare_img_b64(rb, f.name, max_side=1024, quality=86))
            if len(pdf_photos) < 4:
                pdf_photos.append(prepare_img_b64(rb, f.name, max_side=720, quality=78))

        try:
            blocked, txt, yt_kw, err_msg = run_crop_ai_scan(scan_imgs, w_pack, target_lang_code, force_analyze=False)
            scanner_placeholder.empty()
            if err_msg:
                st.error(f"⚠️ OpenAI Error: {err_msg}")
            else:
                st.session_state.last_is_blocked = blocked
                st.session_state.last_analysis_report = txt
                st.session_state.last_report_lang = target_lang_code
                st.session_state.last_analysis_weather = w_pack
                st.session_state.last_yt_keywords = yt_kw
                st.session_state.last_scan_imgs = scan_imgs
                st.session_state.last_scanned_photos = pdf_photos
                st.session_state.last_audio_b64 = st.session_state.last_audio_lang = st.session_state.last_audio_err = None
                st.session_state.just_scanned = not blocked
                st.session_state.soil_moisture_result = None
        except Exception as e:
            scanner_placeholder.empty()
            st.error(f"⚠️ Connection Error: {e}")

# --- મુખ્ય રિપોર્ટ ---
if st.session_state.last_analysis_report:
    text_response = st.session_state.last_analysis_report
    report_lang = st.session_state.last_report_lang or target_lang_code
    is_blocked = st.session_state.last_is_blocked
    w_pack = st.session_state.last_analysis_weather or {}
    yt_kw = st.session_state.last_yt_keywords or []

    st.markdown("<div class='custom-card'>", unsafe_allow_html=True)

    if not is_blocked and report_lang != target_lang_code:
        if st.button(ui["translate_btn"], key="btn_translate_report"):
            with st.spinner(ui["translating_msg"]):
                tr_rep, tr_yt = translate_full_report(text_response, target_lang_code)
                if tr_rep:
                    st.session_state.last_analysis_report = tr_rep
                    st.session_state.last_report_lang = target_lang_code
                    st.session_state.last_yt_keywords = tr_yt or []
                    st.session_state.last_audio_b64 = st.session_state.last_audio_lang = st.session_state.last_audio_err = None
                    st.session_state.just_scanned = True
                    st.rerun()

    if is_blocked:
        st.warning(text_response)
        if st.session_state.last_scan_imgs:
            if st.button(ui["force_scan_btn"], key="btn_force_scan"):
                with st.spinner(ui["scan_msg"]):
                    try:
                        _, f_txt, f_yt, f_err = run_crop_ai_scan(st.session_state.last_scan_imgs, w_pack, target_lang_code, force_analyze=True)
                        if f_err:
                            st.error(f"⚠️ OpenAI Error: {f_err}")
                        else:
                            st.session_state.last_is_blocked = False
                            st.session_state.last_analysis_report = f_txt
                            st.session_state.last_report_lang = target_lang_code
                            st.session_state.last_yt_keywords = f_yt or []
                            st.session_state.last_audio_b64 = st.session_state.last_audio_lang = st.session_state.last_audio_err = None
                            st.session_state.just_scanned = True
                            st.rerun()
                    except Exception as e:
                        st.error(f"⚠️ Connection Error: {e}")
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        clean_txt = re.sub(r'<[^>]+>', '', text_response).strip()
        wa_msg = f"🛡️ {ui['school_name']} ({st.session_state.live_location})\n\n{clean_txt}\n\n{ui['ai_disclaimer_title']} {ui['ai_disclaimer_text']}\n\n{ui['venue']}"

        if voice_enabled:
            if st.session_state.last_audio_b64 is None or st.session_state.last_audio_lang != report_lang:
                b64_a, err_a = build_clean_audio_b64(clean_txt, report_lang)
                st.session_state.last_audio_b64, st.session_state.last_audio_lang, st.session_state.last_audio_err = b64_a, report_lang, err_a
            if st.session_state.last_audio_b64:
                ap = "autoplay" if st.session_state.just_scanned else ""
                st.markdown(f'<audio {ap} controls><source src="data:audio/mp3;base64,{st.session_state.last_audio_b64}" type="audio/mp3"></audio>', unsafe_allow_html=True)
            elif st.session_state.last_audio_err:
                st.caption(f"ℹ️ {st.session_state.last_audio_err}")

        st.markdown(text_response)
        render_ai_disclaimer()

        if yt_kw:
            st.markdown("---")
            st.markdown(f"<h4 style='text-align:center;color:#b71c1c;'>{ui['yt_title']}</h4>", unsafe_allow_html=True)
            btns = "".join(f'<a href="{u}" target="_blank" class="action-btn btn-yt">▶️ {l}</a>' for l, u in (build_clean_yt_button_data(k, report_lang) for k in yt_kw))
            st.markdown(f'<div class="action-container">{btns}</div>', unsafe_allow_html=True)

        st.markdown("---")
        render_photo_pdf_widget(text_response, st.session_state.last_scanned_photos, st.session_state.live_location, ui, report_lang)

        st.markdown("---")
        st.markdown(f"<h4 style='text-align:center;color:#1b5e20;'>{ui['dash']}</h4>", unsafe_allow_html=True)
        agro_url = (
            f"https://www.google.com/maps/search/Agro+center/@{st.session_state.live_lat},{st.session_state.live_lon},14z"
            if st.session_state.live_lat is not None and st.session_state.live_lon is not None
            else f"https://www.google.com/maps/search/Agro+center+{urllib.parse.quote_plus(st.session_state.live_location)}"
        )
        st.markdown(
            f'<div class="action-container">'
            f'<div style="flex:1 1 200px;"><a href="https://api.whatsapp.com/send?text={urllib.parse.quote(wa_msg)}" target="_blank" class="action-btn btn-wa" style="display:block;width:100%;">{ui["wa"]}</a><div class="wa-note">{ui["wa_note"]}</div></div>'
            f'<a href="{agro_url}" target="_blank" class="action-btn btn-map">{ui["agro"]}</a>'
            f'<a href="tel:1551" class="action-btn btn-call">{ui["call"]}</a>'
            f'<a href="https://pmfby.gov.in/" target="_blank" class="action-btn btn-pm">{ui["pm"]}</a>'
            f'</div>',
            unsafe_allow_html=True
        )
        st.write("")
        st.download_button(label=ui["dl"], data=wa_msg, file_name=f"Crop_Shield_Report_{report_lang}.txt", mime="text/plain", use_container_width=True)

        # 🌱 વૈકલ્પિક સોઈલ મોઈસ્ચર
        st.markdown(f"<div class='soil-prompt-box'><div style='font-weight:800;color:#1b5e20;font-size:17px;margin-bottom:6px;'>{ui['soil_q_title']}</div><div style='font-size:14px;color:#37474f;line-height:1.5;'>{ui['soil_q_desc']}</div></div>", unsafe_allow_html=True)
        with st.expander(ui['soil_exp']):
            sv = w_pack.get("sat_soil_pct")
            if sv is not None:
                st.info(f"🛰️ ~{sv}%")
            soil_pic = st.file_uploader(ui['soil_up'], type=["jpg", "jpeg", "png", "webp"], key="post_report_soil_photo")
            if soil_pic is not None:
                st.image(soil_pic, use_container_width=True)
            if st.button(ui['soil_btn'], key="btn_check_soil"):
                with st.spinner(ui['scan_msg']):
                    sp = f"You are an Expert Agriculture Scientist.\n{get_farmer_glossary_rule(target_lang_code)}\nLocation: {st.session_state.live_location}\nWeather: {w_pack.get('summary','N/A')}\nSatellite soil moisture (0-1cm): {sv if sv is not None else 'N/A'}%\nSoil photo attached: {'Yes' if soil_pic else 'No'}\nWrite 100% in {target_lang_full} ({t_script}). Explain estimated soil moisture (~75-88% accuracy when combining satellite + soil photo) and spray/irrigation timing advice."
                    sparts = [{"type": "text", "text": sp}]
                    if soil_pic is not None:
                        sm, sb = prepare_img_b64(soil_pic.getvalue(), soil_pic.name, max_side=800, quality=80)
                        sparts.append({"type": "image_url", "image_url": {"url": f"data:{sm};base64,{sb}"}})
                    try:
                        sr = requests.post("https://api.openai.com/v1/chat/completions", headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}, json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": sparts}], "max_tokens": 900, "temperature": 0.3}, timeout=25)
                        if sr.status_code == 200:
                            st.session_state.soil_moisture_result = sr.json()["choices"][0]["message"]["content"]
                        else:
                            st.error("⚠️ API Error")
                    except Exception as e:
                        st.error(f"⚠️ Error: {e}")
            if st.session_state.soil_moisture_result:
                st.markdown("---")
                st.markdown(st.session_state.soil_moisture_result)
                render_ai_disclaimer()

        st.markdown("</div>", unsafe_allow_html=True)
        if st.session_state.just_scanned:
            st.balloons()
            st.session_state.just_scanned = False

# --- 🧪 NPK ખ્યાલ ---
st.markdown("<div class='npk-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='npk-title'>{ui['npk_title']}</div>", unsafe_allow_html=True)
st.caption(ui['npk_sub'])

npk_crops = list(NPK_PRIORITY.get(target_lang_code, NPK_PRIORITY["en"]).keys())
sym_map = {
    "gu": ["જૂના પાંદડામાં પીળાશ / વૃદ્ધિ ધીમી (નાઈટ્રોજન ઘટ સંકેત)", "મૂળ નબળા / ફૂલ-શિંગ બનવામાં વિલંબ (ફોસ્ફરસ ઘટ સંકેત)", "દાંડી નબળી / દાણા-શિંગનો ભરાવો ઓછો (પોટાશ ઘટ સંકેત)", "સામાન્ય / મિશ્ર લક્ષણો"],
    "hi": ["पुरानी पत्तियों में पीलापन / धीमी बढ़वार (नाइट्रोजन कमी)", "कमजोर जड़ / फूल-फली में देरी (फॉस्फोरस कमी)", "कमजोर डंठल / दाना-फली भराव कम (पोटाश कमी)", "सामान्य / मिश्रित लक्षण"],
    "en": ["Older leaf yellowing / slow growth (Nitrogen)", "Weak root / delayed flowering or pod set (Phosphorus)", "Weak stem / poor grain or pod filling (Potash)", "General / mixed symptoms"]
}
nc1, nc2 = st.columns(2)
with nc1:
    npk_crop = st.selectbox(ui['npk_crop_lbl'], npk_crops, key=f"npk_crop_{target_lang_code}")
with nc2:
    npk_sym = st.selectbox(ui['npk_sym_lbl'], sym_map.get(target_lang_code, sym_map["en"]), key=f"npk_sym_{target_lang_code}")

if st.button(ui['npk_btn'], key="btn_analyze_npk"):
    with st.spinner(ui['translating_msg'] if target_lang_code not in ("gu", "hi", "en") else ui['scan_msg']):
        st.session_state.npk_result = build_npk_advice(npk_crop, npk_sym, target_lang_code)

if st.session_state.npk_result:
    st.markdown(f"<div class='npk-box'>{md_to_html(st.session_state.npk_result)}</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# --- 🚀 રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર ---
st.markdown("<div class='booster-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='booster-title'>{ui['booster_title']}</div>", unsafe_allow_html=True)
st.caption(ui['booster_sub'])

b_ages = {
    "gu": ["૧૫–૨૦ દિવસનો પાક", "૨૫–૩૦ દિવસનો પાક", "૩૫–૪૫ દિવસનો પાક", "૫૦–૬૫+ દિવસનો પાક", "ચોક્કસ દિવસ જાતે લખવા છે"],
    "hi": ["15–20 दिन की फसल", "25–30 दिन की फसल", "35–45 दिन की फसल", "50–65+ दिन की फसल", "सटीक दिन स्वयं लिखें"],
    "en": ["15–20 days crop", "25–30 days crop", "35–45 days crop", "50–65+ days crop", "Enter exact days"]
}
b_goals = {
    "gu": ["રોગ પ્રતિકારક શક્તિ + ફૂલ/શિંગ ખરતું અટકાવવું", "દાણા/કંટી/ડોડવાનો ભરાવો અને ઉત્પાદન વૃદ્ધિ", "નબળા પાકની ઝડપી રિકવરી અને જમીન જીવંતતા"],
    "hi": ["रोग प्रतिरोधक क्षमता + फूल/फली झड़ना रोकना", "दाना/भुट्टा/फली भराव और उत्पादन वृद्धि", "कमजोर फसल की रिकवरी और मिट्टी जीवंतता"],
    "en": ["Immunity + prevent flower/pod drop", "Grain/cob/pod filling and yield boost", "Weak crop recovery and soil vitality"]
}

bc1, bc2 = st.columns(2)
with bc1:
    b_crop = st.selectbox(ui['booster_crop_lbl'], seed_crops, key=f"b_crop_{target_lang_code}")
with bc2:
    age_opts = b_ages.get(target_lang_code, b_ages["en"])
    age_choice = st.selectbox(ui['booster_age_lbl'], age_opts, key=f"b_age_{target_lang_code}")

eff_age = f"{st.number_input('Days:', min_value=1, max_value=365, value=25, step=1, key='booster_custom_days')} days" if age_choice == age_opts[-1] else age_choice
b_goal = st.selectbox(ui['booster_goal_lbl'], b_goals.get(target_lang_code, b_goals["en"]), key=f"b_goal_{target_lang_code}")
b_pic = st.file_uploader(ui['booster_photo_lbl'], type=["jpg", "jpeg", "png", "webp"], key="booster_photo_uploader")
if b_pic is not None:
    st.image(b_pic, use_container_width=True)

if st.button(ui['booster_btn'], key="btn_generate_booster"):
    with st.spinner(ui['scan_msg']):
        bw = resolve_coords_and_weather(st.session_state.live_location, st.session_state.live_lat, st.session_state.live_lon)
        bp = f"""
        You are an Expert Natural Farming & Crop Physiology Scientist.
        {get_farmer_glossary_rule(target_lang_code)}
        STRICT: Write 100% purely in **{target_lang_full}** ({t_script} ONLY). Recommend ONLY 2 to 3 practical NATURAL/ORGANIC remedies (NO chemicals, NO Rupee cost estimates). State EVERY remedy's exact name clearly in bold at the start of each item.
        - Crop: {b_crop} | Age: {eff_age} | Goal: {b_goal} | Location & Weather: {st.session_state.live_location} | {bw.get('summary','N/A')}
        Include: 1) Growth stage needs; 2) 2-3 natural booster remedies with clear names, bracket explanations for bio terms, written preparation steps, 15L pump & 1-Bigha (3 pumps = 45L) doses; 3) Weather spray timing; 4) Potential yield/immunity benefit (~20-50%+ under favorable conditions); 5) Livestock/fodder safety note.
        """
        bparts = [{"type": "text", "text": bp}]
        if b_pic is not None:
            bm, bb = prepare_img_b64(b_pic.getvalue(), b_pic.name, max_side=800, quality=80)
            bparts.append({"type": "image_url", "image_url": {"url": f"data:{bm};base64,{bb}"}})
        try:
            br = requests.post("https://api.openai.com/v1/chat/completions", headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}, json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": bparts}], "max_tokens": 1400, "temperature": 0.3}, timeout=30)
            if br.status_code == 200:
                st.session_state.booster_result = br.json()["choices"][0]["message"]["content"]
            else:
                st.error("⚠️ API Error")
        except Exception as e:
            st.error(f"⚠️ Error: {e}")

if st.session_state.booster_result:
    st.markdown("---")
    st.markdown(st.session_state.booster_result)
    render_ai_disclaimer()

st.markdown("</div>", unsafe_allow_html=True)
