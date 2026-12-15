import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات کلید و اتصال به گوگل
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# استفاده دقیق از مدل 3.5 که درخواست کردی
MODEL_NAME = "gemini-3.5-flash"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بنویسید."})

    try:
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(user_message)
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"response": f"خطا در ارتباط با هوش مصنوعی: {str(e)}"})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        if action == "analyze":
            prompt = "تحلیل پسماند: جنس، روش تفکیک و بازیافت را به فارسی روان و دقیق شرح بده."
        elif action == "carbon":
            prompt = "میزان ردپای کربن این پسماند را با واحد مربوطه به زبان فارسی اعلام کن."
        else:
            prompt = "درباره بازیافت این شیء توضیح بده."

        response = model.generate_content(prompt)
        return jsonify({"analysis": response.text})
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({"error": f"خطا در تحلیل: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
