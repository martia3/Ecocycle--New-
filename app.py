import os
import google.generativeai as genai
from flask import Flask, request, jsonify

app = Flask(__name__)

# تنظیم کلید از محیط سیستم (Render)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("خطا: GEMINI_API_KEY یافت نشد!")

genai.configure(api_key=GEMINI_API_KEY)

# دستور سیستمی بسیار سخت‌گیرانه برای فارسی‌سازی کامل
SYSTEM_PROMPT = (
    "You are a Persian-only assistant. "
    "RULES: "
    "1. پاسخ فقط و فقط به زبان فارسی باشد. "
    "2. هیچ‌گونه متن انگلیسی، تحلیل درونی یا توضیحات اضافی (Chain of Thought) ارائه نده. "
    "3. مستقیماً به سوال پاسخ بده. "
    "4. از هرگونه کلمه غیرفارسی خودداری کن مگر در موارد فنی ضروری."
)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SYSTEM_PROMPT
)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    if not data or "message" not in data:
        return jsonify({"error": "پیام ارسال نشد"}), 400
    
    user_message = data["message"]

    try:
        # ایجاد نشست چت برای هر درخواست
        chat_session = model.start_chat(history=[])
        response = chat_session.send_message(user_message)
        
        # بازگرداندن فقط متن پاسخ
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
