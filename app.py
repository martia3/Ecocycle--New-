import os
import time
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

# --- تابع کمکی برای تلاش مجدد (این نجات‌دهنده توئه!) ---
def call_gemini_with_retry(prompt, image=None, max_retries=3):
    """
    این تابع سعی می‌کنه درخواست رو بفرسته. اگر با خطای شلوغی (503) یا سهمیه (429) روبرو شد،
    تا ۳ بار با فاصله زمانی (Backoff) دوباره تلاش می‌کنه.
    """
    for attempt in range(max_retries):
        try:
            if image:
                response = client.models.generate_content(model=MODEL_NAME, contents=[prompt, image])
            else:
                response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
            return response.text
        except Exception as e:
            error_msg = str(e)
            # اگر خطا مربوط به شلوغی یا محدودیت بود
            if "503" in error_msg or "UNAVAILABLE" in error_msg or "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                if attempt < max_retries - 1:
                    time.sleep(3 * (attempt + 1))  # صبر کردن (۳، ۶، ۹ ثانیه) و تلاش مجدد
                    continue
                else:
                    # اگر بعد از ۳ بار هم نشد، پیام مناسب رو برگردون
                    if "429" in error_msg:
                        return "LIMIT_REACHED"
                    return "BUSY"
            else:
                # اگر خطای دیگه بود (مثل خطای کدنویسی)، همون رو برگردون
                raise e

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_session_state["introduced"]:
            intro_instruction = "(EcoCycle) هستم!! پاسخ را مفید و مستقیم ارائه دهید. در اولین پیام حتما بگویید من دستیار هوشمند EcoCycle هستم."
            full_prompt = f"{intro_instruction} پیام کاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            full_prompt = f"بسیار سریع و مفید پاسخ دهید: {user_message}"

        result = call_gemini_with_retry(full_prompt)

        if result == "BUSY":
            return jsonify({'response': "⚠️ سیستم کمی شلوغ است، لطفاً چند ثانیه صبر کنید و دوباره بپرسید..."}), 200
        elif result == "LIMIT_REACHED":
            return jsonify({'response': "⌛ سهمیه امروز تمام شد! لطفاً فردا دوباره امتحان کنید."}), 200
        else:
            return jsonify({'response': result})

    except Exception as e:
        return jsonify({'response': f"❌ خطا: {str(e)}"}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action')
        image_file = request.files.get('image')

        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        img = Image.open(image_file.stream)
        # ریسایز کردن برای جلوگیری از تایم‌اوت در رندر (بسیار مهم)
        img.thumbnail((1024, 1024))
        img_io = io.BytesIO()
        img.save(img_io, 'JPEG')
        img_io.seek(0)
        img_for_gemini = Image.open(img_io)

        if action == 'analyze':
            prompt = (
                "لطفاً به این ۴ سوال با پاسخ‌های بسیار سریع، کامل و مفید پاسخ دهید:\n"
                "1- این شئ چیست؟\n"
                "2- کاربرد آن چیست؟\n"
                "3- از چه موادی تشکیل شده است؟\n"
                "4- چگونه بازیافت می‌شود؟"
            )
            result = call_gemini_with_retry(prompt, img_for_gemini)
            
            if result == "BUSY":
                return jsonify({'analysis': "⚠️ سیستم شلوغ است، لطفاً چند ثانیه صبر کنید..."}), 200
            elif result == "LIMIT_REACHED":
                return jsonify({'analysis': "⌛ سهمیه تحلیل تصویر تمام شد."}), 200
            return jsonify({'analysis': result})

        elif action == 'carbon':
            prompt = "بسیار سریع پاسخ دهید. فقط و فقط میزان کربن را با این فرمت بیان کنید: میزان کربن حاصل= [مقدار]"
            result = call_gemini_with_retry(prompt, img_for_gemini)
            
            if result == "BUSY":
                return jsonify({'result': "⚠️ سیستم شلوغ است..."}), 200
            elif result == "LIMIT_REACHED":
                return jsonify({'result': "⌛ سهمیه تمام شد."}), 200
            return jsonify({'result': result})

        else:
            return jsonify({'result': 'عملیات نامعتبر است.'}), 400

    except Exception as e:
        if not request.files.get('image'):
             return jsonify({'result': 'چیزی آپلود نشد'}), 200
        return jsonify({'result': f"❌ خطا: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
