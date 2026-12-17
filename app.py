import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# تنظیمات جی‌مینای ۳.۵ فلش
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# آدرس دقیق برای مدل 3.5 Flash
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={GEMINI_API_KEY}"

def call_gemini(prompt_text):
    """ارسال سریع و مستقیم به مدل 3.5 Flash"""
    if not GEMINI_API_KEY:
        return "خطا: API Key تنظیم نشده است."
    
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}]
    }
    headers = {'Content-Type': 'application/json'}

    try:
        # استفاده از تایم‌اوت بسیار کم برای سرعت حداکثری
        response = requests.post(GEMINI_URL, json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
        elif response.status_code == 404:
            return "خطای مدل: مدل 3.5 پیدا نشد. لطفا مدل را در کد چک کنید."
        elif response.status_code == 401:
            return "خطای دسترسی: API Key اشتباه است."
        else:
            return f"خطای سرور: {response.status_code}"
    except Exception:
        return "خطای ارتباطی. دوباره تلاش کن."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        if not user_msg: return jsonify({'response': ''})

        # پرامپت کوتاه برای پاسخ‌های برق‌آسا
        prompt = f"Be extremely brief. Answer in Persian: {user_msg}"
        reply = call_gemini(prompt)
        return jsonify({'response': reply, 'reply': reply})
    except:
        return jsonify({'response': 'خطا در چت.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        if action == "carbon":
            prompt = "Briefly explain carbon footprint in Persian."
        else:
            prompt = "Briefly explain waste sorting in Persian."
            
        result = call_gemini(prompt)
        return jsonify({'analysis': result, 'result': result})
    except:
        return jsonify({'analysis': 'خطا در تحلیل.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
