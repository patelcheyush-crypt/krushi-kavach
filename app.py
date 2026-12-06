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

# 🌟 ભાષા પસંદગી 🌟
languages = {
    "ગુજરાતી (Gujarati)": "gu", "हिंदी (Hindi)": "hi", "English": "en",
    "मराठी (Marathi)": "mr", "বাংলা (Bengali)": "bn", "తెలుగు (Telugu)": "te",
    "தமிழ் (Tamil)": "ta", "ಕನ್ನಡ (Kannada)": "kn", "ଓଡ଼ିଆ (Odia)": "or",
    "മലയാളം (Malayalam)": "ml", "ਪੰਜਾਬੀ (Punjabi)": "pa"
}
selected_lang = st.selectbox("Select Language / भाषा चुनें / ભાષા પસંદ કરો:", list(languages.keys()), label_visibility="collapsed")
target_lang_code = languages[selected_lang]
target_lang_name = selected_lang.split(' ')[0]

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
    "bn": "নমস্কার কৃষক বন্ধু। আপনার রিপোর্ট নিচে দেওয়া হলো।",
    "te": "నమస్కారం రైతు మిత్రమా. మీ నివేదిక ఇలా ఉంది.",
    "ta": "வணக்கம் விவசாய நண்பரே. உங்கள் அறிக்கை இதோ.",
    "kn": "ನಮಸ್ಕಾರ ರೈತ ಮಿತ್ರರೇ. ನಿಮ್ಮ ವರದಿ ಹೀಗಿದೆ.",
    "or": "ନମସ୍କାର କୃଷକ ବନ୍ଧୁ। ଆପଣଙ୍କ ରିପୋର୍ଟ ନିମ୍ନରେ ଅଛି।",
    "ml": "നമസ്കാരം കർഷക സുഹൃത്തേ. നിങ്ങളുടെ റിപ്പോർട്ട് ഇതാണ്.",
    "pa": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਕਿਸਾਨ ਵੀਰੋ। ਤੁਹਾਡੀ ਰਿਪੋਰਟ ਇਸ ਤਰ੍ਹਾਂ ਹੈ।"
}

ui_dict = {
    "gu": {
        "app_title": "🛡️ AI કૃષિ કવચ",
        "app_sub": "પ્રાકૃતિકની પહેલથી પાક, પ્રકૃતિ અને પૈસાનો રક્ષક",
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
        "app_title": "🛡️ AI कृषि कवच",
        "app_sub": "प्राकृतिक पहल से फसल, प्रकृति और पैसे का रक्षक",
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
        "app_title": "🛡️ AI Krushi Kavach",
        "app_sub": "Protector of Crop, Nature and Money through Natural Initiative",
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

# --- App Header ---
st.markdown(f"""
<div class="app-header">
    <h1>{ui['app_title']}</h1>
    <p>{ui['app_sub']}</p>
</div>
""", unsafe_allow_html=True)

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
                "1. **Jeevam
