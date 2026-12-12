import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع فوق‌هوشمند برای پیدا کردن مدل متنی خالص
def get_best_available_model():
    try:
        available_models = genai.list_models()
        for m in available_models:
            # شرط اول: قابلیت تولید محتوا داشته باشد
            # شرط دوم: اسمش شامل tts یا audio نباشد (برای جلوگیری از خطای ۴۰۰)
            if 'generateContent' in m.supported_generation_methods:
                if 'tts' not in m.name.lower() and 'audio' not in m.name.lower():
                    print(f"SUCCESS! Found text model: {m.name}")
                    return m.name
        
    except Exception as e:
        print(f"Error finding model: {e}")
    
    return 'gemini-pro' # یک مدل امن برای حالت خطا

# پیدا کردن مدل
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
            f"Respond ONLY with the final text answer. "
            f"No thinking, no explanation, no labels.\n\n"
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
