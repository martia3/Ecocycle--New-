import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
from google import genai

app = Flask(__name__)

# تنظیمات کلید API
API_KEY = os.getenv("GIMINI_API-KEY")
client = genai.Client(api_key=API_KEY)

# مدل دقیق نسخه ۳.۵
MODEL_NAME = 'gemini-3.5-flash'

# مدیریت وضعیت برای معرفی در اولین پیام چت
user_session_state = {"introduced": False}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        # مدیریت معرفی در اولین پیام
        if not user_session_state["introduced"]:
            intro_instruction = "در ابتدای پاسخ خود حتماً بگویید: من دستیار هوشمند EcoCycle بازیافت هستم. پاسخ را مفید، کامل و بدون مقدمه‌چینی‌های طولانی ارائه دهید. "
            full_prompt = f"{intro_instruction} پیام کاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            full_prompt = f"به صورت مفید، مستقیم و بدون حاشیه پاسخ دهید: {user_message}"

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=full_prompt
        )
        return jsonify({'response': response.text})

    except Exception as e:
        error_msg = str(e)
        
        # ۱. اگر کاربر خیلی سریع و پشت سر هم پیام داد (خطای سهمیه یا Rate Limit)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'response': "⚠️ شما خیلی سریع پیام می‌فرستید! لطفاً چند ثانیه صبر کنید و دوباره تلاش کنید."}), 200
        
        # ۲. اگر سرور گوگل موقتاً قطع یا شلوغ بود (خطای ۵۰۳)
        elif "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'response': "⚠️ سرورهای هوش مصنوعی در حال حاضر خیلی شلوغ هستند. لطفاً کمی صبر کنید."}), 200

        # ۳. اگر مشکل از سمت اینترنت یا اتصال به سرور بود
        elif "Connection" in error_msg or "Network" in error_msg:
            return jsonify({'response': "🌐 مشکل در اتصال به اینترنت است. لطفاً اتصال خود را چک کنید."}), 200

        # ۴. اگر یک خطای دیگه بود، دلیل واقعی رو به فارسی نشون بده
        else:
            return jsonify({'response': f"❌ متاسفانه مشکلی پیش آمده: {error_msg}"}), 200

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action')
        image_file = request.files.get('image')

        # بررسی آپلود نشدن تصویر
        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        # باز کردن تصویر
        img = Image.open(image_file.stream)

        # کنترل حجم و ابعاد برای سرعت فوق‌العاده
        max_size = (1024, 1024)
        if img.height > max_size[1] or img.width > max_size[0]:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        if img.mode != "RGB":
            img = img.convert("RGB")

        if action == 'analyze':
            prompt = (
                "لطفاً به این ۴ سوال با پاسخ‌های بسیار جامع، کامل و مفید پاسخ دهید:\n"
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
        if not request.files.get('image'):
             return jsonify({'result': 'چیزی آپلود نشد'}), 200
             
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'result': "⚠️ شما خیلی سریع درخواست دادید! لطفاً چند ثانیه صبر کنید."}), 200
        elif "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'result': "⚠️ سیستم موقتاً شلوغ است، لطفاً کمی صبور باشید..."}), 200
        elif "Connection" in error_msg or "Network" in error_msg:
            return jsonify({'result': "🌐 مشکل در اتصال به اینترنت است."}), 200
        else:
            return jsonify({'result': f"❌ خطای تحلیل: {error_msg}"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
