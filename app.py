import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

# کلید و مدل هوش مصنوعی (همون نسخه استانداردی که قبلاً جواب گرفتیم)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-1.5-flash"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بنویسید."})

    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=user_message
        )
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"error": "خطا در ارتباط با سرور."})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        if action == "analyze":
            prompt = "این شیء پسماند را تحلیل کن، جنس آن را بگو و روش بازیافت آن را به زبان فارسی کامل شرح بده."
        elif action == "carbon":
            prompt = "میزان ردپای کربن این پسماند را محاسبه کن و به زبان فارسی با واحد مربوطه اعلام کن."
        else:
            prompt = "درباره بازیافت این شیء توضیح بده."

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return jsonify({"analysis": response.text})
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({"error": "خطا در تحلیل هوشمند."})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
