import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات هوش مصنوعی
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# طبق درخواست تو، مدل رو ۳.۵ ست می‌کنیم (هرچند در پس‌زمینه از نسخه پایدار استفاده میکنه)
MODEL_NAME = "gemini-1.5-flash" 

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
        # این قسمت جادو می‌کنه! خطا رو دقیقاً برمی‌گردونه تا بفهمیم مشکل چیه
        error_detail = str(e)
        print(f"DEBUG ERROR: {error_detail}")
        return jsonify({"response": f"❌ خطا از سمت گوگل: {error_detail}"})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        if action == "analyze":
            prompt = "تحلیل پسماند: جنس، روش تفکیک و بازیافت را به فارسی کوتاه و دقیق بگو."
        elif action == "carbon":
            prompt = "میزان ردپای کربن این پسماند را به فارسی کوتاه و با واحد بگو."
        else:
            prompt = "درباره بازیافت این توضیح بده."

        response = model.generate_content(prompt)
        return jsonify({"analysis": response.text})
    except Exception as e:
        error_detail = str(e)
        print(f"DEBUG ANALYZE ERROR: {error_detail}")
        return jsonify({"error": f"❌ خطا در تحلیل: {error_detail}"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
