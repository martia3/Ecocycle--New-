import os
import time
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL_NAME = 'gemini-3.5-flash'

def call_gemini_with_retry(prompt, image=None, retries=3, delay=2):
    """تابع هوشمند برای تلاش مجدد خودکار در صورت برخورد با محدودیت گوگل"""
    for i in range(retries + 1):
        try:
            if image:
                return client.models.generate_content(model=MODEL_NAME, contents=[prompt, image])
            else:
                return client.models.generate_content(model=MODEL_NAME, contents=prompt)
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg and i < retries:
                time.sleep(delay * (i + 1))  # زمان انتظار تصاعدی
                continue
            raise e

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({'response': 'خطا: کلید API تنظیم نشده است.'})
    
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به زبان فارسی روان، صمیمی و با جزئیات کافی پاسخ بده: {user_message}"
        
        response = call_gemini_with_retry(prompt)
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        if "429" in str(e):
            return jsonify({'response': 'درخواست‌ها زیاده، لطفاً چند ثانیه صبر کن و دوباره بفرست.'})
        return jsonify({'response': 'خطایی رخ داد. دوباره امتحان کنید.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'کلید API تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        if action == "carbon":
            prompt = (
                "تحلیل کامل اثرات محیط‌زیستی این شئ را ارائه بده: "
                "۱. میزان تقریبی ردپای کربن. "
                "۲. شدت آلایندگی برای محیط زیست. "
                "۳. راهکار عملی برای کاهش اثرات مخرب آن."
            )
        else:
            prompt = (
                "یک تحلیل جامع و کاربردی برای این شئ ارائه بده: "
                "۱. ماهیت و کاربرد دقیق شئ. "
                "۲. جنس ساخت و مواد تشکیل‌دهنده. "
                "۳. روش صحیح بازیافت یا مدیریت پسماند. "
                "۴. زمان تخریب در طبیعت و تاثیر آن بر اکوسیستم."
            )

        if file:
            img = Image.open(file.stream)
            response = call_gemini_with_retry(prompt, image=img)
        else:
            response = call_gemini_with_retry(prompt)

        result_text = response.text if response.text else "تحلیل انجام شد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        if "429" in str(e):
            return jsonify({'analysis': 'سرور شلوغ است. لطفاً ۵ ثانیه صبر کنید و دوباره امتحان کنید.'})
        return jsonify({'analysis': 'خطا در تحلیل. دوباره تلاش کنید.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
