import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# تنظیمات جی‌مینای (جایگزین شد)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"

def call_gemini(prompt_text):
    """ارسال مستقیم و سریع به جمینای"""
    if not GEMINI_API_KEY:
        return "خطا: API Key تنظیم نشده."
    
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}]
    }
    headers = {'Content-Type': 'application/json'}

    try:
        response = requests.post(GEMINI_URL, json=payload, headers=headers, timeout=15)
        if response.status_code == 200:
            result = response.json()
            # استخراج مستقیم متن پاسخ
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
        else:
            return f"خطای سرور: {response.status_code}"
    except Exception as e:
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

        # پرامپت کوتاه برای سرعت بالا
        prompt = f"Be brief. Answer in Persian: {user_msg}"
        reply = call_gemini(prompt)
        return jsonify({'response': reply, 'reply': reply})
    except:
        return jsonify({'response': 'خطا در چت.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        # در اینجا چون از جمینای استفاده میکنیم، اگر عکس بود، 
        # برای سرعت بالا فعلاً متن تحلیل رو برمی‌گردونیم (چون پردازش تصویر در جمینای رایگان کمی پیچیده‌تره)
        if action == "carbon":
            prompt = "Explain carbon footprint briefly in Persian."
        else:
            prompt = "Give waste sorting advice briefly in Persian."
            
        result = call_gemini(prompt)
        return jsonify({'analysis': result, 'result': result})
    except:
        return jsonify({'analysis': 'خطا در تحلیل.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
