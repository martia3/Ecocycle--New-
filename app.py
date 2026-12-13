import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import google.generativeai as genai
import io

app = Flask(__name__)

# --- تنظیمات اصلی ---
# حتماً این کلید رو در تنظیمات Render (Environment Variables) وارد کن
API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# استفاده از مدل فوق حرفه‌ای Gemini 1.5 Pro برای تحلیل و چت
MODEL_NAME = "gemini-1.5-pro"
model = genai.GenerativeModel(MODEL_NAME)

# مدل چت برای حفظ حافظه گفتگو
chat_session = model.start_chat(history=[])

# --- توابع کمکی ---
def check_file_size(file):
    """بررسی حجم فایل برای جلوگیری از خطای سرور"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size

# --- مسیرهای اصلی (Routes) ---

@app.route('/')
def index():
    """نمایش صفحه اصلی سایت"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """بخش چت با هوش مصنوعی"""
    data = request.json
    user_message = data.get("message")

    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        # ارسال پیام به جلسه چت برای داشتن حافظه (Context)
        response = chat_session.send_message(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/analyze-image', methods=['POST'])
def analyze_image():
    """بخش تحلیل تصویر با استفاده از Pillow و Gemini"""
    if 'image' not in request.files:
        return jsonify({"error": "فایلی ارسال نشده است"}), 400

    file = request.files['image']
    
    # ۱. چک کردن حجم فایل (محدودیت ۵۰ مگابایت)
    if check_file_size(file) > 50 * 1024 * 1024:
        return jsonify({"error": "حجم فایل نباید بیشتر از ۵۰ مگابایت باشد"}), 400

    try:
        # ۲. استفاده از Pillow برای باز کردن و پردازش عکس
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))
        
        # تبدیل عکس به فرمت مناسب برای ارسال به Gemini
        # (این کار باعث میشه مدل بهتر بفهمه چی می‌بینی)
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG')
        final_image = Image.open(img_byte_arr)

        # ۳. دستور (Prompt) اختصاصی برای تحلیل ۴ مرحله‌ای که خواستی
        prompt = (
            "لطفاً این تصویر را تحلیل کن و دقیقاً به این ۴ سوال پاسخ بده:\n"
            "۱. این شئ چیست؟\n"
            "۲. از چه موادی ساخته شده است؟\n"
            "۳. به چه دردی می‌خورد؟\n"
            "۴. چگونه بازیافت می‌شود؟\n"
            "پاسخ‌ها را به صورت مرتب و فارسی بنویس."
        )

        # ۴. ارسال عکس و دستور به مدل
        response = model.generate_content([prompt, final_image])
        
        return jsonify({"reply": response.text})

    except Exception as e:
        print(f"Analysis Error: {e}")
        return jsonify({"error": f"خطای تحلیل: {str(e)}"}), 500

if __name__ == '__main__':
    # برای تست محلی
    app.run(debug=True, port=10000)
