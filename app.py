import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. استفاده از مدل پایدار gemini-pro که مشکل 404 ندارد
model = genai.GenerativeModel('gemini-pro')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message")
        
        if not user_message:
            return jsonify({"error": "No message"}), 400

        # ترفند برای حذف اضافه کاری‌ها در مدل gemini-pro
        wrapped_prompt = (
            f"Respond directly to this message. "
            f"Do NOT include any thinking, reasoning, or labels. "
            f"Just the answer.\n\n"
            f"User: {user_message}\n"
            f"Response:"
        )

        response = model.generate_content(wrapped_prompt)
        reply_text = response.text.strip()

        # پاکسازی نهایی
        for char in ["*", "#", "-", ">", "Response:", "User:"]:
            reply_text = reply_text.replace(char, "")

        return jsonify({"reply": reply_text.strip()})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
