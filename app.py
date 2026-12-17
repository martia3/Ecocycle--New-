import os
import requests
import base64
from flask import Flask, render_template, request, jsonify
from PIL import Image
import io

app = Flask(__name__)

# تنظیمات کلید و مدل
API_KEY = os.getenv("GEMINI_API_KEY")
# استفاده از مدل 3.5 فلش از طریق REST API
MODEL_NAME = 'gemini-3.5-flash'
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def encode_image(image_path):
    """تبدیل تصویر به Base64 برای ارسال از طریق HTTPS"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def call_gemini_rest(prompt, image_path=None):
    """تابع اصلی که از پروتکل HTTPS استفاده می‌کند (بدون gRPC)"""
    if not API_KEY:
        return "خطا: API Key تنظیم نشده است."

    # ساخت بدنه درخواست بر اساس استاندارد REST API گوگل
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    # اگر تصویر وجود داشت، آن را به ساختار درخواست اضافه کن
    if image_path:
        base64_image = encode_image(image_path)
        payload["contents"][0]["parts"].append({
            "inline_data": {
                "mime_type": "image/jpeg",
                "data": base64_image
            }
        })

    try:
        # ارسال درخواست HTTP POST ساده
        response = requests.post(GEMINI_URL, json=payload, timeout=25)
        if response.status_code == 200:
            data = response.json()
            return data['candidates'][0]['content']['parts'][0]['text']
        else:
            return f"Error from Google: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Connection Error: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'error': 'پیام خالی است.'}), 400

        prompt = f"تو دستیار هوشمند EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        reply = call_gemini_rest(prompt)
        return jsonify({'reply': reply, 'reply': reply})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        prompt = "این تصویر را برای بازیافت تحلیل کن و به فارسی بگو: 1. شیء چیست؟ 2. کاربرد؟ 3. مواد سازنده؟ 4. پیشنهاد بازیافت؟"
        result = call_gemini_rest(prompt, filepath)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        prompt = "میزان ردپای کربن این پسماند را با واحد مربوطه به زبان فارسی و با دقت بالا اعلام کن."
        result = call_gemini_rest(prompt, filepath)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
