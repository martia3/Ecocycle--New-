import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
from google import genai

app = Flask(__name__)

# نام متغیر دقیقاً همان چیزی که گفتی: با حروف بزرگ و Dash
API_KEY = os.getenv("GIMINI_API-KEY")
client = genai.Client(api_key=API_KEY)

# مدل با حروف بزرگ
MODEL_NAME = 'GEMINI-3.5-FLASH'

# متغیر برای مدیریت اولین پیام چت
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
        
        if not user_session_state["introduced"]:
            intro_prefix = "من دستیار هوشمند EcoCycle هستم. "
            user_session_state["introduced"] = True
            full_prompt = f"{intro_prefix} {user_message}"
        else:
            full_prompt = user_message

        # دستور برای پاسخگویی بسیار سریع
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
            return jsonify({'response': "❌ خطای ارتباطی رخ داد. لطفاً کمی بعد دوباره تلاش کنید."}), 200

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action')
        image_file = request.files.get('image')

        # شرط اول: اگر تصویری آپلود نشده باشد
        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        img = Image.open(image_file.stream)

        if action == 'analyze':
            # ۴ سوال دقیق با تاکید بر جامع بودن
            prompt = (
                "لطفاً به این ۴ سوال درباره تصویر با پاسخ‌های جامع، کامل و مفید پاسخ بدهید:\n"
                "1- این شئ چیست؟\n"
                "2- از چه موادی تشکیل شده است؟\n"
                "3- کاربرد آن چیست؟\n"
                "4- چگونه بازیافت میشود؟"
            )
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img]
            )
            return jsonify({'analysis': response.text})

        elif action == 'carbon':
            # فرمت دقیق کربن
            prompt = (
                "میزان ردپای کربن این شئ را برآورد کنید. "
                "فقط و فقط با فرمت زیر پاسخ دهید:\n"
                "میزان کربن حاصل= [مقدار عددی]"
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
        # شرط دوم: اگر در دکمه کربن هم مشکلی در آپلود بود
        if "image" not in error_msg and not request.files.get('image'):
             return jsonify({'result': 'چیزی آپلود نشد'}), 200
             
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'result': "⚠️ سیستم شلوغ است، لطفاً کمی صبور باشید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'result': "⌛ سهمیه تحلیل تصویر امروز به پایان رسیده است."}), 200
        else:
            return jsonify({'result': "❌ خطا در پردازش تصویر. لطفاً دوباره تلاش کنید."}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
