import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
from google import genai

app = Flask(__name__)

# تنظیمات کلید API
API_KEY = os.getenv("GIMINI_API-KEY")
client = genai.Client(api_key=API_KEY)

# مدل دقیق نسخه ۳.۵ که تست کردیم و عالی جواب داد
MODEL_NAME = 'gemini-3.5-flash'

# مدیریت وضعیت برای معرفی در اولین پیام چت
user_session_state = {"introduced": False}

@app.route('/')
def index():
    # نمایش صفحه اصلی پروژه
    return render_template('index.html')

import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
from google import genai

app = Flask(__name__)

# تنظیمات کلید API
API_KEY = os.getenv("GIMINI_API-KEY")
client = genai.Client(api_key=API_KEY)

# مدل دقیق نسخه ۳.۵ که تست کردیم و عالی جواب داد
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
        
        # بررسی اینکه آیا اولین پیام کاربر است یا خیر
        if not user_session_state["introduced"]:
            # دستور برای اولین پیام: معرفی خود + درخواست پاسخ جامع و سریع
            intro_instruction = "در ابتدای پاسخ خود حتماً بگویید: من دستیار هوشمند EcoCycle هستم. پاسخ را بسیار سریع و با جزئیات کامل و جامع ارائه دهید. "
            full_prompt = f"{intro_instruction} پیام کاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            # برای پیام‌های بعدی: تاکید روی سرعت و جامع بودن
            full_prompt = f"لطفاً بسیار سریع و با پاسخ جامع و کامل پاسخ دهید: {user_message}"

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=full_prompt
        )
        return jsonify({'response': response.text})

    except Exception as e:
        error_msg = str(e)
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'response': "⚠️ سیستم شلوغ است، لطفاً کمی صبور باشید و دوباره تلاش کنید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'response': "⌛ سهمیه امروز تمام شد! لطفاً بعداً امتحان کنید."}), 200
        else:
            return jsonify({'response': f"❌ خطای غیرمنتظره: {error_msg}"}), 200

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action')
        image_file = request.files.get('image')

        # شرط اول: چک کردن آپلود نشدن تصویر (دست به اینجا نزدم)
        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        img = Image.open(image_file.stream)

        if action == 'analyze':
            # ۴ سوال دقیق شما (کاملاً دست‌نخورده و عالی)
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
            # بخش کربن (دست‌نخورده)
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
             
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'result': "⚠️ سیستم موقتاً شلوغ است، لطفاً کمی صبور باشید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'result': "⌛ سهمیه تحلیل تصویر امروز به پایان رسیده است."}), 200
        else:
            return jsonify({'result': "❌ خطای غیرمنتظره: {error_msg}"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


