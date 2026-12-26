import os
from flask import Flask, request, jsonify, render_template
from PIL import Image
from google import genai

app = Flask(__name__)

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
            # معرفی دقیق با کلمه "بازیافت" + دستور به پاسخ مفید و مستقیم
            intro_instruction = intro_instruction = "(اکوسایکل)EcoCycle هستم!! پاسخ را مفیدوکامل بدون مقدمه چینی های طولانی ارائه دهید و حتما حتما فقط در اولین پیغام خود بگویید من دستیار هوشمند"
            full_prompt = f"{intro_instruction} پیام کاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            # برای پیام‌های بعدی: تاکید بر پاسخ مفید و مستقیم بدون وقت تلف کردن
                full_prompt = f"فورا و خیلی سریع و مختصر پاسخ بده! : {user_message}"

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
        # تغییر استراتژی: چک کردن هم درخواست FormData و هم درخواست مستقیم فایل
        action = request.form.get('action')
        
        # اگر action از URL اومده باشه (روش جدید)
        if not action:
            action = request.args.get('action')

        # اولویت اول: فایل از طریق FormData، اولویت دوم: فایل از طریق Body مستقیم
        image_file = request.files.get('image')
        if not image_file and request.content_length > 0:
            from io import BytesIO
            image_file = BytesIO(request.data)

        # شرط اول: چک کردن آپلود نشدن تصویر
        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        # باز کردن تصویر با استفاده از Stream برای پایداری بیشتر
        img = Image.open(image_file)

        if action == 'analyze':
            # ۴ سوال دقیق شما (بدون تغییر)
            prompt = (
                "لطفاً به این ۴ سوال با پاسخ‌های بسیار سریع وجامع، کامل و مفید پاسخ دهید:\n"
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
            # بخش کربن (بدون تغییر)
            prompt = (
                "بسیار  بسیارسریع پاسخ دهید. فقط و فقط میزان کربن را با این فرمت بیان کنید:\n"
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
        
        # اگر اصلاً فایلی در درخواست نبوده باشد
        if not request.files.get('image') and request.content_length == 0:
             return jsonify({'result': 'چیزی آپلود نشد'}), 200
             
        # مدیریت خطاهای گوگل (بدون تغییر در متن‌های تو)
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            return jsonify({'result': "⚠️ سیستم موقتاً شلوغ است، لطفاً کمی صبور باشید..."}), 200
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return jsonify({'result': "⌛ سهمیه تحلیل تصویر امروز به پایان رسیده است."}), 200
        else:
            # نمایش ارور برای دیباگ
            return jsonify({'result': f"❌ خطای غیرمنتظره: {error_msg}"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
