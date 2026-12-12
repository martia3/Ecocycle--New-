import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع هوشمند برای پیدا کردن اولین مدل در دسترس
def get_best_available_model():
    try:
        # لیست کردن تمام مدل‌های موجود در اکانت تو
        available_models = genai.list_models()
        for m in available_models:
            # پیدا کردن مدلی که قابلیت تولید محتوا (generateContent) دارد
            if 'generateContent' in m.supported_generation_methods:
                print(f"Found working model: {m.name}")
                return m.name
    except Exception as e:
        print(f"Error finding model: {e}")
    
    # اگر هیچ‌کدام پیدا نشد، یک مدل پیش‌فرض (احتیاطی)
    return 'gemini-pro'

# پیدا کردن مدل به صورت خودکار هنگام شروع برنامه
MODEL_NAME = get_best_available_model()
model = genai.GenerativeModel(MODEL_NAME)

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

        # دستور برای حذف اضافه کاری‌ها
        wrapped_prompt = (
            f"Reply ONLY with the final answer. No thinking, no analysis, no labels.\n\n"
            f"User: {user_message}\n"
            f"Answer:"
        )

        response = model.generate_content(wrapped_prompt)
        reply_text = response.text.strip()

        # پاکسازی نهایی
        for char in ["*", "#", "-", ">", "Answer:", "User:"]:
            reply_text = reply_text.replace(char, "")

        return jsonify({"reply": reply_text.strip()})

    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
