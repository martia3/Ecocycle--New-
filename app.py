import os
import requests
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024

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
    if not API_KEY:
        return "خطا: کلید API تنظیم نشده است."

    # اضافه کردن دستور سرعت و پاسخ کوتاه به پرامپت برای دریافت پاسخ آنی
    optimized_prompt = f"پاسخ بسیار کوتاه، مفید، سریع و به زبان فارسی بده: {prompt}"

    payload = {
        "contents": [{"parts": [{"text": optimized_prompt}]}]
    }

    if image_path:
        base64_image = encode_image(image_path)
        payload["contents"][0]["parts"].append({
            "inline_data": {"mime_type": "image/jpeg", "data": base64_image}
        })

    try:
        # تایم‌اوت مناسب برای سرعت بالا
        response = requests.post(GEMINI_URL, json=payload, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            return data['candidates'][0]['content']['parts'][0]['text'].strip()
        elif response.status_code == 503:
            return "سرور شلوغ است. لطفاً دوباره تلاش کنید."
        else:
            return f"خطا در ارتباط (کد: {response.status_code})"
            
    except requests.exceptions.Timeout:
        return "پاسخ طولانی شد. لطفاً دوباره امتحان کنید."
    except Exception:
        return "خطای ارتباطی رخ داد."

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

        reply = call_gemini_rest(user_message)
        return jsonify({'reply': reply})
    except Exception:
        return jsonify({'reply': 'خطا در پردازش.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        result = call_gemini_rest("این تصویر را برای بازیافت تحلیل کن: ۱. نام شیء ۲. مواد سازنده ۳. پیشنهاد بازیافت (خیلی خلاصه).", filepath)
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

        result = call_gemini_rest("میزان ردپای کربن این پسماند را به صورت تخمینی و خیلی خلاصه اعلام کن.", filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا در محاسبه.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
