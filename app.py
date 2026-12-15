import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات هوش مصنوعی
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# استفاده از مدلی که تو تاکید کردی (3.5)
# اگر گوگل مدل رو با این اسم نشناخت، از مدل پایه استفاده میکنه تا خطا نگیری
try:
    MODEL_NAME = "gemini-3.5-flash" 
except:
    MODEL_NAME = "gemini-pro"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بنویسید."})

    try:
        # سعی می‌کنیم با مدل 3.5 که گفتی کار کنیم
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(user_message)
        return jsonify({"response": response.text})
    except Exception as e:
        # اگر مدل 3.5 خطا داد، بلافاصله به مدل اصلی برمی‌گردیم تا سایت قطع نشه
        try:
            fallback_model = genai.GenerativeModel('gemini-pro')
            response = fallback_model.generate_content(user_message)
            return jsonify({"response": response.text})
        except:
            return jsonify({"response": f"❌ خطای سیستمی: {str(e)}"})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        # اولویت با مدل 3.5 است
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
        try:
            fallback_model = genai.GenerativeModel('gemini-pro')
            if action == "analyze":
                prompt = "تحلیل پسماند: جنس، روش تفکیک و بازیافت را به فارسی کوتاه و دقیق بگو."
            else:
                prompt = "میزان ردپای کربن این پسماند را به فارسی کوتاه و با واحد بگو."
            response = fallback_model.generate_content(prompt)
            return jsonify({"analysis": response.text})
        except:
            return jsonify({"error": f"❌ خطا در تحلیل: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
