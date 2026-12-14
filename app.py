import os
import io
import base64
import logging
from flask import Flask, request, jsonify, render_template, send_from_directory
from openai import OpenAI
from PIL1 import Image # اگر در محیط رندر خطا داد، از PIL استفاده کن
from PIL import Image
from dotenv import load_dotenv

# =================================================================
# ۱. تنظیمات حیاتی برای عبور از تحریم (V2RayN Proxy Settings)
# =================================================================
# این خطوط باعث میشن درخواست‌های پایتون از طریق پراکسی محلی تو رد بشه
os.environ['http_proxy'] = 'http://127.0.0.1:10808'
os.environ['https_proxy'] = 'http://127.0.0.1:10808'

# بارگذاری متغیرهای محیطی (مثل API Key که در Render ست میکنی)
load_dotenv()

# تنظیمات لاگ برای مشاهده وضعیت در کنسول Render
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='templates')

# =================================================================
# ۲. پیکربندی هوش مصنوعی (AI Configuration)
# =================================================================
# استفاده از API Key که باید در قسمت Environment Variables در Render ست شده باشد
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)
MODEL_NAME = "gpt-3.5-turbo" 
VISION_MODEL = "gpt-4o-mini" # برای تحلیل تصویر سریع و ارزان

# پرامپت‌های اختصاصی برای دقت بالا
SYSTEM_PROMPT_CHAT = (
    "You are the EcoCycle Smart Waste Assistant. Your goal is to help users "
    "identify waste, provide eco-friendly advice, and answer questions about recycling. "
    "Be concise, helpful, and friendly. Use Persian (Farsi) for all responses."
)

SYSTEM_PROMPT_ANALYSIS = (
    "You are an expert environmental scientist. Analyze the provided image of an object. "
    "Provide exactly four parts in your response, formatted clearly:\n"
    "1. What is the object?\n"
    "2. What is its use?\n"
    "3. Where is it commonly used?\n"
    "4. What materials is it made of?\n"
    "Respond strictly in Persian (Farsi)."
)

SYSTEM_PROMPT_CARBON = (
    "Analyze the object in the image and estimate its carbon footprint/impact. "
    "Provide ONLY a single line in this format: 'میزان کربن حاصل = [value/impact description]'. "
    "Do not add any other text or explanations. Respond in Persian."
)

# =================================================================
# ۳. مسیرهای اصلی (Routes)
# =================================================================

@app.route('/')
def index():
    """نمایش صفحه اصلی پروژه EcoCycle"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """
    بخش چت: پاسخ سریع به سوالات کاربر
    """
    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        logger.info(f"User Chat: {user_message}")
        
        # ارسال درخواست به مدل با تمرکز بر سرعت پاسخ‌دهی
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_CHAT},
                {"role": "user", "content": user_message}
            ],
            max_tokens=300,
            temperature=0.7
        )

        bot_reply = response.choices[0].message.content
        return jsonify({"reply": bot_reply})

    except Exception as e:
        logger.error(f"Chat Error: {str(e)}")
        return jsonify({"error": f"خطا در ارتباط با هوش مصنوعی: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    بخش تحلیل تصویر: تشخیص شیء یا محاسبه کربن
    """
    if 'image' not in request.files:
        return jsonify({"error": "تصویری یافت نشد"}), 400

    file = request.files['image']
    action = request.form.get('action', 'analyze') # 'analyze' یا 'carbon'

    try:
        logger.info(f"Image Analysis Request - Action: {action}")
        
        # خواندن فایل تصویر و تبدیل به Base64 برای ارسال به مدل
        image_bytes = file.read()
        base64_image = base64.b64encode(image_bytes).decode('utf-8')

        # تعیین پرامپت بر اساس نوع درخواست (تحلیل یا کربن)
        if action == 'carbon':
            current_system_prompt = SYSTEM_PROMPT_CARBON
        else:
            current_system_prompt = SYSTEM_PROMPT_ANALYSIS

        # استفاده از مدل Vision برای تحلیل دقیق تصویر
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": current_system_prompt
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            },
                        },
                    ],
                }
            ],
            max_tokens=500
        )

        result_text = response.choices[0].message.content
        return jsonify({"result": result_text})

    except Exception as e:
        logger.error(f"Analysis Error: {str(e)}")
        return jsonify({"error": f"خطا در پردازش تصویر: {str(e)}"}), 500

@app.route('/transcribe', methods=['POST'])
def transcribe():
    """
    بخش تبدیل صوت به متن (برای دکمه میکروفون)
    """
    if 'audio' not in request.files:
        return jsonify({"error": "فایل صوتی یافت نشد"}), 400
    
    audio_file = request.files['audio']
    try:
        logger.info("Transcribing audio...")
        # اگر بخواهی از Whisper واقعی استفاده کنی:
        # transcription = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
        # return jsonify({"text": transcription.text})
        
        # موقتاً برای تست (Mocking)
        return jsonify({"text": "این یک متن تست از ضبط صدا است."})
    except Exception as e:
        logger.error(f"Transcription Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/history/download', methods=['GET'])
def download_history():
    """ارائه قابلیت دانلود تاریخچه (در اینجا فقط یک متن نمونه)"""
    return "History Data Content", 200

# =================================================================
# ۴. مدیریت فایل‌های استاتیک و اجرای سرور
# =================================================================

@app.route('/<path:path>')
def send_static(path):
    return send_from_directory('.', path)

if __name__ == '__main__':
    # در Render، سرور باید روی پورت مشخص شده توسط محیط اجرا شود
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 EcoCycle Server is starting on port {port}...")
    app.run(host='0.0.0.0', port=port)
