import os
import io
import base64
import logging
import asyncio
from flask import Flask, request, jsonify, render_template, send_from_directory
import google.generativeai as genai
from PIL import Image

# --- تنظیمات لاگ برای عیب‌یابی حرفه‌ای ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("EcoCycle_Brain")

app = Flask(__name__, template_folder='templates')

# --- پیکربندی هوش مصنوعی (Gemini) ---
# حتماً در Render متغیر GOOGLE_API_KEY را ست کن
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    logger.error("CRITICAL ERROR: GOOGLE_API_KEY is missing!")
    raise ValueError("Missing API Key")

genai.configure(api_key=API_KEY)

# تعریف مدل‌ها
# برای چت و تحلیل سریع از Flash استفاده می‌کنیم که بسیار قدرتمند و سریع است
chat_model = genai.GenerativeModel('gemini-1.5-flash')
vision_model = genai.GenerativeModel('gemini-1.5-flash')

# --- سیستم پرامپت‌های فوق دقیق (Strict Prompts) ---

# ۱. چت: فقط هم‌صحبت، بدون تعارفات اضافی
PROMPT_CHAT = (
    "You are the EcoCycle Assistant. Be a technical, direct, and helpful companion. "
    "Avoid excessive politeness or robotic introductory phrases. "
    "Answer environmental questions and chat naturally in Persian (Farsi). "
    "Keep it concise and expert-level."
)

# ۲. تحلیل تصویر: دقیقاً ۴ مورد، بدون مقدمه و کلام اضافه
PROMPT_ANALYSIS = (
    "Analyze this image. You must provide EXACTLY these 4 points in Persian, "
    "with no other text, no intro, and no outro:\n"
    "۱. ماهیت شیء\n"
    "۲. کاربرد شیء\n"
    "۳. محل استفاده معمول\n"
    "۴. مواد سازنده\n"
    "Strictly follow this structure."
)

# ۳. کربن: فقط یک خط، بدون هیچ حرف اضافه
PROMPT_CARBON = (
    "Analyze the carbon footprint of this object. "
    "Respond ONLY with a single line in Persian: 'میزان کربن حاصل = [value/impact]'. "
    "No other text allowed. No introduction. No conclusion."
)

# --- هسته اصلی پردازش (The Core Logic) ---

class EcoBrain:
    """کلاس مدیریت تمام عملیات‌های هوشمند پروژه"""
    
    @staticmethod
    async def process_chat(message: str):
        try:
            chat = chat_model.start_chat(history=[])
            # اضافه کردن سیستم پرامپت در ابتدای گفتگو
            full_query = f"{PROMPT_CHAT}\n\nUser: {message}"
            response = await chat_model.generate_content_async(full_query)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Chat Engine Error: {e}")
            return f"خطای سیستم چت: {str(e)}"

    @staticmethod
    async def process_analysis(image_bytes: bytes, action: str):
        try:
            img = Image.open(io.BytesIO(image_bytes))
            
            if action == "carbon":
                prompt = PROMPT_CARBON
            else:
                prompt = PROMPT_ANALYSIS

            # ارسال تصویر و پرامپت به مدل vision
            response = await vision_model.generate_content_async([prompt, img])
            return response.text.strip()
        except Exception as e:
            logger.error(f"Vision Engine Error: {e}")
            return f"خطای تحلیل تصویر: {str(e)}"

    @staticmethod
    async def process_audio(audio_data: bytes):
        """
        این بخش آماده برای اتصال به Speech-to-Text است.
        در فعلی‌ترین مرحله، خروجی شبیه‌سازی شده برای تست فرانت‌اند ارائه می‌شود.
        """
        try:
            # در آینده اینجا از Google Cloud Speech-to-Text یا Whisper استفاده می‌شود
            await asyncio.sleep(0.5) 
            return "این یک متن نمونه از پردازش صوتی است."
        except Exception as e:
            logger.error(f"Audio Engine Error: {e}")
            return "خطا در پردازش صدا."

# نمونه‌سازی از مغز پروژه
brain = EcoBrain()

# --- مسیرهای API (The Routes) ---

@app.route('/')
def index():
    """ارائه رابط کاربری اصلی"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
async def chat_endpoint():
    """اندپوینت چت با رعایت سرعت بالا"""
    data = request.get_json()
    user_msg = data.get("message", "")
    
    if not user_msg:
        return jsonify({"error": "پیام خالی است"}), 400

    reply = await brain.process_chat(user_msg)
    return jsonify({"reply": reply})

@app.route('/analyze', methods=['POST'])
async def analyze_endpoint():
    """اندپوینت تحلیل تصویر و کربن با تفکیک دقیق"""
    if 'image' not in request.files:
        return jsonify({"error": "تصویری آپلود نشده است"}), 400

    file = request.files['image']
    action = request.form.get('action', 'analyze') # 'analyze' or 'carbon'
    
    try:
        image_content = file.read()
        result = await brain.process_analysis(image_content, action)
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/transcribe', methods=['POST'])
async def transcribe_endpoint():
    """اندپوینت پردازش صوت"""
    # در اینجا فایل صوتی از فرانت‌اند دریافت می‌شود
    if 'audio' not in request.files:
        return jsonify({"text": ""}) # یا خطا
    
    audio_file = request.files['audio']
    text = await brain.process_audio(audio_file.read())
    return jsonify({"text": text})

# --- مدیریت فایل‌های استاتیک و دانلود تاریخچه ---

@app.route('/download_history', methods=['GET'])
def download_history():
    """در آینده برای دانلود فایل TXT تاریخچه استفاده می‌شود"""
    return jsonify({"message": "History download logic will be implemented here."})

@app.route('/<path:path>')
def serve_static(path):
    """خدمت به فایل‌های HTML و CSS/JS"""
    return send_from_directory('.', path)

# --- اجرای سرور ---

if __name__ == '__main__':
    # استفاده از پورت استاندارد Render
    port = int(os.environ.get("PORT", 5000))
    # اجرای اپلیکیشن به صورت همزمان (Async Friendly)
    app.run(host='0.0.0.0', port=port)
