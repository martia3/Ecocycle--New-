import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

# تنظیمات هوش مصنوعی - مدل 3.5 طبق دستور شما
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-3.5-flash"

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش اول: فقط چت کردن ---
@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً چیزی بنویسید."})

    try:
        # این بخش فقط و فقط برای چت است
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=user_message
        )
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"error": "خطا در چت با مدل 3.5"})

# --- بخش دوم: فقط تحلیل تصویر ---
@app.route('/analyze', methods=['POST'])
def analyze():
    action = request.json.get('action')
    
    try:
        if action == "analyze":
            # دستور بسیار محدود برای اینکه فقط تحلیل کند
            prompt = "فقط و فقط این شیء را تحلیل کن و بگو چیست و چطور بازیافت شود. کوتاه بنویس."
        elif action == "carbon":
            # دستور بسیار محدود برای کربن
            prompt = "فقط و فقط میزان تقریبی ردپای کربن این شیء را به عدد و واحد مشخص بگو. خیلی کوتاه."
        else:
            return jsonify({"error": "اکشن نامعتبر"})

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        
        # برگرداندن پاسخ به کادر مربوط به خودش
        return jsonify({"analysis": response.text})
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({"error": "خطا در بخش تحلیل"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
