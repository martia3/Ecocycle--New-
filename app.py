import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. گرفتن کلید امنیتی از تنظیمات رندر (امن و حرفه‌ای)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# ۲. تنظیم کردن گوگل با آن کلید
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Error: GEMINI_API_KEY not found! Make sure to set it in Render settings.")

# ۳. تعریف مدلmodel = genai.GenerativeModel('gemini-pro')
model = genai.GenerativeModel('gemini-pro')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        # ارسال پیام به هوش مصنوعی
        response = model.generate_content(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
