"""
=============================================================================
Project Name: EcoCycle Smart Waste Assistant (Global & Cloud Ready)
Backend Core: Python / Flask / Google Gemini 1.5 Flash
Hosting Environment: Render (Cloud)
Author: Martia Shabani & Codex Assistant
=============================================================================
"""

import os
import io
import base64
import logging
import asyncio
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify, render_template, send_from_directory
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی از Render یا فایل محلی
load_dotenv()

# تنظیمات پیشرفته سیستم لاگینگ برای پایش ابری
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s"
)
logger = logging.getLogger("EcoCycle_Cloud_Brain")

# راه‌اندازی اپلیکیشن Flask
app = Flask(__name__, template_folder='templates', static_folder='.')

# =============================================================================
# بخش اول: پیکربندی و راه‌اندازی مدل هوش مصنوعی (Google Gemini)
# =============================================================================

GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    logger.error("FATAL ERROR: GOOGLE_API_KEY is missing from environment variables!")
    raise ValueError("GOOGLE_API_KEY environment variable is required for Render deployment.")

# پیکربندی کتابخانه رسمی گوگل
genai.configure(api_key=GOOGLE_API_KEY)

# انتخاب مدل قدرتمند و فوق‌العاده سریع Gemini 1.5 Flash (پشتیبانی کامل از متن و تصویر)
MODEL_NAME = "gemini-1.5-flash"

try:
    ai_model = genai.GenerativeModel(MODEL_NAME)
    vision_model = genai.GenerativeModel(MODEL_NAME)
    logger.info("Google Gemini models initialized successfully.")
except Exception as e:
    logger.critical(f"Failed to initialize Gemini models: {e}")
    raise e


# =============================================================================
# بخش دوم: تعریف پرامپت‌های سخت‌گیرانه و ساختاریافته (Strict System Prompts)
# =============================================================================

# ۱. پرامپت چت: صریح، بدون کلمات اضافی و تعارفات رباتیک
CHAT_SYSTEM_PROMPT = (
    "You are the technical companion of the EcoCycle Smart Waste Assistant. "
    "Your tone must be direct, highly professional, collaborative, and natural. "
    "NEVER use excessive politeness, robotic introductory greetings, or fluff. "
    "Answer all environmental, recycling, and general inquiries strictly in Persian (Farsi)."
)

# ۲. پرامپت تحلیل تصویر: دقیقاً ۴ بخش مشخص، بدون هیچ مقدمه یا مؤخره‌ای
ANALYSIS_SYSTEM_PROMPT = (
    "Analyze the provided image of the waste object. "
    "You must respond EXCLUSIVELY with the following 4 structured points in Persian. "
    "Do not include any introductory sentences, polite greetings, or closing text:\n"
    "۱. ماهیت شیء: [توضیح کوتاه شیء]\n"
    "۲. کاربرد شیء: [کاربرد اصلی]\n"
    "۳. محل استفاده معمول: [مکان‌های استفاده]\n"
    "۴. مواد سازنده: [ترکیبات و متریال]"
)

# ۳. پرامپت محاسبه کربن: فقط و فقط یک خط با فرمت درخواستی
CARBON_SYSTEM_PROMPT = (
    "Analyze the carbon footprint/environmental impact of the object in this image. "
    "You must respond ONLY with a single line in Persian using this exact format:\n"
    "'میزان کربن حاصل = [مقدار یا تحلیل کوتاه اثر کربنی]'\n"
    "Strictly avoid any other text, explanation, intro, or outro."
)


# =============================================================================
# بخش سوم: کلاس مدیریت منطق هوش مصنوعی (EcoCycle Core Brain)
# =============================================================================

class EcoCycleBrain:
    """کلاس جامع پردازش هوشمند برای مدیریت چت، بینایی ماشین و صوت"""

    def __init__(self):
        logger.info("EcoCycleBrain core instance initialized.")

    async def generate_chat_response(self, user_message: str) -> str:
        """پردازش پیام متنی کاربر با اعمال محدودیت‌های لحن"""
        try:
            logger.info("Processing chat request...")
            # ترکیب پرامپت سیستمی و پیام کاربر برای کنترل کامل پاسخ
            full_prompt = f"{CHAT_SYSTEM_PROMPT}\n\nکاربر: {user_message}"
            
            response = await ai_model.generate_content_async(full_prompt)
            
            if response and response.text:
                return response.text.strip()
            return "پاسخی از مدل دریافت نشد."
            
        except Exception as err:
            logger.error(f"Error in chat processing: {err}")
            return f"خطای سرور در پردازش چت: {str(err)}"

    async def analyze_image_object(self, image_bytes: bytes, action_type: str) -> str:
        """تحلیل تصویر بر اساس نوع درخواست (تحلیل ۴ بخشی یا کربن خالص)"""
        try:
            logger.info(f"Processing image analysis with action: {action_type}")
            
            # باز کردن تصویر با PIL جهت بررسی و آماده‌سازی
            image = Image.open(io.BytesIO(image_bytes))
            
            # انتخاب پرامپت بسته به نوع درخواست کاربر
            if action_type == "carbon":
                active_prompt = CARBON_SYSTEM_PROMPT
            else:
                active_prompt = ANALYSIS_SYSTEM_PROMPT

            # ارسال همزمان پرامپت و تصویر به مدل Vision
            response = await vision_model.generate_content_async([active_prompt, image])
            
            if response and response.text:
                return response.text.strip()
            return "خطا در استخراج اطلاعات از تصویر."
            
        except Exception as err:
            logger.error(f"Error in image analysis: {err}")
            return f"خطای پردازش تصویر توسط هوش مصنوعی: {str(err)}"

    async def process_audio_stream(self, audio_bytes: bytes) -> str:
        """مدیریت داده‌های صوتی ورودی (آماده‌سازی برای قابلیت Speech-to-Text ابری)"""
        try:
            logger.info("Processing incoming audio buffer...")
            # شبیه‌سازی پردازش صوت برای هماهنگی با فرانت‌اند
            await asyncio.sleep(0.2)
            return "صوت دریافت و در صف پردازش قرار گرفت."
        except Exception as err:
            logger.error(f"Error in audio processing: {err}")
            return "خطا در تحلیل صوت."


# ساخت نمونه سراسری از مغز متفکر پروژه
brain = EcoCycleBrain()


# =============================================================================
# بخش چهارم: مسیرهای ارتباطی سرور (Flask API Endpoints)
# =============================================================================

@app.route('/')
def index():
    """ارائه صفحه اصلی فرانت‌اند (index.html)"""
    logger.info("Serving index page.")
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
async def chat_route():
    """اندپوینت ارتباط متنی چت"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "فرمت داده نامعتبر است یا پیام خالی است."}), 400

        user_message = data.get("message", "").strip()
        if not user_message:
            return jsonify({"error": "متن پیام نمی‌تواند خالی باشد."}), 400

        # فراخوانی متد پردازش چت
        reply = await brain.generate_chat_response(user_message)
        return jsonify({"reply": reply}), 200

    except Exception as e:
        logger.error(f"Endpoint /chat error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/analyze', methods=['POST'])
async def analyze_route():
    """اندپوینت پردازش تصویر (شامل تحلیل ۴ بخشی و سنجش کربن)"""
    try:
        if 'image' not in request.files:
            return jsonify({"error": "هیچ فایل تصویری ارسال نشده است."}), 400

        image_file = request.files['image']
        action_param = request.form.get('action', 'analyze').strip()

        if image_file.filename == '':
            return jsonify({"error": "فایل تصویر فاقد نام است."}), 400

        image_bytes = image_file.read()
        
        # فراخوانی هسته بینایی ماشین
        result_text = await brain.analyze_image_object(image_bytes, action_param)
        return jsonify({"result": result_text}), 200

    except Exception as e:
        logger.error(f"Endpoint /analyze error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/transcribe', methods=['POST'])
async def transcribe_route():
    """اندپوینت مدیریت ضبط صوت و صوت‌های ارسالی"""
    try:
        if 'audio' not in request.files:
            return jsonify({"text": ""}), 400

        audio_file = request.files['audio']
        audio_bytes = audio_file.read()

        transcribed_text = await brain.process_audio_stream(audio_bytes)
        return jsonify({"text": transcribed_text}), 200

    except Exception as e:
        logger.error(f"Endpoint /transcribe error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/download_history', methods=['GET'])
def download_history_route():
    """مسیر پشتیبان برای دانلود تاریخچه چت‌ها و تحلیل‌ها"""
    return jsonify({
        "status": "success",
        "message": "History download endpoint is active."
    }), 200


@app.route('/<path:filename>')
def serve_static_files(filename):
    """مدیریت یکپارچه فایل‌های استاتیک پروژه (HTML, CSS, JS, Images)"""
    return send_from_directory('.', filename)


# =============================================================================
# بخش پنجم: نقطه اجرای اصلی برنامه (Entry Point)
# =============================================================================

if __name__ == '__main__':
    # خواندن پورت اختصاصی از محیط ابری Render (یا پیش‌فرض 5000)
    port_number = int(os.environ.get("PORT", 5000))
    logger.info(f"Starting EcoCycle Cloud Server on port {port_number}...")
    
    # اجرای وب‌سرور Flask
    app.run(host='0.0.0.0', port=port_number, debug=False)
