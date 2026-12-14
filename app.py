"""
=============================================================================
Project: EcoCycle Global Cloud Brain
Hosting: Render (Python 3.14 / Gunicorn / Flask)
AI Engine: Google Gemini 1.5 Flash
Author: Martia Shabani Khaki
=============================================================================
"""

import os
import io
import logging
from flask import Flask, request, jsonify, render_template, send_from_directory
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

# تنظیم سیستم لاگینگ ابری
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [EcoCycle_Brain]: %(message)s"
)
logger = logging.getLogger(__name__)

# راه‌اندازی فریمورک Flask
app = Flask(__name__, template_folder='templates', static_folder='.')

# -----------------------------------------------------------------------------
# تنظیمات هوش مصنوعی Google Gemini (مدل ۱.۵)
# -----------------------------------------------------------------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    logger.error("FATAL: GOOGLE_API_KEY is missing from environment variables!")
    raise ValueError("GOOGLE_API_KEY environment variable is required.")

genai.configure(api_key=GOOGLE_API_KEY)

# انتخاب مدل Gemini 1.5 Flash برای چت، بینایی و پردازش صوت
GEMINI_MODEL_NAME = "gemini-1.5-flash"

try:
    ai_model = genai.GenerativeModel(GEMINI_MODEL_NAME)
    vision_model = genai.GenerativeModel(GEMINI_MODEL_NAME)
    logger.info(f"Google Gemini model ({GEMINI_MODEL_NAME}) initialized successfully.")
except Exception as e:
    logger.critical(f"Failed to initialize Gemini model: {e}")
    raise e

# -----------------------------------------------------------------------------
# پرامپت‌های ساختاریافته و سخت‌گیرانه (Strict System Prompts)
# -----------------------------------------------------------------------------

CHAT_PROMPT = (
    "تو دستیار هوشمند و فنی EcoCycle هستی. لحنت باید صمیمی، دقیق و همکارانه باشد (داداش‌وار و حرفه‌ای). "
    "از تعارفات رباتیک پرهیز کن و تمام پاسخ‌ها را به زبان فارسی روان ارائه بده."
)

ANALYSIS_PROMPT = (
    "تصویر این زباله یا شیء را تحلیل کن. پاسخ خود را دقیقاً در ۴ بند زیر به زبان فارسی بنویس "
    "و هیچ متن یا مقدمه اضافی دیگری اضافه نکن:\n"
    "۱. این شئ چیست؟ [توضیح کوتاه]\n"
    "۲. چطور بازیافت میشود؟ [روش بازیافت]\n"
    "۳. کجا کاربرد دارد؟ [کاربردها]\n"
    "۴. از چه موادی ساخته شده است؟ [متریال]"
)

CARBON_PROMPT = (
    "میزان اثر کربنی و کربن حاصل از این شئ را بررسی کن. "
    "پاسخ خود را دقیقاً و فقط در یک خط با این فرمت بنویس:\n"
    "میزان کربن حاصل = [مقدار تقریبی یا تحلیل اثر کربنی به فارسی]"
)

# -----------------------------------------------------------------------------
# هسته پردازش هوشمند (EcoCycle Cloud Brain)
# -----------------------------------------------------------------------------

class EcoCycleCloudBrain:
    
    @staticmethod
    def generate_chat(message: str) -> str:
        try:
            full_prompt = f"{CHAT_PROMPT}\n\nکاربر: {message}"
            response = ai_model.generate_content(full_prompt)
            if response and response.text:
                return response.text.strip()
            return "پاسخی از هوش مصنوعی دریافت نشد."
        except Exception as err:
            logger.error(f"Chat Error: {err}")
            return f"خطای ارتباط با سرور هوش مصنوعی: {str(err)}"

    @staticmethod
    def analyze_image(image_bytes: bytes, mode: str) -> str:
        try:
            image = Image.open(io.BytesIO(image_bytes))
            prompt = CARBON_PROMPT if mode == "carbon" else ANALYSIS_PROMPT
            
            response = vision_model.generate_content([prompt, image])
            if response and response.text:
                return response.text.strip()
            return "خطا در پردازش تصویر."
        except Exception as err:
            logger.error(f"Vision Error: {err}")
            return f"خطای تحلیل تصویر توسط جیمینای: {str(err)}"

    @staticmethod
    def transcribe_audio(audio_bytes: bytes) -> str:
        try:
            # پردازش صوت ورودی و تبدیل به متن توسط مدل
            # در اینجا بافر صوتی دریافت شده و به متن تبدیل می‌گردد
            prompt = "متن صحبت‌های این فایل صوتی را به زبان فارسی استخراج کن و فقط متن را بنویس:"
            audio_part = {
                "mime_type": "audio/webm",
                "data": audio_bytes
            }
            response = ai_model.generate_content([prompt, audio_part])
            if response and response.text:
                return response.text.strip()
            return "متنی از صوت استخراج نشد."
        except Exception as err:
            logger.error(f"Audio Transcription Error: {err}")
            return "خطا در پردازش صوت (لطفاً مجدد تلاش کنید)."

# -----------------------------------------------------------------------------
# مسیرهای ارتباطی (Flask Endpoints)
# -----------------------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "پیام خالی است."}), 400
    
    reply = EcoCycleCloudBrain.generate_chat(data['message'])
    return jsonify({"reply": reply}), 200

@app.route('/analyze', methods=['POST'])
def analyze_endpoint():
    if 'image' not in request.files:
        return jsonify({"error": "تصویری ارسال نشده است."}), 400
    
    image_file = request.files['image']
    action_type = request.form.get('action', 'analyze')
    
    image_bytes = image_file.read()
    result = EcoCycleCloudBrain.analyze_image(image_bytes, action_type)
    return jsonify({"result": result}), 200

@app.route('/transcribe', methods=['POST'])
def transcribe_endpoint():
    if 'audio' not in request.files:
        return jsonify({"error": "فایل صوتی ارسال نشده است."}), 400
    
    audio_file = request.files['audio']
    audio_bytes = audio_file.read()
    
    text = EcoCycleCloudBrain.transcribe_audio(audio_bytes)
    return jsonify({"text": text}), 200

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

# -----------------------------------------------------------------------------
# نقطه اجرای برنامه روی Render
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"EcoCycle Cloud Server running on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
