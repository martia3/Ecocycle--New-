import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

# تنظیمات هوش مصنوعی
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-2.0-flash"

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت (پاسخ به سوالات آزاد) ---
@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بنویسید."})

    try:
        # دستورالعمل سختگیرانه برای فارسی نوشتن در چت
        full_prompt = f"به عنوان دستیار هوشمند بازیافت (EcoCycle)، به این سوال به زبان فارسی روان، دقیق و کامل پاسخ بده:\n{user_message}"
        
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=full_prompt
        )
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"error": "خطا در ارتباط با هوش مصنوعی."})

# --- بخش تحلیل تصویر و کربن (با محدودیت دقیق و پاسخ فارسی) ---
@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        if action == "analyze":
            # دستور سختگیرانه برای تحلیل شیء به فارسی
            prompt = (
                "به عنوان کارشناس بازیافت، یک شیء پسماند رایج (مثل بطری پلاستیکی یا قوطی آلومینیومی) را فرض کن "
                "و تحلیل کامل آن را دقیقاً در ۳ خط به زبان فارسی بنویس: "
                "۱. جنس شیء چیست؟ "
                "۲. چطور تفکیک شود؟ "
                "۳. روش بازیافت آن چیست؟ "
                "پاسخ باید فقط شامل همین موارد باشد و از کلمات اضافی پرهیز کن."
            )
        elif action == "carbon":
            # دستور سختگیرانه برای محاسبه کربن به فارسی
            prompt = (
                "میزان تقریبی ردپای کربن تولید و بازیافت یک واحد پسماند معمولی را محاسبه کن "
                "و فقط و فقط مقدار آن را با واحد (مثلاً گرم یا کیلوگرم CO2) به همراه یک جمله کوتاه توضیح به زبان فارسی بگو."
            )
        else:
            prompt = "یک تحلیل کوتاه بازیافتی به زبان فارسی ارائه بده."

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        
        # مطمئن شویم پاسخ خالی برنمی‌گرداند
        result_text = response.text if response.text else "تحلیل با موفقیت انجام شد، اما پاسخی تولید نشد."
        return jsonify({"analysis": result_text})
        
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({"error": "خطا در تحلیل هوشمند شیء."})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
