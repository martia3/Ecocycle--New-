import os
import time
from flask import Flask, render_template, request, jsonify
from PIL import Image
from google import genai
from google.genai import errors

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# دریافت کلید جمینای از متغیرهای رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# استفاده دقیق از مدل درخواستی شما: 3.5-flash
MODEL_ID = 'gemini-3.5-flash'

def call_gemini_with_retry(contents, retries=3, delay=2):
    """تابع کمکی برای مدیریت ارورهای 429 و تلاش مجدد خودکار"""
    if not client:
        return "خطا: کلید API جمینای در تنظیمات رندر تعریف نشده است."
    
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=contents
            )
            return response.text
        except errors.APIError as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                if attempt < retries - 1:
                    time.sleep(delay * (attempt + 1)) # صبر کردن تصاعدی برای رد شدن از محدودیت
                    continue
            return f"خطا در ارتباط با هوش مصنوعی: {str(e)}"
        except Exception as e:
            return f"خطای ناشناخته: {str(e)}"
    return "سهمیه درخواست‌ها موقتاً به پایان رسیده است. لطفاً چند لحظه دیگر دوباره تلاش کنید."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        prompt = f"تو دستیار هوشمند محیط‌زیست اپلیکیشن EcoCycle هستی. به زبان فارسی روان و صمیمی پاسخ بده: {user_message}"
        
        reply_text = call_gemini_with_retry(prompt)
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        return jsonify({'response': f'خطا: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')
        
        if action == "carbon":
            prompt = "یک تحلیل جامع درباره ردپای کربن، میزان انتشار گازهای گلخانه‌ای و راه‌های کاهش آن به زبان فارسی ارائه بده."
        else:
            prompt = "این تصویر پسماند را تحلیل کن: جنس آن چیست، چقدر طول می‌کشد در طبیعت تجزیه شود، و روش بازیافت صحیح آن به زبان فارسی چیست؟"

        contents = [prompt]
        
        if file:
            try:
                image = Image.open(file)
                contents.append(image)
            except Exception as img_err:
                return jsonify({'analysis': 'خطا در پردازش تصویر: فرمت تصویر نامعتبر است.'})

        result_text = call_gemini_with_retry(contents)
        return jsonify({'analysis': result_text, 'result': result_text})
        
    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل تصویر: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
