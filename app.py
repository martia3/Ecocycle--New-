import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# انتخاب مدل (بدون دستور سیستمی پیچیده که باعث گیج شدن مدل شود)
model = genai.GenerativeModel('gemini-1.5-flash')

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

        # --- ترفند نهایی برای حذف اضافه کاری‌ها ---
        # ما پیام کاربر را داخل یک قالب قرار می‌دهیم که مدل متوجه شود فقط جواب را می‌خواهیم
        wrapped_prompt = (
            f"Strict Instruction: You are a text-only machine. "
            f"Do NOT explain yourself. Do NOT show thinking. "
            f"Do NOT use markdown bullets like '*' for roles. "
            f"Just output the final conversational response to the following input.\n\n"
            f"User Input: {user_message}\n\n"
            f"Final Response (ONLY):"
        )

        response = model.generate_content(wrapped_prompt)
        reply_text = response.text.strip()

        # پاکسازی نهایی (اگر مدل باز هم لجبازی کرد)
        # حذف هر چیزی که بعد از "Final Response:" یا شبیه به آن آمده باشد
        if "Final Response:" in reply_text:
            reply_text = reply_text.split("Final Response:")[-1].strip()
        
        # حذف ستاره‌ها و علامت‌های اضافی که مدل‌ها معمولاً در تفکرشان استفاده می‌کنند
        for char in ["*", "#", "-", ">"]:
            reply_text = reply_text.replace(char, "")

        return jsonify({"reply": reply_text.strip()})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
