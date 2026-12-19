import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
from google import genai

app = Flask(__name__)

# تنظیمات کلید API با کلاینت جدید گوگلAPI_KEY = os.getenv("Gimini_API_KEY")
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)
# مدل دقیقاً gemini-3.5-flash
MODEL_NAME = 'gemini-3.5-flash'

# متغیری برای مدیریت معرفی خودکار در اولین پیام چت
user_session_state = {"introduced": False}

@app.route('/')
def index():
    return render_template('index.html') 

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        # اگر اولین پیام کاربر بود، اول خودش را به عنوان دستیار هوشمند EcoCycle معرفی می‌کند
        if not user_session_state["introduced"]:
            intro_prefix = "من دستیار هوشمند EcoCycle هستم. "
            user_session_state["introduced"] = True
            full_prompt = f"{intro_prefix} {user_message}"
        else:
            full_prompt = user_message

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

        if not image_file:
            return jsonify({'error': 'تصویری یافت نشد'}), 400

        img = Image.open(image_file.stream)

        if action == 'analyze':
            # 4 سوال دقیق مورد نظر شما برای تحلیل شیء
            prompt = (
                "لطفاً به این ۴ سوال درباره تصویر پاسخ دقیق بدهید:\n"
                "1- این شئ چیست؟\n"
                "2- از چه موادی تشکیل شده است؟\n"
                "3- کاربرد آن چیست؟\n"
                "4- چگونه بازیافت میشود؟\n"
                "پاسخ را به زبان فارسی، ساختاریافته و روان بنویسید."
            )
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img]
            )
            return jsonify({'analysis': response.text})

        elif action == 'carbon':
            # فقط میزان کربن با فرمت خواسته شده
            prompt = (
                "میزان ردپای کربن این شئ را برآورد کنید. "
                "فقط و فقط با فرمت زیر پاسخ دهید و هیچ توضیح اضافه دیگری ننویسید:\n"
                "میزان کربن حاصل= [مقدار عددی به همراه واحد مثلاً 0.5 kg CO2e]"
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
            return jsonify({'result': "❌ خطا در پردازش تصویر. لطفاً دوباره تلاش کنید."}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
