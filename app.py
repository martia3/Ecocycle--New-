import os
import json
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# --- تنظیمات ---
# حتماً مطمئن شو در تنظیمات Render، متغیر GEMINI_API_KEY رو درست ست کردی
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-1.5-flash" 

# پوشه آپلود
UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

def call_gemini_api(payload, timeout=45):
    """تابع اصلی برای ارتباط با گوگل با مدیریت خطای دقیق"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"
    headers = {'Content-Type': 'application/json'}
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=timeout)
        
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        elif response.status_code == 400:
            return {"success": False, "error": "درخواست اشتباه است (احتمالاً ساختار Payload مشکل دارد)."}
        elif response.status_code == 401:
            return {"success": False, "error": "کلید API نامعتبر است. لطفاً API Key را چک کنید."}
        elif response.status_code == 403:
            return {"success": False, "error": "دسترسی ممنوع شده (احتمالاً مشکل از آی‌پی یا محدودیت گوگل است)."}
        elif response.status_code == 404:
            return {"success": False, "error": "مدل یا آدرس API پیدا نشد (404)."}
        elif response.status_code == 429:
            return {"success": False, "error": "خیلی سریع درخواست فرستادی! کمی صبر کن (Rate Limit)."}
        else:
            return {"success": False, "error": f"خطای ناشناخته از سمت گوگل: {response.status_code}"}
            
    except requests.exceptions.Timeout:
        return {"success": False, "error": "زمان پاسخ‌دهی گوگل خیلی طول کشید (Timeout)."}
    except Exception as e:
        return {"success": False, "error": f"خطای داخلی سیستم: {str(e)}"}

@app.route('/')
def index():
    return render_template('index.html')

# --- چت متنی ---
@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json() if request.is_json else request.form
    user_msg = data.get('message', '').strip()
    
    if not user_msg:
        return jsonify({'reply': 'چیزی تایپ کنید!'})

    payload = {
        "contents": [{"parts": [{"text": user_msg}]}]
    }
    
    res = call_gemini_api(payload)
    
    if res["success"]:
        reply = res["data"]["candidates"][0]["content"]["parts"][0]["text"].strip()
        return jsonify({'reply': reply})
    else:
        return jsonify({'reply': res["error"]})

# --- تحلیل تصویر (۴ سوال اصلی) ---
@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری آپلود نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        import base64
        with open(filepath, "rb") as f:
            img_data = base64.b64encode(f.read()).decode('utf-8')

        payload = {
            "contents": [{
                "parts": [
                    {"text": "این تصویر را تحلیل کن و دقیقاً به این ۴ سوال پاسخ کوتاه و مفید بده:\n1- این شئ چیست؟\n2- از چه موادی ساخته شده است؟\n3- کاربرد آن چیست؟\n4- چگونه بازیافت می‌شود؟"},
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_data}}
                ]
            }]
        }
        
        res = call_gemini_api(payload)
        
        if filepath and os.path.exists(filepath): os.remove(filepath)

        if res["success"]:
            text = res["data"]["candidates"][0]["content"]["parts"][0]["text"].strip()
            return jsonify({'result': text})
        else:
            return jsonify({'result': res["error"]})

    except Exception as e:
        if filepath and os.path.exists(filepath): os.remove(filepath)
        return jsonify({'result': f"خطای تحلیل: {str(e)}"})

# --- محاسبه کربن ---
@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری آپلود نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        import base64
        with open(filepath, "rb") as f:
            img_data = base64.b64encode(f.read()).decode('utf-8')

        payload = {
            "contents": [{
                "parts": [
                    {"text": "فقط میزان کربن حاصل از این پسماند را به صورت عدد و واحد (مثلاً 0.5 kg CO2) به فارسی بنویس. بدون توضیح اضافه."},
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_data}}
                ]
            }]
        }
        
        res = call_gemini_api(payload)
        
        if filepath and os.path.exists(filepath): os.remove(filepath)

        if res["success"]:
            text = res["data"]["candidates"][0]["content"]["parts"][0]["text"].strip()
            return jsonify({'result': text})
        else:
            return jsonify({'result': res["error"]})

    except Exception as e:
        if filepath and os.path.exists(filepath): os.remove(filepath)
        return jsonify({'result': f"خطای محاسبه: {str(e)}"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
