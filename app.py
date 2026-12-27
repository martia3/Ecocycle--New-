import os
import base64  # اضافه شد برای جلوگیری از خطای NameError
from flask import Flask, request, jsonify, render_template
from PIL import Image
from google import genai
from io import BytesIO 

app = Flask(__name__)

# اضافه شد برای رفع مشکل ERR_HTTP2_PROTOCOL_ERROR (اجازه به فایل های حجیم)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY در تنظیمات Render تعریف نشده است")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = 'gemini-3.5-flash'

# مدیریت وضعیت برای معرفی در اولین پیام چت
user_session_state = {"introduced": False}

@app.route('/')
def index():
    # نمایش صفحه اصلی پروژه
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        # مدیریت معرفی در اولین پیام
        if not user_session_state["introduced"]:
            # اصلاح شد: پیام معرفی دقیقاً همان چیزی است که در کلاینت نیاز داری
            intro_instruction = intro_instruction = "(اکوسایکل)EcoCycle هستم!! پاسخ را مفیدوکامل بدون مقدمه چینی های طولانی ارائه دهید و حتما حتما فقط در اولین پیغام خود بگویید من دستیار هوشمند"
            full_prompt = f"{intro_instruction}\n\nکاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            # برای پیام‌های بعدی: تاکید بر پاسخ مفید و مستقیم بدون وقت تلف کردن
            full_prompt = f"فورا و خیلی سریع و مختصر پاسخ بده! : {user_message}"

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=full_prompt
        )
        # اصلاح شد: کلید خروجی باید 'reply' باشد تا با JS تو (data.reply) هماهنگ باشد
        return jsonify({'reply': response.text})

    except Exception as e:
        error_msg = str(e)
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'reply': "⚠️ سیستم شلوغ است، لطفاً کمی صبور باشید و دوباره تلاش کنید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'reply': "⌛ سهمیه امروز تمام شد! لطفاً بعداً امتحان کنید."}), 200
        else:
            return jsonify({'reply': f"❌ خطای غیرمنتظره: {error_msg}"}), 200

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # دریافت داده به صورت JSON
        data = request.get_json()
        if not data:
            return jsonify({'result': 'داده‌ای دریافت نشد'}), 400

        action = data.get('action')
        image_base64 = data.get('image_base64')

        if not image_base64:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        # تبدیل Base64 به تصویر
        image_data = base64.b64decode(image_base64)
        img = Image.open(BytesIO(image_data))

        if action == 'analyze':
            prompt = (
                "لطفاً به این ۴ سوال با پاسخ‌های بسیار سریع، کامل و مفید پاسخ دهید:\n"
                "1- این شئ چیست؟\n"
                "2- کاربرد آن چیست؟\n"
                "3- از چه موادی تشکیل شده است؟\n"
                "4- چگونه بازیافت می‌شود؟"
            )
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img]
            )
            return jsonify({'analysis': response.text})

        elif action == 'carbon':
            prompt = (
                "بسیار سریع پاسخ دهید. فقط و فقط میزان کربن را با این فرمت بیان کنید:\n"
                "میزان کربن حاصل= [مقدار]"
            )
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img]
            )
            return jsonify({'result': response.text})

        else:
            return jsonify({'result': 'عملیات نامعتبر است.'}), 400

    except Exception as e:
        error_msg = str(e)
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'result': "⚠️ سیستم موقتاً شلوغ است، لطفاً کمی صبور باشید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'result': "⌛ سهمیه تحلیل تصویر امروز به پایان رسیده است."}), 200
        else:
            return jsonify({'result': f"❌ خطا: {error_msg}"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
