import os
import requests
import time
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024

# تنظیمات کلید و مدل ۳.۵ فلش
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = 'gemini-3.5-flash'
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def call_gemini_rest(prompt, image_path=None):
    """تابع پایدار با سیستم تلاش مجدد برای جلوگیری از تایم‌اوت و خطای ۵۰۳"""
    if not API_KEY:
        return "خطا: کلید API تنظیم نشده است."

    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }

    if image_path:
        base64_image = encode_image(image_path)
        payload["contents"][0]["parts"].append({
            "inline_data": {"mime_type": "image/jpeg", "data": base64_image}
        })

    max_retries = 3
    for attempt in range(max_retries):
        try:
            # افزایش تایم‌اوت به ۴۵ ثانیه برای اطمینان کامل از پاسخ‌دهی گوگل
            response = requests.post(GEMINI_URL, json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text'].strip()
            
            elif response.status_code in [503, 429]:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return "سرورهای گوگل در حال حاضر شلوغ هستند. لطفاً یک لحظه دیگر تلاش کنید."
            else:
                return f"خطای ارتباط با هوش مصنوعی (کد: {response.status_code})"
                
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return "زمان پاسخگویی به پایان رسید. لطفاً دوباره تلاش کنید."
        except Exception as e:
            return "خطای غیرمنتظره‌ای در ارتباط رخ داد. لطفاً دوباره تلاش کنید."
            
    return "پاسخی دریافت نشد."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        reply = call_gemini_rest(prompt)
        return jsonify({'reply': reply})
    except Exception:
        return jsonify({'reply': 'خطا در پردازش پیام.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        prompt = "این تصویر را برای بازیافت تحلیل کن و به فارسی بگو: 1. شیء چیست؟ 2. کاربرد؟ 3. مواد سازنده؟ 4. پیشنهاد بازیافت."
        result = call_gemini_rest(prompt, filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا در پردازش تصویر.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        prompt = "میزان ردپای کربن این پسماند را با واحد مربوطه به زبان فارسی و با دقت بالا اعلام کن."
        result = call_gemini_rest(prompt, filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا در محاسبه کربن.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
