import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید از محیط رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع هوشمند برای پیدا کردن مدل مخصوص متن (Text-only)
def get_text_model():
    try:
        available_models = genai.list_models()
        for m in available_models:
            if 'generateContent' in m.supported_generation_methods:
                # مدل‌های صوتی و عجیب را رد کن تا به خطا نخوریم
                if 'tts' in m.name.lower():
                    continue
                print(f"Targeting model: {m.name}")
                return m.name
    except Exception as e:
        print(f"Error searching models: {e}")
    
    # مدل پیش‌فرض مطمئن
    return 'gemini-1.5-flash'

# انتخاب مدل
model_name = get_text_model()
model = genai.GenerativeModel(model_name)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        response = model.generate_content(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
