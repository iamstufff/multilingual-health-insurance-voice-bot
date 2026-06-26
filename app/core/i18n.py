"""Localized strings for the five required languages.

Languages: en (English), hi (Hindi), mr (Marathi), ta (Tamil), kn (Kannada).

Every conversational prompt and every part of the recommendation explanation has a
native-script translation here. The recommendation sentence is composed from parts
(template + reason + plan name + benefit) so the deterministic rule engine never has
to generate free text.
"""

SUPPORTED = ["en", "hi", "mr", "ta", "kn"]

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ta": "Tamil",
    "kn": "Kannada",
}

STRINGS = {
    "en": {
        "greeting": "Hello! Welcome to SecureHealth Insurance. I am your virtual assistant and I will help you find the right health insurance plan.",
        "ask_name": "May I know your name, please?",
        "ask_age": "Thank you. What is your age?",
        "ask_family": "How many family members would you like to cover, including yourself?",
        "ask_conditions": "Does anyone to be covered have any existing medical condition, such as diabetes or high blood pressure? If not, please say no.",
        "ask_budget": "What is your approximate monthly budget for the premium, in rupees?",
        "reprompt": "Sorry, I did not catch that. Could you please say it again?",
        "closing": "Thank you for calling SecureHealth Insurance. Your details and recommendation have been saved, and an agent may follow up. Have a great day!",
        "rec_template": "Based on your details — {reasons} — I recommend our {plan}, which offers {cover} of coverage at about {premium}. {benefit}",
        "reasons": {
            "senior": "you are a senior citizen",
            "conditions": "you have a pre-existing condition",
            "family": "you want to cover several family members",
            "budget": "you prefer comprehensive coverage",
            "basic": "your needs are well met by a basic plan",
        },
        "plans": {
            "essential": "Essential Individual Plan",
            "family_floater": "Family Floater Plan",
            "comprehensive": "Comprehensive Health Plan",
            "senior": "Senior Citizen Health Plan",
        },
        "benefits": {
            "essential": "It covers hospitalization and day-care treatment at an affordable premium.",
            "family_floater": "It covers your whole family under a single shared sum insured, which is more economical than separate policies.",
            "comprehensive": "It covers pre-existing conditions and critical illness, with a high sum insured for complete peace of mind.",
            "senior": "It is designed for senior citizens, with cover for age-related ailments and shorter waiting periods.",
        },
    },
    "hi": {
        "greeting": "नमस्ते! सिक्योरहेल्थ इंश्योरेंस में आपका स्वागत है। मैं आपकी वर्चुअल सहायक हूँ और सही स्वास्थ्य बीमा योजना चुनने में आपकी मदद करूँगी।",
        "ask_name": "कृपया मुझे अपना नाम बताइए।",
        "ask_age": "धन्यवाद। आपकी उम्र क्या है?",
        "ask_family": "आप अपने सहित कितने परिवार के सदस्यों का बीमा कराना चाहते हैं?",
        "ask_conditions": "क्या बीमा कराने वाले किसी व्यक्ति को पहले से कोई बीमारी है, जैसे मधुमेह या उच्च रक्तचाप? यदि नहीं, तो कृपया 'नहीं' कहें।",
        "ask_budget": "प्रीमियम के लिए आपका अनुमानित मासिक बजट कितना है, रुपयों में?",
        "reprompt": "माफ़ कीजिए, मैं समझ नहीं पाई। कृपया दोबारा कहिए।",
        "closing": "सिक्योरहेल्थ इंश्योरेंस को कॉल करने के लिए धन्यवाद। आपकी जानकारी और सुझाव सहेज लिया गया है, और हमारा एजेंट आपसे संपर्क कर सकता है। आपका दिन शुभ हो!",
        "rec_template": "आपकी जानकारी के आधार पर — {reasons} — मैं आपको हमारी {plan} की सलाह देती हूँ, जो लगभग {premium} में {cover} का कवर देती है। {benefit}",
        "reasons": {
            "senior": "आप वरिष्ठ नागरिक हैं",
            "conditions": "आपको पहले से एक बीमारी है",
            "family": "आप कई परिवार के सदस्यों का बीमा चाहते हैं",
            "budget": "आप व्यापक कवरेज पसंद करते हैं",
            "basic": "आपकी ज़रूरतें एक बेसिक योजना से पूरी हो जाती हैं",
        },
        "plans": {
            "essential": "एसेंशियल इंडिविजुअल योजना",
            "family_floater": "फैमिली फ्लोटर योजना",
            "comprehensive": "कॉम्प्रिहेन्सिव हेल्थ योजना",
            "senior": "सीनियर सिटीजन हेल्थ योजना",
        },
        "benefits": {
            "essential": "यह किफायती प्रीमियम पर अस्पताल में भर्ती और डे-केयर इलाज को कवर करती है।",
            "family_floater": "यह आपके पूरे परिवार को एक साझा बीमा राशि में कवर करती है, जो अलग-अलग पॉलिसी से अधिक किफायती है।",
            "comprehensive": "यह पहले से मौजूद बीमारियों और गंभीर बीमारी को कवर करती है, और पूरी निश्चिंतता के लिए उच्च बीमा राशि देती है।",
            "senior": "यह वरिष्ठ नागरिकों के लिए बनाई गई है, जिसमें उम्र संबंधी बीमारियों का कवर और कम प्रतीक्षा अवधि है।",
        },
    },
    "mr": {
        "greeting": "नमस्कार! सिक्युअरहेल्थ इन्शुरन्समध्ये आपले स्वागत आहे. मी आपली व्हर्च्युअल सहाय्यक आहे आणि योग्य आरोग्य विमा योजना निवडण्यात मदत करेन.",
        "ask_name": "कृपया आपले नाव सांगा.",
        "ask_age": "धन्यवाद. आपले वय किती आहे?",
        "ask_family": "तुम्हाला स्वतःसह किती कुटुंब सदस्यांचा विमा काढायचा आहे?",
        "ask_conditions": "विमा काढणाऱ्या कोणाला आधीपासून काही आजार आहे का, जसे की मधुमेह किंवा उच्च रक्तदाब? नसल्यास, कृपया 'नाही' म्हणा.",
        "ask_budget": "प्रीमियमसाठी तुमचे अंदाजे मासिक बजेट किती आहे, रुपयांमध्ये?",
        "reprompt": "माफ करा, मला समजले नाही. कृपया पुन्हा सांगा.",
        "closing": "सिक्युअरहेल्थ इन्शुरन्सला कॉल केल्याबद्दल धन्यवाद. तुमची माहिती आणि शिफारस जतन केली आहे, आणि आमचा एजंट तुमच्याशी संपर्क करू शकतो. तुमचा दिवस चांगला जावो!",
        "rec_template": "तुमच्या माहितीच्या आधारे — {reasons} — मी तुम्हाला आमची {plan} सुचवते, जी सुमारे {premium} मध्ये {cover} चे संरक्षण देते. {benefit}",
        "reasons": {
            "senior": "तुम्ही ज्येष्ठ नागरिक आहात",
            "conditions": "तुम्हाला आधीपासून एक आजार आहे",
            "family": "तुम्हाला अनेक कुटुंब सदस्यांचा विमा हवा आहे",
            "budget": "तुम्ही सर्वसमावेशक संरक्षण पसंत करता",
            "basic": "तुमच्या गरजा बेसिक योजनेतून पूर्ण होतात",
        },
        "plans": {
            "essential": "एसेंशियल इंडिव्हिज्युअल योजना",
            "family_floater": "फॅमिली फ्लोटर योजना",
            "comprehensive": "कॉम्प्रिहेन्सिव्ह हेल्थ योजना",
            "senior": "सीनियर सिटिझन हेल्थ योजना",
        },
        "benefits": {
            "essential": "ती परवडणाऱ्या प्रीमियममध्ये रुग्णालयात दाखल होणे आणि डे-केअर उपचार कव्हर करते.",
            "family_floater": "ती तुमच्या संपूर्ण कुटुंबाला एका सामायिक विमा रकमेत कव्हर करते, जे वेगवेगळ्या पॉलिसींपेक्षा किफायतशीर आहे.",
            "comprehensive": "ती आधीपासूनचे आजार आणि गंभीर आजार कव्हर करते, आणि पूर्ण निश्चिंततेसाठी मोठी विमा रक्कम देते.",
            "senior": "ती ज्येष्ठ नागरिकांसाठी बनवली आहे, ज्यात वयाशी संबंधित आजारांचे कव्हर आणि कमी प्रतीक्षा कालावधी आहे.",
        },
    },
    "ta": {
        "greeting": "வணக்கம்! சிக்யூர்ஹெல்த் இன்சூரன்ஸுக்கு வரவேற்கிறோம். நான் உங்கள் மெய்நிகர் உதவியாளர், சரியான சுகாதார காப்பீட்டுத் திட்டத்தைத் தேர்ந்தெடுக்க உதவுவேன்.",
        "ask_name": "தயவுசெய்து உங்கள் பெயரைச் சொல்லுங்கள்.",
        "ask_age": "நன்றி. உங்கள் வயது என்ன?",
        "ask_family": "உங்களை உள்பட எத்தனை குடும்ப உறுப்பினர்களுக்கு காப்பீடு வேண்டும்?",
        "ask_conditions": "காப்பீடு செய்யப்படுபவர்களில் யாருக்காவது நீரிழிவு அல்லது உயர் இரத்த அழுத்தம் போன்ற முன்பே இருக்கும் நோய் உள்ளதா? இல்லை என்றால், 'இல்லை' என்று சொல்லுங்கள்.",
        "ask_budget": "பிரீமியத்திற்கு உங்கள் தோராயமான மாதாந்திர பட்ஜெட் எவ்வளவு, ரூபாயில்?",
        "reprompt": "மன்னிக்கவும், எனக்குப் புரியவில்லை. தயவுசெய்து மீண்டும் சொல்லுங்கள்.",
        "closing": "சிக்யூர்ஹெல்த் இன்சூரன்ஸை அழைத்ததற்கு நன்றி. உங்கள் விவரங்களும் பரிந்துரையும் சேமிக்கப்பட்டுள்ளன, எங்கள் முகவர் உங்களைத் தொடர்பு கொள்ளலாம். இனிய நாள்!",
        "rec_template": "உங்கள் விவரங்களின் அடிப்படையில் — {reasons} — நான் எங்கள் {plan}-ஐ பரிந்துரைக்கிறேன், இது சுமார் {premium}-க்கு {cover} காப்பீடு வழங்குகிறது. {benefit}",
        "reasons": {
            "senior": "நீங்கள் மூத்த குடிமகன்",
            "conditions": "உங்களுக்கு முன்பே ஒரு நோய் உள்ளது",
            "family": "பல குடும்ப உறுப்பினர்களுக்கு காப்பீடு வேண்டும்",
            "budget": "நீங்கள் முழுமையான காப்பீட்டை விரும்புகிறீர்கள்",
            "basic": "உங்கள் தேவைகள் ஒரு அடிப்படை திட்டத்தில் பூர்த்தியாகின்றன",
        },
        "plans": {
            "essential": "எசென்ஷியல் இன்டிவிஜுவல் திட்டம்",
            "family_floater": "ஃபேமிலி ஃப்ளோட்டர் திட்டம்",
            "comprehensive": "காம்ப்ரிஹென்சிவ் ஹெல்த் திட்டம்",
            "senior": "சீனியர் சிட்டிசன் ஹெல்த் திட்டம்",
        },
        "benefits": {
            "essential": "இது மலிவான பிரீமியத்தில் மருத்துவமனை சேர்க்கை மற்றும் டே-கேர் சிகிச்சையை உள்ளடக்கியது.",
            "family_floater": "இது உங்கள் முழு குடும்பத்தையும் ஒரே பகிர்வு காப்பீட்டுத் தொகையில் உள்ளடக்குகிறது, இது தனித்தனி பாலிசிகளை விட சிக்கனமானது.",
            "comprehensive": "இது முன்பே இருக்கும் நோய்கள் மற்றும் கடுமையான நோய்களை உள்ளடக்கி, முழு மன அமைதிக்காக அதிக காப்பீட்டுத் தொகையை வழங்குகிறது.",
            "senior": "இது மூத்த குடிமக்களுக்காக வடிவமைக்கப்பட்டது, வயது தொடர்பான நோய்களுக்கான காப்பீடு மற்றும் குறைந்த காத்திருப்பு காலத்துடன்.",
        },
    },
    "kn": {
        "greeting": "ನಮಸ್ಕಾರ! ಸಿಕ್ಯೂರ್‌ಹೆಲ್ತ್ ಇನ್ಶುರೆನ್ಸ್‌ಗೆ ಸ್ವಾಗತ. ನಾನು ನಿಮ್ಮ ವರ್ಚುವಲ್ ಸಹಾಯಕಿ, ಸರಿಯಾದ ಆರೋಗ್ಯ ವಿಮಾ ಯೋಜನೆಯನ್ನು ಆಯ್ಕೆ ಮಾಡಲು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ.",
        "ask_name": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಹೆಸರನ್ನು ತಿಳಿಸಿ.",
        "ask_age": "ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ವಯಸ್ಸು ಎಷ್ಟು?",
        "ask_family": "ನಿಮ್ಮನ್ನು ಒಳಗೊಂಡು ಎಷ್ಟು ಕುಟುಂಬ ಸದಸ್ಯರಿಗೆ ವಿಮೆ ಬೇಕು?",
        "ask_conditions": "ವಿಮೆ ಮಾಡಿಸುವವರಲ್ಲಿ ಯಾರಿಗಾದರೂ ಮಧುಮೇಹ ಅಥವಾ ಅಧಿಕ ರಕ್ತದೊತ್ತಡದಂತಹ ಮೊದಲೇ ಇರುವ ಕಾಯಿಲೆ ಇದೆಯೇ? ಇಲ್ಲದಿದ್ದರೆ 'ಇಲ್ಲ' ಎಂದು ಹೇಳಿ.",
        "ask_budget": "ಪ್ರೀಮಿಯಂಗಾಗಿ ನಿಮ್ಮ ಅಂದಾಜು ಮಾಸಿಕ ಬಜೆಟ್ ಎಷ್ಟು, ರೂಪಾಯಿಗಳಲ್ಲಿ?",
        "reprompt": "ಕ್ಷಮಿಸಿ, ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ.",
        "closing": "ಸಿಕ್ಯೂರ್‌ಹೆಲ್ತ್ ಇನ್ಶುರೆನ್ಸ್‌ಗೆ ಕರೆ ಮಾಡಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ವಿವರಗಳು ಮತ್ತು ಶಿಫಾರಸು ಉಳಿಸಲಾಗಿದೆ, ನಮ್ಮ ಏಜೆಂಟ್ ನಿಮ್ಮನ್ನು ಸಂಪರ್ಕಿಸಬಹುದು. ಶುಭ ದಿನ!",
        "rec_template": "ನಿಮ್ಮ ವಿವರಗಳ ಆಧಾರದ ಮೇಲೆ — {reasons} — ನಾನು ನಮ್ಮ {plan} ಅನ್ನು ಶಿಫಾರಸು ಮಾಡುತ್ತೇನೆ, ಇದು ಸುಮಾರು {premium}ಗೆ {cover} ರಕ್ಷಣೆ ನೀಡುತ್ತದೆ. {benefit}",
        "reasons": {
            "senior": "ನೀವು ಹಿರಿಯ ನಾಗರಿಕರು",
            "conditions": "ನಿಮಗೆ ಮೊದಲೇ ಒಂದು ಕಾಯಿಲೆ ಇದೆ",
            "family": "ನಿಮಗೆ ಹಲವು ಕುಟುಂಬ ಸದಸ್ಯರಿಗೆ ವಿಮೆ ಬೇಕು",
            "budget": "ನೀವು ಸಮಗ್ರ ರಕ್ಷಣೆಯನ್ನು ಬಯಸುತ್ತೀರಿ",
            "basic": "ನಿಮ್ಮ ಅಗತ್ಯಗಳು ಮೂಲ ಯೋಜನೆಯಿಂದ ಪೂರೈಸಲ್ಪಡುತ್ತವೆ",
        },
        "plans": {
            "essential": "ಎಸೆನ್ಶಿಯಲ್ ಇಂಡಿವಿಜುವಲ್ ಯೋಜನೆ",
            "family_floater": "ಫ್ಯಾಮಿಲಿ ಫ್ಲೋಟರ್ ಯೋಜನೆ",
            "comprehensive": "ಕಾಂಪ್ರಿಹೆನ್ಸಿವ್ ಹೆಲ್ತ್ ಯೋಜನೆ",
            "senior": "ಸೀನಿಯರ್ ಸಿಟಿಜನ್ ಹೆಲ್ತ್ ಯೋಜನೆ",
        },
        "benefits": {
            "essential": "ಇದು ಕೈಗೆಟುಕುವ ಪ್ರೀಮಿಯಂನಲ್ಲಿ ಆಸ್ಪತ್ರೆ ದಾಖಲಾತಿ ಮತ್ತು ಡೇ-ಕೇರ್ ಚಿಕಿತ್ಸೆಯನ್ನು ಒಳಗೊಂಡಿದೆ.",
            "family_floater": "ಇದು ನಿಮ್ಮ ಇಡೀ ಕುಟುಂಬವನ್ನು ಒಂದೇ ಹಂಚಿಕೆ ವಿಮಾ ಮೊತ್ತದಲ್ಲಿ ಒಳಗೊಳ್ಳುತ್ತದೆ, ಇದು ಪ್ರತ್ಯೇಕ ಪಾಲಿಸಿಗಳಿಗಿಂತ ಮಿತವ್ಯಯಕಾರಿ.",
            "comprehensive": "ಇದು ಮೊದಲೇ ಇರುವ ಕಾಯಿಲೆಗಳು ಮತ್ತು ಗಂಭೀರ ಕಾಯಿಲೆಗಳನ್ನು ಒಳಗೊಂಡು, ಸಂಪೂರ್ಣ ನೆಮ್ಮದಿಗಾಗಿ ಹೆಚ್ಚಿನ ವಿಮಾ ಮೊತ್ತವನ್ನು ನೀಡುತ್ತದೆ.",
            "senior": "ಇದು ಹಿರಿಯ ನಾಗರಿಕರಿಗಾಗಿ ವಿನ್ಯಾಸಗೊಳಿಸಲಾಗಿದೆ, ವಯಸ್ಸಿಗೆ ಸಂಬಂಧಿಸಿದ ಕಾಯಿಲೆಗಳ ರಕ್ಷಣೆ ಮತ್ತು ಕಡಿಮೆ ಕಾಯುವ ಅವಧಿಯೊಂದಿಗೆ.",
        },
    },
}


def t(lang: str, key: str) -> str:
    """Return a simple localized string, falling back to English then the key."""
    lang = lang if lang in STRINGS else "en"
    return STRINGS[lang].get(key) or STRINGS["en"].get(key) or key


def render_recommendation(lang: str, rec: dict) -> str:
    """Compose the localized recommendation sentence from rule-engine output.

    `rec` is produced by core.recommend.recommend() and contains:
      plan_key, cover, premium, reason_keys (list[str]).
    """
    lang = lang if lang in STRINGS else "en"
    s = STRINGS[lang]
    reasons = ", ".join(s["reasons"].get(k, "") for k in rec["reason_keys"]).strip(", ")
    return s["rec_template"].format(
        reasons=reasons,
        plan=s["plans"][rec["plan_key"]],
        cover=rec["cover"],
        premium=rec["premium"],
        benefit=s["benefits"][rec["plan_key"]],
    )
