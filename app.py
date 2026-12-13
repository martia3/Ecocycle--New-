import os
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# دریافت کلید از محیط Render
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("خطا: GEMINI_API_KEY در محیط سیستم تنظیم نشده است!")

genai.configure(api_key=GEMINI_API_KEY)

# تنظیمات سیستم برای پاسخ فارسی و بدون متن اضافه
SYSTEM_PROMPT = (
    "تو یک دستیار هوشمند هستی. "
    "قوانین حیاتی: "
    "۱. فقط و فقط به زبان فارسی پاسخ بده. "
    "۲. هیچ‌گونه تحلیل، فرآیند فکر کردن یا متن اضافی نمایش نده؛ مستقیماً پاسخ نهایی را بگو. "
    "۳. از انگلیسی استفاده نکن، مگر برای اصطلاحات فنی ضروری یا کدهای برنامه‌نویسی."
)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SYSTEM_PROMPT
)

# صفحه اصلی (اگر با مرورگر بازش کنی، یک صفحه ساده می‌بینی تا خطای Not Found ندهد)
@app.route('/')
def home():
    return "پروژه FecoCycle فعال است! برای چت از مسیر /chat استفاده کنید."

# مسیر چت (برای ارتباط با هوش مصنوعی)
@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    if not data or "message" not in data:
        return jsonify({"error": "لطفاً پیام بفرستید"}), 400
        
    user_message = data["message"]

    try:
        chat_session = model.start_chat(history=[])
        response = chat_session.send_message(user_message)
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
