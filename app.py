import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# تنظیمات جی‌مینای
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# انتخاب مدل - کتابخانه خودش مدیریت ورژن رو انجام میده
# اگر 3.5 فلش در منطقه شما در دسترس باشه، اینجا هندل میشه
model = genai.GenerativeModel('gemini-1.5-flash') 

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        if not user_msg: return jsonify({'response': ''})

        response = model.generate_content(f"Be brief. Answer in Persian: {user_msg}")
        reply = response.text.strip()
        return jsonify({'response': reply, 'reply': reply})
    except Exception as e:
        return jsonify({'response': 'خطای ارتباطی. دوباره تلاش کن.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        prompt = "Explain carbon footprint in Persian." if action == "carbon" else "Explain waste sorting in Persian."
        
        response = model.generate_content(prompt)
        result = response.text.strip()
        return jsonify({'analysis': result, 'result': result})
    except Exception:
        return jsonify({'analysis': 'خطا در تحلیل.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
