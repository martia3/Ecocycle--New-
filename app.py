import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# تنظیمات کلید و اتصال به گوگل
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# استفاده اختصاصی و مستقیم از مدل 3.5 Flash
model = genai.GenerativeModel('gemini-3.5-flash')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        if not user_msg: return jsonify({'response': ''})

        # ارسال درخواست به مدل 3.5
        response = model.generate_content(f"Be brief and clear. Answer in Persian: {user_msg}")
        reply = response.text.strip()
        return jsonify({'response': reply, 'reply': reply})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({'response': 'خطا در ارتباط با هوش مصنوعی. دوباره تلاش کن.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        prompt = "Briefly explain carbon footprint in Persian." if action == "carbon" else "Briefly explain waste sorting in Persian."
        
        response = model.generate_content(prompt)
        result = response.text.strip()
        return jsonify({'analysis': result, 'result': result})
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({'analysis': 'خطا در تحلیل تصویر یا داده.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
