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
.app-header { background: linear-gradient(135deg, #1b5e20, #2e7d32); padding: 20px; border-radius: 0 0 25px 25px; text-align: center; color: white; box-shadow: 0 4px 15px rgba(27, 94, 32, 0.4); margin-top: -60px; margin-bottom: 15px; }
.app-header h1 { font-size: clamp(26px, 6vw, 36px); font-weight: 900; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); color: white;}
.app-header p { font-size: clamp(14px, 3vw, 16px); margin: 5px 0 0 0; opacity: 0.9; }
.lang-box { background: #ffffff; padding: 14px 18px; border-radius: 15px; box-shadow: 0 4px 14px rgba(0,0,0,0.06); margin-bottom: 20px; border-left: 5px solid #2e7d32; }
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
.npk-box { background: #e0f2f1; border-left: 5px solid #00695c; padding: 15px; border-radius: 12px; margin-top: 12px; line-height: 1.65; color: #1b262c; }

/* રાસાયણિક દવા ભાવ સરખામણી ટેબલ માટે સ્વચ્છ મોબાઈલ સ્ટાઇલ */
.stMarkdown table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 14px; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.stMarkdown th { background-color: #2e7d32; color: white; padding: 10px 8px; text-align: left; font-weight: bold; }
.stMarkdown td { padding: 9px 8px; border-bottom: 1px solid #e0e0e0; background-color: #ffffff; color: #212121; }
.stMarkdown tr:nth-child(even) td { background-color: #f1f8e9; }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
st.markdown("""
<div class="app-header">
    <h1>🛡️ AI કૃષિ કવચ</h1>
    <p>પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક</p>
</div>
""", unsafe_allow_html=True)

# 🌟 ભાષા પસંદગી 🌟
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

st.markdown("<div class='lang-box'>", unsafe_allow_html=True)
selected_lang = st.selectbox(
    "🌐 ભાષા પસંદ કરો / भाषा चुनें / Select Language:",
    list(languages.keys()),
    key="main_language_selector"
)
st.markdown("</div>", unsafe_allow_html=True)

target_lang_code = languages[selected_lang]
target_lang_name = selected_lang.split(" ")[0]

how_to_make_phrase_map = {
    "gu": "કેવી રીતે બનાવવું",
    "hi": "कैसे बनाएं",
    "en": "how to make",
    "mr": "कसे बनवायचे",
    "bn": "কীভাবে তৈরি করবেন",
    "te": "ఎలా తయారు చేయాలి",
    "ta": "எப்படி செய்வது",
    "kn": "ಹೇಗೆ ತಯಾರಿಸುವುದು",
    "or": "କିପରି ପ୍ରସ୍ତୁତ କରିବେ",
    "ml": "എങ്ങനെ ഉണ്ടാക്കാം",
    "pa": "ਕਿਵੇਂ ਬਣਾਈਏ"
}
how_to_make_phrase = how_to_make_phrase_map.get(target_lang_code, "how to make")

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

report_headings_by_lang = {
    "gu": {
        "h1": "પાક/છોડ અને રોગની ઓળખ",
        "h2": "રોગની તીવ્રતા, તબક્કો અને ચેતવણી (%)",
        "h3": "હવામાન, ભેજ અને છંટકાવનો શ્રેષ્ઠ સમય",
        "h4": "રોગ મુજબ પ્રાકૃતિક/ઓર્ગેનિક ઉપાયો (છંટકાવ રીત અને ૧ વીઘા માપ)",
        "h5": "પાન પરથી NPK ઊણપ ખ્યાલ (અલગ ખાતરની જરૂર છે કે નહીં?)",
        "h6": "રાસાયણિક દવાઓ (કટોકટી વિકલ્પ — એક જ કન્ટેન્ટ, ૩ દવાના નામ, કંપની અને ઓછાથી વધુ બજાર ભાવ)",
        "h7": "માપની ગણતરી અને સાવચેતી (૧ વીઘા = ૨૪ ગુંઠા)",
        "t_cols": "| ક્રમ | દવાનું નામ | કંપનીનું નામ | અંદાજિત બજાર ભાવ (₹) |"
    },
    "hi": {
        "h1": "फसल/पौधे और रोग की पहचान",
        "h2": "रोग की तीव्रता, अवस्था और चेतावनी (%)",
        "h3": "मौसम, नमी और छिड़काव का सही समय",
        "h4": "रोग अनुसार प्राकृतिक/जैविक उपाय (छिड़काव विधि और 1 बीघा माप)",
        "h5": "पत्ते से NPK कमी की समझ (क्या अलग खाद की आवश्यकता है?)",
        "h6": "रासायनिक दवाएं (आपातकालीन विकल्प — एक ही कंटेंट, 3 दवाओं के नाम, कंपनी और कम से अधिक बाजार भाव)",
        "h7": "माप की गणना और सावधानियां (1 बीघा = 24 गुंठा)",
        "t_cols": "| क्रम | दवा का नाम | कंपनी का नाम | अनुमानित बाजार भाव (₹) |"
    },
    "en": {
        "h1": "Crop/Plant & Disease Identification",
        "h2": "Disease Severity, Stage & Warning (%)",
        "h3": "Weather, Humidity & Best Spray Time",
        "h4": "Targeted Natural/Organic Remedies (Spraying Method & 1-Bigha Measurement)",
        "h5": "Leaf NPK Deficiency Insight (Is Extra Fertilizer Needed?)",
        "h6": "Chemical Medicines (Emergency Fallback — Same Content, 3 Medicine Names, Companies & Low-to-High Market Price)",
        "h7": "Measurement Calculation & Safety Precautions (1 Bigha = 24 Gundha)",
        "t_cols": "| No. | Medicine Name | Company Name | Est. Market Price (₹) |"
    }
}
rep_h = report_headings_by_lang.get(target_lang_code, report_headings_by_lang["en"])

ui_dict = {
    "gu": {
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
        "gps_hint": "📡 સાચું લાઈવ GPS લોકેશન મેળવવા બાજુના બટન પર ક્લિક કરો:",
        "manual_loc_ph": "જો લોકેશનમાં ભૂલ હોય તો અહીં સુધારો:",
        "photo": "📸 પાક/છોડનો ફોટો પાડો",
        "help": "💡 શ્રેષ્ઠ નિદાન માટે: પાંદડા દેખાતા હોય તેવા બીમાર પાંદડાનો અને આખા છોડનો એમ ૨-૩ ફોટા પાડો.",
        "btn_up": "અહીં ક્લિક કરી ફોટો પાડો",
        "btn_scan": "🚀 વિશ્લેષણ કરો",
        "scan_msg": "🔍 AI સ્કેન કરી રહ્યું છે...",
        "yt_title": "🎥 સૂચવેલી પ્રાકૃતિક દવા બનાવવાના સીધા YouTube વિડિયો",
        "dash": "🛠️ ખેડૂત/ગાર્ડન હેલ્પલાઇન ડેશબોર્ડ",
        "wa": "💬 WhatsApp માં શેર કરો",
        "wa_note": "(નોંધ: ફોટો તમારે જાતે એટેચ કરવો પડશે)",
        "agro": "📍 નજીકનો એગ્રો/નર્સરી સ્ટોર",
        "call": "📞 કિસાન કોલ સેન્ટર",
        "pm": "🌾 પાક વીમા યોજના",
        "dl": "📄 રિપોર્ટ સેવ કરો",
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
        "booster_btn": "⚡ પ્રાકૃતિક બૂસ્ટર પ્લાન તૈયાર કરો"
    },
    "hi": {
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
        "gps_hint": "📡 सटीक लाइव GPS लोकेशन के लिए बटन पर क्लिक करें:",
        "manual_loc_ph": "यदि लोकेशन में सुधार करना हो तो यहाँ लिखें:",
        "photo": "📸 फसल/पौधे की फोटो लें",
        "help": "💡 सर्वोत्तम निदान के लिए: पत्तों सहित बीमार पत्ते और पूरे पौधे की 2-3 फोटो लें।",
        "btn_up": "फोटो अपलोड करने के लिए क्लिक करें",
        "btn_scan": "🚀 विश्लेषण करें",
        "scan_msg": "🔍 AI स्कैन कर रहा है...",
        "yt_title": "🎥 सुझाई गई प्राकृतिक दवा बनाने के सीधे YouTube वीडियो",
        "dash": "🛠️ किसान/गार्डन हेल्पलाइन डैशबोर्ड",
        "wa": "💬 WhatsApp पर शेयर करें",
        "wa_note": "(नोट: फोटो आपको खुद अटैच करना होगा)",
        "agro": "📍 नजदीकी एग्रो/नर्सरी स्टोर",
        "call": "📞 किसान कॉल सेंटर",
        "pm": "🌾 फसल बीमा योजना",
        "dl": "📄 रिपोर्ट सेव करें",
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
        "booster_btn": "⚡ प्राकृतिक बूस्टर योजना तैयार करें"
    },
    "en": {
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
        "gps_hint": "📡 Tap the button to detect your exact live GPS location:",
        "manual_loc_ph": "Edit location manually if needed:",
        "photo": "📸 Take Crop/Plant Photo",
        "help": "💡 For best diagnosis: Take 2-3 photos showing leaves, affected leaf, and whole plant.",
        "btn_up": "Click here to upload photo",
        "btn_scan": "🚀 Analyze Plant",
        "scan_msg": "🔍 AI is scanning...",
        "yt_title": "🎥 Direct YouTube Videos for Recommended Organic Remedies",
        "dash": "🛠️ Farmer/Garden Helpline Dashboard",
        "wa": "💬 Share on WhatsApp",
        "wa_note": "(Note: Attach photo manually in WhatsApp)",
        "agro": "📍 Nearby Agro/Nursery Store",
        "call": "📞 Kisan Call Center",
        "pm": "🌾 Crop Insurance (PMFBY)",
        "dl": "📄 Save Report",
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
        "booster_btn": "⚡ Generate Natural Booster Plan"
    }
}
ui = ui_dict.get(target_lang_code, ui_dict["en"])

# --- વિજ્ઞાન મેળાની વિગતો (જિલ્લા કક્ષા - સ્થળ: કઠલાલ, તારીખ વિના) ---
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

try:
    API_KEY = st.secrets["OPENAI_API_KEY"]
except:
    st.error("⚠️ API Key missing! Add 'OPENAI_API_KEY' in Streamlit secrets.")
    st.stop()

# 🌟 સુધારેલી લાઈવ લોકેશન સિસ્ટમ (GPS + ઇન્ડિયા ફિલ્ટર) 🌟
def get_location_from_coords(lat, lon):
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

            humidity_str = f"{curr_humidity}%" if curr_humidity is not None else "N/A"
            temp_str = f"{curr_temp}°C" if curr_temp is not None else "N/A"
            wind_str = f"{curr_wind} km/h" if curr_wind is not None else "N/A"

            summary = (
                f"Today rain probability {today_rain}% (tomorrow {tomorrow_rain}%, 3-day max {max_rain}%), "
                f"current air humidity {humidity_str}, temperature {temp_str}, wind {wind_str}."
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

def markdown_to_simple_html(md_text):
    """NPK બોક્સમાં **બોલ્ડ** અને *ઇટાલિક* લખાણને સાચા HTML માં ફેરવે છે."""
    html_text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', md_text)
    html_text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', html_text)
    return html_text.replace("\n", "<br>")

# 🧪 પાક મુજબ NPK પ્રાથમિકતા (ગુજરાતી, હિન્દી અને અંગ્રેજીમાં)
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
    crop_map = CROP_NPK_PRIORITY_BY_LANG.get(lang_code, CROP_NPK_PRIORITY_BY_LANG["en"])
    top_elem, crop_note = crop_map.get(crop_name, ("N, P, K", "Balanced nutrition matters across growth stages."))

    if lang_code == "hi":
        if "नाइट्रोजन" in symptom_choice or "पीलापन" in symptom_choice:
            def_title = "नाइट्रोजन (N) की संभावित कमी का संकेत"
            def_reason = "पुरानी पत्तियों में पीलापन या धीमी बढ़वार नाइट्रोजन (N) की कमी का संकेत हो सकता है।"
            remedies = (
                "1. **जीवामृत:** 15 लीटर पंप में 1–1.5 लीटर छना जीवामृत (1 बीघा = 3 पंप = 45 लीटर पानी में कुल 3–4.5 लीटर)।\n"
                "2. **पंचगव्य / गोमूत्र घोल:** 15 लीटर पंप में 250–300 मिली पंचगव्य या 500 मिली छना गोमूत्र (1 बीघा = 3 पंप अनुसार कुल मात्रा)।"
            )
        elif "फॉस्फोरस" in symptom_choice or "जड़" in symptom_choice:
            def_title = "फॉस्फोरस (P) की संभावित कमी का संकेत"
            def_reason = "कमजोर जड़ विकास या फूल/फली बनने में देरी फॉस्फोरस (P) की कमी का संकेत हो सकता है।"
            remedies = (
                "1. **PSB + अच्छी सड़ी गोबर खाद/कम्पोस्ट:** जड़ व पोषण उपलब्धता के लिए PSB और जैविक खाद दें।\n"
                "2. **जीवामृत:** 15 लीटर पंप में 1 लीटर जीवामृत (1 बीघा = 3 पंप = 45 लीटर पानी में कुल 3 लीटर)।"
            )
        elif "पोटाश" in symptom_choice or "भराव" in symptom_choice:
            def_title = "पोटाश (K) की संभावित कमी का संकेत"
            def_reason = "दाना/फली भराव कम होना या डंठल कमजोर होना पोटाश (K) की कमी का संकेत हो सकता है।"
            remedies = (
                "1. **शुद्ध लकड़ी/वनस्पति की राख (उचित मात्रा में):** क्षारीय/खारी मिट्टी में अधिक राख से बचते हुए नियंत्रित मात्रा में उपयोग करें।\n"
                "2. **पंचगव्य / प्राकृतिक बायो-पोटाश टॉनिक:** 15 लीटर पंप में 250–300 मिली पंचगव्य (1 बीघा = 3 पंप अनुसार कुल मात्रा)।"
            )
        else:
            def_title = "N, P, K संतुलन और प्राथमिक लक्षण समझ"
            def_reason = "लक्षणों के अनुसार N, P और K का संतुलित प्राकृतिक प्रबंधन करें।"
            remedies = (
                "1. **जीवामृत:** 15 लीटर पंप में 1 लीटर (1 बीघा = 3 पंप में कुल 3 लीटर)।\n"
                "2. **पंचगव्य:** 15 लीटर पंप में 250 मिली (1 बीघा = 3 पंप में कुल 750 मिली)।"
            )
        return (
            f"**फसल:** {crop_name}\n\n"
            f"**इस फसल में सामान्यतः अधिक ध्यान देने योग्य तत्व:** **{top_elem}** — {crop_note}\n\n"
            f"**{def_title}:** {def_reason}\n\n"
            f"**प्राकृतिक उपाय (15 लीटर पंप और 1 बीघा = 24 गुंठा अनुसार):**\n{remedies}\n\n"
            f"*नोट: यह लक्षणों पर आधारित त्वरित अनुमान है; सटीक मिट्टी जांच के लिए कृषि केंद्र/लैब से संपर्क करें।*"
        )

    if lang_code == "en":
        if "Nitrogen" in symptom_choice or "Yellowing" in symptom_choice:
            def_title = "Possible Nitrogen (N) Deficiency Signal"
            def_reason = "Older leaf yellowing or slow growth can indicate low Nitrogen (N)."
            remedies = (
                "1. **Jeevamrut:** 1–1.5 L strained Jeevamrut per 15L pump (3 pumps = 45L water per Bigha -> 3–4.5 L total).\n"
                "2. **Panchagavya / Filtered Cow Urine:** 250–300 ml Panchagavya or 500 ml filtered cow urine per 15L pump."
            )
        elif "Phosphorus" in symptom_choice or "Root" in symptom_choice:
            def_title = "Possible Phosphorus (P) Deficiency Signal"
            def_reason = "Weak root growth or delayed flowering/pod set can indicate low Phosphorus (P)."
            remedies = (
                "1. **PSB + Well-decomposed Compost/FYM:** Supports phosphorus availability and root development.\n"
                "2. **Jeevamrut:** 1 L per 15L pump (3 pumps = 45L water per Bigha -> 3 L total)."
            )
        elif "Potash" in symptom_choice or "Filling" in symptom_choice:
            def_title = "Possible Potash (K) Deficiency Signal"
            def_reason = "Poor grain/pod filling or weak stems can indicate low Potash (K)."
            remedies = (
                "1. **Clean Wood/Plant Ash (Controlled Amount):** Avoid excess ash on alkaline/saline soils.\n"
                "2. **Panchagavya / Natural Bio-Potash Tonic:** 250–300 ml per 15L pump (scaled across 3 pumps per Bigha)."
            )
        else:
            def_title = "N, P, K Balance & Symptom Note"
            def_reason = "Review N, P, and K needs alongside crop stage and soil health."
            remedies = (
                "1. **Jeevamrut:** 1 L per 15L pump (3 L across 3 pumps per Bigha).\n"
                "2. **Panchagavya:** 250 ml per 15L pump (750 ml across 3 pumps per Bigha)."
            )
        return (
            f"**Crop:** {crop_name}\n\n"
            f"**Higher-priority nutrient focus for this crop:** **{top_elem}** — {crop_note}\n\n"
            f"**{def_title}:** {def_reason}\n\n"
            f"**Natural Remedies (per 15L Pump & 1 Bigha = 24 Gundha):**\n{remedies}\n\n"
            f"*Note: This is a preliminary symptom-based guide, not a substitute for laboratory soil testing.*"
        )

    if "નાઈટ્રોજન" in symptom_choice or "પીળાશ" in symptom_choice:
        def_title = "નાઈટ્રોજન (N) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "જૂના પાંદડામાં પીળાશ, વૃદ્ધિ ધીમી પડવી કે ઝાંખી લીલાશ એ નાઈટ્રોજન (N) ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧–૧.૫ લિટર ગાળેલું જીવામૃત (૧ વીઘા = ૨૪ ગુંઠા માટે ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩–૪.૫ લિટર).\n"
            "2. **પંચગવ્ય / ગૌમૂત્ર દ્રાવણ:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી પંચગવ્ય અથવા ૫૦૦ મિલી ગાળેલું ગૌમૂત્ર (૧ વીઘા = ૩ પંપ મુજબ)."
        )
    elif "ફોસ્ફરસ" in symptom_choice or "મૂળ" in symptom_choice:
        def_title = "ફોસ્ફરસ (P) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "નબળો મૂળ વિકાસ કે ફૂલ/શિંગ/ખંખર બનવામાં વિલંબ એ ફોસ્ફરસ (P) ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **PSB + સારું કમ્પોસ્ટ / છાણિયું ખાતર:** ફોસ્ફરસની ઉપલબ્ધતા અને મૂળના વિકાસ માટે PSB અને સેન્દ્રિય ખાતર આપો.\n"
            "2. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧ લિટર જીવામૃત (૧ વીઘા = ૩ પંપ = ૪૫ લિટર પાણીમાં કુલ ૩ લિટર)."
        )
    elif "પોટાશ" in symptom_choice or "ભરાવો" in symptom_choice:
        def_title = "પોટાશ (K) ની સંભવિત ઊણપનો ખ્યાલ"
        def_reason = "દાણા/શિંગ/ડોડવા/ફળના ભરાવામાં ઘટાડો કે દાંડી નબળી પડવી એ પોટાશ (K) ની ઘટનો સંકેત હોઈ શકે છે."
        remedies = (
            "1. **શુદ્ધ લાકડાની / વનસ્પતિની રાખ (યોગ્ય માપમાં):** ક્ષારીય/ભારે જમીનમાં વધુ પડતી રાખ ટાળી નિયંત્રિત માત્રામાં વાપરો.\n"
            "2. **પંચગવ્ય / પ્રાકૃતિક બાયો-પોટાશ ટોનિક:** ૧૫ લિટર પંપમાં ૨૫૦–૩૦૦ મિલી પંચગવ્ય (૧ વીઘા = ૩ પંપ મુજબ)."
        )
    else:
        def_title = "N, P, K સંતુલન અને પ્રાથમિક લક્ષણ ખ્યાલ"
        def_reason = "લક્ષણો મુજબ N, P અને K નો સંતુલિત પ્રાકૃતિક અભિગમ રાખવો યોગ્ય રહે છે."
        remedies = (
            "1. **જીવામૃત:** ૧૫ લિટર પંપમાં ૧ લિટર (૧ વીઘા = ૩ પંપમાં કુલ ૩ લિટર).\n"
            "2. **પંચગવ્ય:** ૧૫ લિટર પંપમાં ૨૫૦ મિલી (૧ વીઘા = ૩ પંપમાં કુલ ૭૫૦ મિલી)."
        )
    return (
        f"**પાક:** {crop_name}\n\n"
        f"**આ પાકમાં સામાન્ય રીતે વધુ ધ્યાન રાખવા જેવું તત્વ:** **{top_elem}** — {crop_note}\n\n"
        f"**{def_title}:** {def_reason}\n\n"
        f"**પ્રાકૃતિક ઉપાયો (૧૫ લિટર પંપ અને ૧ વીઘા = ૨૪ ગુંઠા મુજબ):**\n{remedies}\n\n"
        f"*નોંધ: આ લક્ષણો પરથી ઝડપી પ્રાથમિક ખ્યાલ છે; ચોક્કસ માટી પરીક્ષણ માટે કૃષિ કેન્દ્ર/લેબનો સંપર્ક કરવો.*"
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
if 'last_audio_b64' not in st.session_state:
    st.session_state.last_audio_b64 = None
if 'last_audio_lang' not in st.session_state:
    st.session_state.last_audio_lang = None
if 'just_scanned' not in st.session_state:
    st.session_state.just_scanned = False
if 'soil_moisture_result' not in st.session_state:
    st.session_state.soil_moisture_result = None
if 'booster_result' not in st.session_state:
    st.session_state.booster_result = None
if 'npk_result' not in st.session_state:
    st.session_state.npk_result = None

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
manual_loc = st.text_input(ui['manual_loc_ph'], value=st.session_state.live_location, label_visibility="collapsed")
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
        mime_type_preview = "image/jpeg" if first_file.name.lower().endswith(('jpg', 'jpeg')) else "image/png"
        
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
        Inspect ALL provided images carefully. To perform crop/plant disease & remedy analysis, the image MUST clearly show a living/growing crop or plant WITH LEAVES.
        REJECT AND DO NOT ANALYZE (output NO disease diagnosis, NO remedies, NO medicines, and NO [YT_SEARCH:] tag) if the image is ANY of the following:
        1. Bare wood, cut timber/log, tree trunk/stump, or dry leafless stick/twig WITHOUT clear leaves.
        2. Human skin, hand, face, arm, leg, or any part of a human body.
        3. A photo of a mobile/computer screen, UI, screenshot, cartoon, toy, document, or completely non-plant object.

        If REJECTED by the guardrail above:
        Start the response with `[GUARDRAIL_BLOCKED]` on the first line, followed by a clear, firm, polite notice in {target_lang_name} explaining that analysis is NOT provided for bare wood/stumps without leaves, human skin, screens, or unrelated objects, and instruct the user to upload a clear photo of a crop/plant WITH leaves.

        ONLY IF the image clearly shows a crop/plant WITH leaves:
        Analyze ALL provided images together. Determine if it is a 'Farm Crop' or 'Home/Garden Plant'.
        Write the ENTIRE response purely in {target_lang_name} language.

        FORMATTING: Use these EXACT Markdown Headings (###) in {target_lang_name} and clean bullet points:

        ### 1. {rep_h['h1']}:
        (Accurate crop/plant name and exact disease/pest/deficiency; classify Fungal / Bacterial / Viral / Sucking Pest / Chewing Pest / Nutrient Deficiency; describe visible leaf symptoms.)

        ### 2. {rep_h['h2']}:
        (Estimated damage %, early-stage immediate action warning, and PMFBY note if farm crop damage >= 80%.)

        ### 3. {rep_h['h3']} ({st.session_state.live_location}):
        ({weather_details} Explain rain probability, humidity %, and when spraying organic/natural solutions is best or should be avoided.)

        ### 4. {rep_h['h4']}:
        Select ONLY 2 to 3 organic remedies scientifically suited to the identified problem in Section 1.
        Under EACH remedy write:
        - Preparation & 15-liter pump measurement (or 1L bottle for potted/home plants).
        - How & when to spray (filtering, upper/lower leaf coverage, morning/evening timing, spray interval).
        - Total quantity & pump count for 1 Bigha (24 Gundha) using "1 Bigha = 3 pumps of 15 liters = 45 liters water".

        ### 5. {rep_h['h5']}:
        SMART ANTI-REPETITION & CROSS-LINKING RULE (VERY IMPORTANT — DO NOT DUPLICATE SECTION 4):
        - First, examine the leaf/plant photo for any preliminary signs of Nitrogen (N), Phosphorus (P), or Potash (K) deficiency (briefly mention that leaf inspection is a preliminary visual indicator, not a lab soil test).
        - SECOND, compare that NPK need directly against the organic remedies you ALREADY recommended in Section 4:
          * **CASE A — ALREADY COVERED BY SECTION 4:** If any natural spray/remedy already listed in Section 4 (such as Jeevamrut, Panchagavya, cow urine solution, sour buttermilk tonic, etc.) ALSO supplies/fulfills this visible deficiency (e.g., Nitrogen or general nutrition), **DO NOT repeat that remedy or its recipe again!** Instead, clearly reassure the farmer in {target_lang_name}: state that although leaf signs suggest [N/P/K] deficiency, applying the **[exact Section 4 remedy name]** already recommended above will naturally fulfill this deficiency too — so **no separate extra fertilizer or duplicate spray is needed**.
          * **CASE B — NOT COVERED BY SECTION 4:** ONLY if the Section 4 remedies are strictly pest/fungus control (like Neem Oil, Sticky Traps, Agniastra) and do NOT cover the visible NPK deficiency (for example, Phosphorus or Potash deficiency), suggest 1 distinct, non-overlapping natural/organic nutrient remedy (with 15L pump and 1-Bigha = 3 pumps = 45L water measurement) to fill that specific gap.
          * **CASE C — NO CLEAR DEFICIENCY:** If no clear NPK deficiency is seen on the leaves, state clearly that no separate fertilizer is required right now.

        ### 6. {rep_h['h6']}:
        CRITICAL INSTRUCTION FOR SECTION 6 (ACTUAL MARKET CHEMICAL PESTICIDES / FUNGICIDES / INSECTICIDES ONLY — NO NPK FERTILIZERS):
        - Start with a 1-line note: "First prioritize the natural remedies in Section 4; use chemical medicine ONLY as an emergency fallback if the problem is severe and cannot be controlled naturally."
        - Right above the table, clearly state in ONE bold line the shared **Technical Content (એક સરખું ટેકનિકલ કન્ટેન્ટ)** and its formulation (prefer **Liquid / પ્રવાહી ફોર્મ — EC/SC/SL** wherever available for the disease/pest, or exact WP/WDG if standard) plus the **same pack size** being compared (e.g., 100 ml or 250 ml).
        - Then output a Markdown Table with **EXACTLY these 4 columns in this EXACT order**:
          {rep_h['t_cols']}
        - **STRICT RULES FOR THE 3 ROWS OF THE TABLE (MANDATORY):**
          1. Column 1 (`ક્રમ`): `1`, `2`, `3` (strictly sorted from **LOWEST PRICE FIRST** in row 1 → medium price in row 2 → highest price in row 3).
          2. Column 2 (`દવાનું નામ`): MUST be **3 DIFFERENT REAL Indian commercial medicine product/brand names** that all contain the **EXACT SAME Technical Content** stated above (e.g., for Imidacloprid 17.8% SL sucking pests: `વિક્ટર (Victor)`, `મીડિયા (Media)`, `કોન્ફિડોર (Confidor)`; for Azoxystrobin + Tebuconazole / Carbendazim + Mancozeb fungus: real distinct product names like `સાફ (Saaf)`, `સિક્સર (Sixer)`, `કમ્પેનિયન (Companion)` — ALWAYS choose the exact right molecule and 3 real Indian commercial medicine names for the detected disease!). **NEVER** write generic words like "Generic Brand", "Local Medicine", "Liquid", or repeat the company name in Column 2.
          3. Column 3 (`કંપનીનું નામ`): **3 DIFFERENT real agrochemical companies** matching each medicine name in Column 2 (e.g., `Insecticides India`, `Dhanuka`, `Bayer`).
          4. Column 4 (`અંદાજિત બજાર ભાવ (₹)`): Realistic approximate Indian agro-store price in ₹ for the **exact same pack size** (e.g., `₹180 (100 ml)`, `₹230 (100 ml)`, `₹310 (100 ml)`), strictly increasing from Row 1 to Row 3.
        - Immediately below the table, write ONLY 2 short, clear bullet points:
          1. **ખેડૂતની સીધી બચત (₹):** Explicitly show how many rupees the farmer saves by choosing Medicine #1 (lowest price) instead of Medicine #3 (highest price) since all 3 have the exact same technical content.
          2. **દુકાનેથી કેટલી દવા લાવવી (માપ):** Exact ml (or grams) per 15-liter pump AND exact total ml (or grams) needed for 1 Bigha (3 pumps = 45 liters water).

        ### 7. {rep_h['h7']}:
        (State clearly for farm crops: "1 Bigha = 24 Gundha, 3 pumps of 15 liters = 45 liters water", plus mask, gloves, wind direction, and washing hands.)

        STRICT YOUTUBE TUTORIAL RULE (MUST FOLLOW ON THE VERY LAST LINE ONLY WHEN NOT BLOCKED):
        For EVERY SINGLE organic/natural remedy recommended in Section 4 (ONLY those exact 2 to 3 remedies), generate ONE exact "how to make" YouTube search query in {target_lang_name} language separated by `|`.
        Format: [YT_SEARCH: <Exact Remedy 1 from Section 4> {how_to_make_phrase} | <Exact Remedy 2 from Section 4> {how_to_make_phrase}]
        Put this tag on the very last line ONLY.
        """

        contents_parts = [{"type": "text", "text": smart_prompt}]
        for file in uploaded_files:
            b64_img = base64.b64encode(file.getvalue()).decode('utf-8')
            m_type = "image/jpeg" if file.name.lower().endswith(('jpg', 'jpeg')) else "image/png"
            contents_parts.append({
                "type": "image_url",
                "image_url": {"url": f"data:{m_type};base64,{b64_img}"}
            })

        data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": contents_parts}],
            "max_tokens": 3800,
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
                st.session_state.last_audio_b64 = None
                st.session_state.last_audio_lang = None
                st.session_state.just_scanned = True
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
        whatsapp_msg = f"🛡️ {ui['school_name']} ({st.session_state.live_location})\n\n{clean_text_for_sharing}\n\n{ui['venue']}"

        if voice_enabled:
            if st.session_state.last_audio_b64 is None or st.session_state.last_audio_lang != target_lang_code:
                audio_clean_text = re.sub(r'[#*_`~\[\]<>|•▶🛡️📸🌱🧪⚡📍💬📺💦▶️]+', ' ', clean_text_for_sharing)
                audio_clean_text = re.sub(r'-{2,}', ' ', audio_clean_text)
                audio_clean_text = re.sub(r'\s+', ' ', audio_clean_text).strip()
                greeting = tts_greeting_map.get(target_lang_code, tts_greeting_map["en"])
                try:
                    tts = gTTS(text=f"{greeting} {audio_clean_text[:2800]}", lang=target_lang_code)
                    fp = io.BytesIO()
                    tts.write_to_fp(fp)
                    fp.seek(0)
                    st.session_state.last_audio_b64 = base64.b64encode(fp.read()).decode()
                    st.session_state.last_audio_lang = target_lang_code
                except Exception:
                    st.session_state.last_audio_b64 = None

            if st.session_state.last_audio_b64:
                autoplay_attr = "autoplay" if st.session_state.just_scanned else ""
                st.markdown(
                    f'''<audio {autoplay_attr} controls><source src="data:audio/mp3;base64,{st.session_state.last_audio_b64}" type="audio/mp3"></audio>''',
                    unsafe_allow_html=True
                )

        st.markdown(text_response)

        yt_context_map = {
            "gu": "પ્રાકૃતિક ખેતી",
            "hi": "प्राकृतिक खेती",
            "en": "natural farming",
            "mr": "नैसर्गिक शेती",
            "bn": "প্রাকৃতিক কৃষি",
            "te": "సహజ వ్యవసాయం",
            "ta": "இயற்கை விவசாயம்",
            "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ",
            "or": "ପ୍ରାକୃତିକ କୃଷି",
            "ml": "പ്രകൃതി കൃഷി",
            "pa": "ਕੁਦਰਤੀ ਖੇਤੀ"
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
        st.markdown(f"""
        <div class="soil-prompt-box">
            <div style="font-weight: 800; color: #1b5e20; font-size: 17px; margin-bottom: 6px;">
                {ui['soil_q_title']}
            </div>
            <div style="font-size: 14px; color: #37474f; line-height: 1.5;">
                {ui['soil_q_desc']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander(ui['soil_exp']):
            sat_val = weather_pack.get("sat_soil_pct")
            if sat_val is not None:
                st.info(f"🛰️ ~{sat_val}%")

            post_soil_photo = st.file_uploader(ui['soil_up'], type=["jpg", "jpeg", "png"], key="post_report_soil_photo")
            if post_soil_photo is not None:
                st.image(post_soil_photo, use_container_width=True)

            if st.button(ui['soil_btn'], key="btn_check_soil"):
                with st.spinner(ui['scan_msg']):
                    soil_prompt = f"""
                    You are an Expert Agriculture Scientist. Write strictly in {target_lang_name}.
                    Location: {st.session_state.live_location}
                    Weather summary: {weather_pack.get("summary", "N/A")}
                    Satellite surface soil moisture estimate (0-1 cm): {sat_val if sat_val is not None else "N/A"}%
                    Soil photo attached: {"Yes" if post_soil_photo is not None else "No"}

                    Explain estimated soil moisture (noting ~75-88% estimated accuracy when combining satellite + soil photo) and practical spray/irrigation timing advice.
                    """
                    soil_parts = [{"type": "text", "text": soil_prompt}]
                    if post_soil_photo is not None:
                        s_b64 = base64.b64encode(post_soil_photo.getvalue()).decode("utf-8")
                        s_mime = "image/jpeg" if post_soil_photo.name.lower().endswith(("jpg", "jpeg")) else "image/png"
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
                            st.error("⚠️ API Error")
                    except Exception as e:
                        st.error(f"⚠️ Error: {e}")

            if st.session_state.soil_moisture_result:
                st.markdown("---")
                st.markdown(st.session_state.soil_moisture_result)

        st.markdown("</div>", unsafe_allow_html=True)
        if st.session_state.just_scanned:
            st.balloons()
            st.session_state.just_scanned = False

# --- 🧪 લક્ષણો અને પાક મુજબ NPK (નાઈટ્રોજન, ફોસ્ફરસ, પોટાશ) ખ્યાલ — ZERO Paid API Cost ---
st.markdown("<div class='npk-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='npk-title'>{ui['npk_title']}</div>", unsafe_allow_html=True)
st.caption(ui['npk_sub'])

crop_options_npk = list(CROP_NPK_PRIORITY_BY_LANG.get(target_lang_code, CROP_NPK_PRIORITY_BY_LANG["en"]).keys())
symptom_options_map = {
    "gu": [
        "જૂના પાંદડામાં પીળાશ / વૃદ્ધિ ધીમી (નાઈટ્રોજન ઘટ સંકેત)",
        "મૂળ/વૃદ્ધિ નબળી / ફૂલ-ખંખર-શિંગ બનવામાં વિલંબ (ફોસ્ફરસ ઘટ સંકેત)",
        "દાંડી નબળી / દાણા-શિંગ-ફળના ભરાવામાં ઘટાડો (પોટાશ ઘટ સંકેત)",
        "સામાન્ય / મિશ્ર લક્ષણો"
    ],
    "hi": [
        "पुरानी पत्तियों में पीलापन / धीमी बढ़वार (नाइट्रोजन कमी संकेत)",
        "कमजोर जड़ / फूल-फली बनने में देरी (फॉस्फोरस कमी संकेत)",
        "कमजोर डंठल / दाना या फली भराव में कमी (पोटाश कमी संकेत)",
        "सामान्य / मिश्रित लक्षण"
    ],
    "en": [
        "Older leaf yellowing / slow growth (Nitrogen deficiency sign)",
        "Weak root / delayed flowering or pod set (Phosphorus deficiency sign)",
        "Weak stem / reduced grain or pod filling (Potash deficiency sign)",
        "General / mixed symptoms"
    ]
}
symptom_options_npk = symptom_options_map.get(target_lang_code, symptom_options_map["en"])

npk_col1, npk_col2 = st.columns(2)
with npk_col1:
    npk_crop = st.selectbox(ui['npk_crop_lbl'], crop_options_npk, key=f"npk_crop_{target_lang_code}")
with npk_col2:
    npk_symptom = st.selectbox(ui['npk_sym_lbl'], symptom_options_npk, key=f"npk_sym_{target_lang_code}")

if st.button(ui['npk_btn'], key="btn_analyze_npk"):
    st.session_state.npk_result = build_symptom_npk_advice(npk_crop, npk_symptom, target_lang_code)

if st.session_state.npk_result:
    st.markdown(f"<div class='npk-box'>{markdown_to_simple_html(st.session_state.npk_result)}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# --- 🚀 Extra-Ordinary વિકલ્પ: રોગ પ્રતિકારક શક્તિવર્ધક અને ઉત્પાદન બૂસ્ટર ---
st.markdown("<div class='booster-card'>", unsafe_allow_html=True)
st.markdown(f"<div class='booster-title'>{ui['booster_title']}</div>", unsafe_allow_html=True)
st.caption(ui['booster_sub'])

booster_crops_map = {
    "gu": [
        "મગફળી (Groundnut)",
        "કઠોળ — તુવેર / મગ / અડદ / ચણા (Pulses)",
        "ઘઉં (Wheat)",
        "કપાસ (Cotton)",
        "ડાંગર (Paddy)",
        "મકાઈ (Maize)",
        "બાજરી (Millet)",
        "સોયાબીન (Soybean)",
        "એરંડા (Castor)",
        "શાકભાજી — ટામેટા / મરચાં / રીંગણ / ભીંડા / દૂધી-કારેલા"
    ],
    "hi": [
        "मूंगफली (Groundnut)",
        "दलहन — तुअर / मूंग / उड़द / चना (Pulses)",
        "गेहूं (Wheat)",
        "कपास (Cotton)",
        "धान (Paddy)",
        "मक्का (Maize)",
        "बाजरा (Millet)",
        "सोयाबीन (Soybean)",
        "अरंडी (Castor)",
        "सब्जियां — टमाटर / मिर्च / बैंगन / भिंडी / लौकी-करेला"
    ],
    "en": [
        "Groundnut",
        "Pulses — Pigeon Pea / Mung / Urad / Gram",
        "Wheat",
        "Cotton",
        "Paddy",
        "Maize",
        "Millet",
        "Soybean",
        "Castor",
        "Vegetables — Tomato / Chilli / Brinjal / Okra / Gourd"
    ]
}
booster_ages_map = {
    "gu": ["૧૫–૨૦ દિવસનો પાક", "૨૫–૩૦ દિવસનો પાક", "૩૫–૪૫ દિવસનો પાક", "૫૦–૬૫+ દિવસનો પાક", "ચોક્કસ દિવસ જાતે લખવા છે"],
    "hi": ["15–20 दिन की फसल", "25–30 दिन की फसल", "35–45 दिन की फसल", "50–65+ दिन की फसल", "सटीक दिन स्वयं लिखें"],
    "en": ["15–20 days crop", "25–30 days crop", "35–45 days crop", "50–65+ days crop", "Enter exact days"]
}
booster_goals_map = {
    "gu": [
        "રોગ પ્રતિકારક શક્તિ + ફૂલ/ખંખર/શિંગ ખરતું અટકાવવું",
        "દાણા/કંટી/ડોડવા/શિંગનો ભરાવો અને ઉત્પાદન વૃદ્ધિ",
        "નબળા પાકની ઝડપી રિકવરી અને જમીન જીવંતતા"
    ],
    "hi": [
        "रोग प्रतिरोधक क्षमता + फूल/खंखर/फली झड़ना रोकना",
        "दाना/भुट्टा/फली भराव और उत्पादन वृद्धि",
        "कमजोर फसल की त्वरित रिकवरी और मिट्टी जीवंतता"
    ],
    "en": [
        "Immunity + prevent flower/bud/pod drop",
        "Grain/cob/pod filling and yield improvement",
        "Weak crop recovery and soil vitality"
    ]
}

col_b1, col_b2 = st.columns(2)
with col_b1:
    booster_crop = st.selectbox(ui['booster_crop_lbl'], booster_crops_map.get(target_lang_code, booster_crops_map["en"]), key=f"b_crop_{target_lang_code}")
with col_b2:
    age_list = booster_ages_map.get(target_lang_code, booster_ages_map["en"])
    crop_age_choice = st.selectbox(ui['booster_age_lbl'], age_list, key=f"b_age_{target_lang_code}")

custom_days = ""
if crop_age_choice == age_list[-1]:
    custom_days_num = st.number_input("Days:", min_value=1, max_value=365, value=25, step=1, key="booster_custom_days")
    custom_days = f"{custom_days_num} days"

effective_crop_age = custom_days if custom_days else crop_age_choice

booster_goal = st.selectbox(ui['booster_goal_lbl'], booster_goals_map.get(target_lang_code, booster_goals_map["en"]), key=f"b_goal_{target_lang_code}")

booster_photo = st.file_uploader(ui['booster_photo_lbl'], type=["jpg", "jpeg", "png"], key="booster_photo_uploader")
if booster_photo is not None:
    st.image(booster_photo, use_container_width=True)

if st.button(ui['booster_btn'], key="btn_generate_booster"):
    with st.spinner(ui['scan_msg']):
        b_weather = resolve_coords_and_weather(
            st.session_state.live_location,
            st.session_state.live_lat,
            st.session_state.live_lon
        )
        booster_prompt = f"""
        You are an Expert Natural Farming & Crop Physiology Scientist presenting at a District-Level Science Fair (Kathlal).
        Write the ENTIRE response purely in {target_lang_name} language.
        STRICT RULE: Recommend ONLY 2 to 3 NATURAL / ORGANIC remedies (NO chemical fertilizers or chemical pesticides).

        - Crop: {booster_crop}
        - Crop Age: {effective_crop_age}
        - Goal: {booster_goal}
        - Location & Weather: {st.session_state.live_location} | {b_weather.get("summary", "N/A")}

        Include clearly:
        1. Growth stage needs for the selected crop and age ({effective_crop_age}).
        2. ONLY 2 to 3 natural booster remedies with exact 15-liter pump and 1-Bigha (24 Gundha = 3 pumps = 45L water) measurements and application method.
        3. Weather/humidity/rain timing for spraying.
        4. Estimated potential benefit (~20–50%+ under favorable conditions, not a guaranteed number).
        5. Livestock and fodder safety note after application.
        """
        b_parts = [{"type": "text", "text": booster_prompt}]
        if booster_photo is not None:
            bp_b64 = base64.b64encode(booster_photo.getvalue()).decode("utf-8")
            bp_mime = "image/jpeg" if booster_photo.name.lower().endswith(("jpg", "jpeg")) else "image/png"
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
                st.error("⚠️ API Error")
        except Exception as e:
            st.error(f"⚠️ Error: {e}")

if st.session_state.booster_result:
    st.markdown("---")
    st.markdown(st.session_state.booster_result)

st.markdown("</div>", unsafe_allow_html=True)
