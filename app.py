import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات مستقیم برای استفاده از پروتکل HTTPS (REST API)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# این آدرس مستقیماً از طریق HTTPS به گوگل متصل می‌شود
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={GEMINI_API_KEY}"

def call_gemini_via_https(prompt_text):
    """استفاده از پروتکل HTTPS به جای gRPC برای جلوگیری از تایم‌اوت رندر"""
    if not GEMINI_API_KEY:
        return "Error: API Key missing."
    
    # ساختار دقیق بدنه درخواست برای REST API گوگل
    payload = {
        "contents": [{
            "parts": [{"text": prompt_text}]
        }]
    }
    headers = {'Content-Type': 'application/json'}

    try:
        # استفاده از timeout کوتاه برای اینکه اگر گوگل کند بود، رندر ما را نکشد
        response = requests.post(GEMINI_URL, json=payload, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            # استخراج متن از ساختار JSON گوگل
            return data['candidates'][0]['content']['parts'][0]['text'].strip()
        else:
            return f"Google API Error: {response.status_code}"
            
    except requests.exceptions.Timeout:
        return "Error: Request timed out (HTTPS timeout)."
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        # دریافت پیام از کاربر
        user_data = request.get_json() if request.is_json else request.form
        user_msg = user_data.get('message', '').strip()
        
        if not user_msg:
            return jsonify({'response': ''})

        # دستور به مدل برای پاسخ کوتاه و فارسی
        prompt = f"Answer briefly in Persian: {user_msg}"
        reply = call_gemini_via_https(prompt)
        
        return jsonify({'response': reply, 'reply': reply})
    except Exception as e:
        return jsonify({'response': f'Error: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        # پرامپت‌های ساده برای تست تحلیل
        prompt = "Explain carbon footprint briefly in Persian." if action == "carbon" else "Explain waste sorting briefly in Persian."
        
        result = call_gemini_via_https(prompt)
        return jsonify({'analysis': result, 'result': result})
    except Exception as e:
        return jsonify({'analysis': f'Error: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
