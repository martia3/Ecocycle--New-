import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید از محیط رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع هوشمند انتخاب مدل متنی (رد کردن مدل‌های صوتی و TTS)
def get_best_available_model():
    try:
        available_models = genai.list_models()
        for m in available_models:
            if 'generateContent' in m.supported_generation_methods:
                if 'tts' not in m.name.lower() and 'audio' not in m.name.lower():
                    return m.name
    except Exception as e:
        print(f"Error finding model: {e}")
    return 'gemini-pro'

MODEL_NAME = get_best_available_model()

# ۳. تنظیم دستور سیستمی برای اجبار به پاسخ فارسی و بدون فکر کردن
system_instruction = (
    "تو یک دستیار هوشمند هستی. "
    "فقط و فقط پاسخ نهایی را به زبان فارسی بده. "
    "به هیچ وجه مراحل فکر کردن، تحلیل، ترجمه، برچسب‌گذاری (مثل User یا Role) یا متن انگلیسی ننویس."
)

model = genai.GenerativeModel(
    model_name=MODEL_NAME,
    system_instruction=system_instruction
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = str(data.get("message", "")).strip()
        
        if not user_message:
            return jsonify({"error": "پیام خالی است"}), 400

        # ساختار پرامپت کاملاً فارسی و صریح
        prompt = (
            f"فقط پاسخ نهایی را به زبان فارسی بنویس. هیچ توضیح اضافه یا انگلیسی ننویس.\n\n"
            f"کاربر: {user_message}\n"
            f"پاسخ:"
        )

        response = model.generate_content(prompt)
        reply_text = getattr(response, "text", "").strip()

        # پاکسازی نهایی پیشگیرانه برای حذف کلمات اضافی احتمالی
        bad_prefixes = ["پاسخ:", "پاسخ نهایی:", "Response:", "Answer:", "User:"]
        for prefix in bad_prefixes:
            if reply_text.lower().startswith(prefix.lower()):
                reply_text = reply_text[len(prefix):].strip()

        if not reply_text:
            reply_text = "سلام! چطور می‌توانم کمکتان کنم؟"

        return jsonify({"reply": reply_text})

    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
