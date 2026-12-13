import os
import logging
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# دریافت کلید
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("خطا: GEMINI_API_KEY در تنظیمات یافت نشد!")

genai.configure(api_key=API_KEY)

# دستور سیستمی برای فارسی‌سازی و جلوگیری از تحلیل
SYSTEM_PROMPT = (
    "You are a Persian assistant. "
    "Respond ONLY in Persian. "
    "Do not include any thoughts, reasoning, or English text in your response. "
    "Respond directly to the user's question."
)

# استفاده از مطمئن‌ترین مدل موجود
MODEL_NAME = "gemini-3.5-flash-lite"

model = genai.GenerativeModel(
    model_name=MODEL_NAME,
    system_instruction=SYSTEM_PROMPT,
)

@app.route("/", methods=["GET"])
def home():
    # اگر فایل templates/index.html را داری استفاده کن، وگرنه یک صفحه ساده باز کن
    try:
        return render_template("index.html")
    except:
        return "Server is running! Use /chat endpoint."

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)

    if not data or "message" not in data:
        return jsonify({"error": "درخواست نامعتبر است."}), 400

    user_message = data["message"]

    try:
        # شروع چت بدون پیچیدگی اضافی
        chat_session = model.start_chat(history=[])
        
        # ارسال مستقیم پیام
        response = chat_session.send_message(user_message)
        
        # استخراج متن پاسخ
        if response and response.text:
            answer = response.text.strip()
            return jsonify({"response": answer}), 200
        else:
            return jsonify({"error": "پاسخی دریافت نشد."}), 502

    except Exception as e:
        logging.error(f"Error during Gemini call: {e}")
        return jsonify({"error": f"خطای هوش مصنوعی: {str(e)}"}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
