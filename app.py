import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

# کلید و مدل هوش مصنوعی (استفاده از مدل واقعی و قدرتمند 2.0)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
# نام مدل واقعی گوگل که قطعی کار می‌کنه
MODEL_ID = "gemini-2.0-flash"

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت ---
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
        return jsonify({"error": "خطا در ارتباط با هوش مصنوعی."})

# --- بخش تحلیل و کربن ---
@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        if action == "analyze":
            prompt = "فقط و فقط یک شیء فرضی پسماند را تحلیل کن، بگو جنس آن چیست و چطور بازیافت می‌شود. خیلی کوتاه."
        elif action == "carbon":
            prompt = "فقط و فقط میزان تقریبی ردپای کربن تولید پسماند را به عدد و واحد مشخص بگو. خیلی کوتاه."
        else:
            prompt = "یک تحلیل کوتاه بازیافتی ارائه بده."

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
