import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات هوش مصنوعی با کتابخانه استاندارد و پایدار
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# استفاده از مدل پایه که در همه جا هست
model = genai.GenerativeModel('gemini-1.5-flash')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بنویسید."})

    try:
        # ارسال مستقیم پیام
        response = model.generate_content(user_message)
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"response": "خطا در ارتباط با هوش مصنوعی. لطفاً دوباره تلاش کنید."})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or {}
    action = data.get('action')
    
    try:
        if action == "analyze":
            prompt = "تحلیل پسماند: جنس، روش تفکیک و بازیافت را به فارسی کوتاه و دقیق بگو."
        elif action == "carbon":
            prompt = "میزان ردپای کربن این پسماند را به فارسی کوتاه و با واحد بگو."
        else:
            prompt = "درباره بازیافت این توضیح بده."

        response = model.generate_content(prompt)
        return jsonify({"analysis": response.text})
    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({"error": "خطا در تحلیل هوشمند."})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
