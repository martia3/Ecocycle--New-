import os
import logging

import google.generativeai as genai
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# کلید را در Render با همین نام در Environment تنظیم کن.
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("متغیر GEMINI_API_KEY در تنظیمات Render پیدا نشد.")

genai.configure(api_key=API_KEY)

SYSTEM_PROMPT = """
تو دستیار چت پروژه FecoCycle هستی.
پاسخ را فقط به زبان فارسی بنویس.
مستقیماً پاسخ نهایی را ارائه کن؛ تحلیل، روند فکرکردن یا دستورهای داخلی را ننویس.
از انگلیسی استفاده نکن، مگر برای کد یا اصطلاح فنیِ ضروری.
"""

# انتخاب خودکار یک مدل تولید متنِ در دسترس؛ مدل‌های صوتی و TTS رد می‌شوند.
def select_text_model():
    try:
        available_models = genai.list_models()
        candidates = []

        for model_info in available_models:
            name = getattr(model_info, "name", "")
            methods = getattr(model_info, "supported_generation_methods", [])

            if not name or "generateContent" not in methods:
                continue

            lowered = name.lower()
            if any(term in lowered for term in ("tts", "audio", "speech")):
                continue

            candidates.append(name)

        preferred = ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")

        for preferred_name in preferred:
            for candidate in candidates:
                if candidate.endswith(preferred_name):
                    return candidate

        if candidates:
            return candidates[0]

        raise RuntimeError("هیچ مدل متنیِ سازگار برای تولید پاسخ پیدا نشد.")

    except Exception:
        logging.exception("دریافت فهرست مدل‌های Gemini ناموفق بود.")
        raise

MODEL_NAME = select_text_model()
model = genai.GenerativeModel(
    model_name=MODEL_NAME,
    system_instruction=SYSTEM_PROMPT,
)

# صفحهٔ اصلیِ ظاهر موجود؛ فایل باید در پوشهٔ templates باشد.
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "درخواست باید به‌صورت JSON فرستاده شود."}), 400

    message = data.get("message")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "پیام خالی است."}), 400

    try:
        response = model.generate_content(
            message.strip(),
            generation_config={"temperature": 0.4},
        )
        answer = getattr(response, "text", None)

        if not answer:
            return jsonify({"error": "مدل پاسخ متنی برنگرداند."}), 502

        return jsonify({"response": answer.strip()}), 200

    except Exception:
        logging.exception("خطا هنگام دریافت پاسخ از Gemini.")
        return jsonify({"error": "دریافت پاسخ از هوش مصنوعی ناموفق بود."}), 502

if __name__ == "__main__":
    # برای اجرای محلی؛ Render با gunicorn اجرا می‌کند.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
