import os
import requests
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
# کاهش حجم آپلود برای افزایش سرعت ارسال
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = 'gemini-3.5-flash'
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def call_gemini_fast(prompt, image_path=None):
    if not API_KEY:
        return "خطا در تنظیمات."

    # این پرامپت جادویی است: هم سرعت را بالا می‌برد و هم پاسخ را مفید نگه می‌دارد
    # ما از گوگل می‌خواهیم "مستقیم" و "بدون مقدمه" جواب بدهد
    optimized_prompt = f"Be extremely concise and direct. Answer in Persian. Answer this: {prompt}"

    payload = {
        "contents": [{"parts": [{"text": optimized_prompt}]}]
    }

    if image_path:
        base64_image = encode_image(image_path)
        payload["contents"][0]["parts"].append({
            "inline_data": {"mime_type": "image/jpeg", "data": base64_image}
        })

    try:
        # افزایش تایم‌اوت به ۴۰ ثانیه برای مدیریت عکس‌های سنگین در لبه تیغ
        response = requests.post(GEMINI_URL, json=payload, timeout=40)
        
        if response.status_code == 200:
            data = response.json()
            return data['candidates'][0]['content']['parts'][0]['text'].strip()
        elif response.status_code == 429:
            return "سرور شلوغ است. چند ثانیه صبر کن."
        else:
            return "خطای سیستمی."
            
    except requests.exceptions.Timeout:
        return "زمان پاسخ‌دهی زیاد بود. دوباره تلاش کن."
    except Exception:
        return "خطا."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'reply': 'پیامی بنویس.'})

        reply = call_gemini_fast(user_message)
        return jsonify({'reply': reply})
    except Exception:
        return jsonify({'reply': 'خطا.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'عکس نیست.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        # دستور بسیار مستقیم برای جلوگیری از "چرت و پرت" هوش مصنوعی
        result = call_gemini_fast("Identify object and recycling steps in 2 short lines.", filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'عکس نیست.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        # دستور مستقیم برای کربن
        result = call_gemini_fast("Carbon footprint amount in numbers only.", filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
