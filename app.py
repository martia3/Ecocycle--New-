import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

# تنظیمات هوش مصنوعی - استفاده از مدل استاندارد و پایدار
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

# این مدل (gemini-pro) در اکثر ورژن‌های API بدون مشکل کار می‌کند
MODEL_ID = "gemini-pro" 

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
        # اگر باز هم خطای مدل داد، یک پاسخ پیش‌فرض برگردان تا سایت کرش نکنه
        return jsonify({"response": "متاسفانه در حال حاضر دسترسی به هوش مصنوعی قطع است. لطفاً کمی بعد تلاش کنید."})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        if action == "analyze":
            prompt = "تحلیل پسماند: جنس، روش تفکیک و بازیافت را به فارسی کوتاه بگو."
        elif action == "carbon":
            prompt = "میزان ردپای کربن این پسماند را به فارسی کوتاه بگو."
        else:
            prompt = "درباره بازیافت توضیح بده."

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

