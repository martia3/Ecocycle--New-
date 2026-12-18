import os
import json
import requests
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات اصلی
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-1.5-flash" # مدل پایدارتر و سریع‌تر

# مدیریت پوشه آپلود (در رندر از /tmp استفاده میکنیم)
UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت (متنی) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"
        
        payload = {
            "contents": [{"parts": [{"text": user_message}]}]
        }
        
        headers = {'Content-Type': 'application/json'}

        # افزایش Timeout به 60 ثانیه برای جلوگیری از قطع شدن در رندر
        response = requests.post(url, json=payload, headers=headers, timeout=60)

        if response.status_code == 200:
            result_json = response.json()
            reply_text = result_json['candidates'][0]['content']['parts'][0]['text'].strip()
            return jsonify({'reply': reply_text})
        elif response.status_code == 429:
            return jsonify({'reply': "محدودیت تعداد درخواست (Rate Limit). کمی صبر کنید."})
        else:
            return jsonify({'reply': f"خطای گوگل: {response.status_code}"})

    except requests.exceptions.Timeout:
        return jsonify({'reply': "زمان پاسخ‌دهی گوگل طول کشید. دوباره امتحان کنید."})
    except Exception as e:
        print(f"Error in chat: {str(e)}")
        return jsonify({'reply': "خطای سیستمی در ارتباط با هوش مصنوعی."})

# --- بخش تحلیل تصویر (آنالیز) ---
@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'فایلی ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        base64_image = encode_image(filepath)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"
        
        payload = {
            "contents": [{
                "parts": [
                    {"text": "این تصویر را تحلیل کن و در مورد بازیافت آن به فارسی بسیار کوتاه توضیح بده."},
                    {"inline_data": {"mime_type": "image/jpeg", "data": base64_image}}
                ]
            }]
        }

        response = requests.post(url, json=payload, timeout=60)

        if response.status_code == 200:
            data = response.json()
            result = data['candidates'][0]['content']['parts'][0]['text'].strip()
            return jsonify({'result': result})
        else:
            return jsonify({'result': f"خطا در تحلیل تصویر (کد: {response.status_code})"})
            
    except Exception as e:
        print(f"Error in analyze: {str(e)}")
        return jsonify({'result': 'خطا در پردازش تصویر.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

# --- بخش محاسبه کربن ---
@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'فایلی ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        base64_image = encode_image(filepath)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"
        
        payload = {
            "contents": [{
                "parts": [
                    {"text": "میزان ردپای کربن این پسماند را فقط با عدد و واحد آن به فارسی بنویس."},
                    {"inline_data": {"mime_type": "image/jpeg", "data": base64_image}}
                ]
            }]
        }

        response = requests.post(url, json=payload, timeout=60)

        if response.status_code == 200:
            data = response.json()
            result = data['candidates'][0]['content']['parts'][0]['text'].strip()
            return jsonify({'result': result})
        else:
            return jsonify({'result': f"خطا در محاسبه (کد: {response.status_code})"})
            
    except Exception as e:
        print(f"Error in carbon: {str(e)}")
        return jsonify({'result': 'خطا در محاسبه کربن.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    # برای اجرا روی سیستم خودت
    app.run(host='0.0.0.0', port=5000, debug=True)
