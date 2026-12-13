import os
import google.generativeai as genai
from flask import Flask, request, jsonify

app = Flask(__name__)

# تنظیم کلید از طریق محیط سیستم (برای امنیت در Render)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("خطا: GEMINI_API_KEY در محیط سیستم یافت نشد!")

genai.configure(api_key=GEMINI_API_KEY)

# دستورات سیستمی برای کنترل رفتار مدل
SYSTEM_PROMPT = (
    "تو یک دستیار هوشمند هستی. "
    "قوانین حیاتی: "
    "۱. فقط و فقط به زبان فارسی پاسخ بده. "
    "۲. هیچ‌گونه تحلیل، فرآیند فکر کردن یا متن اضافی نمایش نده؛ مستقیماً پاسخ نهایی را بگو. "
    "۳. از انگلیسی استفاده نکن، مگر برای اصطلاحات فنی ضروری یا کدهای برنامه‌نویسی. "
    "۴. پاسخ‌ها باید کوتاه، دقیق و کاربردی باشند."
)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SYSTEM_PROMPT
)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        # ارسال پیام به مدل
        chat_session = model.start_chat(history=[])
        response = chat_session.send_message(user_message)
        
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
