import os
import threading

import google.generativeai as genai
from flask import Flask, jsonify, render_template, request


app = Flask(__name__)

# کلید را داخل کد ننویس؛ در Render به‌عنوان Environment Variable تنظیمش کن.
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# اختیاری: در Render می‌توانی GEMINI_MODEL را هم تنظیم کنی.
# اگر خالی باشد، برنامه مدل متنی مناسب را از فهرست مدل‌های در دسترس پیدا می‌کند.
PREFERRED_MODEL = os.getenv("GEMINI_MODEL", "").strip()

SYSTEM_PROMPT = """
تو دستیار فارسی‌زبان پروژه EcoCycle هستی.
فقط به زبان فارسی پاسخ بده.
فقط پاسخ نهایی را بنویس؛ تحلیل، زنجیره فکر، مراحل استدلال،
برچسب‌هایی مثل Thinking و متن‌های اضافی را نمایش نده.
اگر پاسخ را نمی‌دانی، صادقانه و کوتاه بگو.
""".strip()

# مدل‌هایی که در فهرست API وجود دارند، بر اساس اولویت بررسی می‌شوند.
MODEL_PREFERENCES = [
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]

_model_name = None
_model_lock = threading.Lock()


def _is_text_generation_model(model_info):
    """مدل‌های صوتی، TTS، embedding و مدل‌های نامناسب را رد می‌کند."""
    name = getattr(model_info, "name", "") or ""
    name = name.lower()

    methods = getattr(model_info, "supported_generation_methods", []) or []
    methods = [str(method).lower() for method in methods]

    excluded_terms = (
        "embedding",
        "embed",
        "tts",
        "text-to-speech",
        "speech",
        "audio",
        "transcription",
        "live",
    )

    if any(term in name for term in excluded_terms):
        return False

    # مدل باید صراحتاً از generateContent پشتیبانی کند.
    return any("generatecontent" in method for method in methods)


def _discover_model():
    """مدل متنیِ قابل‌استفاده را پیدا می‌کند؛ نتیجه را برای درخواست‌های بعدی نگه می‌دارد."""
    global _model_name

    if not API_KEY:
        raise RuntimeError("متغیر GEMINI_API_KEY در تنظیمات Render تنظیم نشده است.")

    with _model_lock:
        if _model_name:
            return _model_name

        genai.configure(api_key=API_KEY)

        try:
            available_models = list(genai.list_models())
        except Exception as exc:
            raise RuntimeError(
                "فهرست مدل‌های Gemini دریافت نشد. کلید API و دسترسی آن را بررسی کن."
            ) from exc

        usable = {}
        for model_info in available_models:
            if not _is_text_generation_model(model_info):
                continue

            name = getattr(model_info, "name", "") or ""
            name = name.removeprefix("models/").strip()

            if name:
                usable[name.lower()] = name

        # ابتدا مدل تنظیم‌شده در Render را امتحان می‌کنیم، اگر واقعاً قابل‌استفاده باشد.
        if PREFERRED_MODEL:
            wanted = PREFERRED_MODEL.removeprefix("models/").lower()
            if wanted in usable:
                _model_name = usable[wanted]
                return _model_name

        # سپس مدل‌های پیشنهادی را به ترتیب بررسی می‌کنیم.
        for candidate in MODEL_PREFERENCES:
            if candidate.lower() in usable:
                _model_name = usable[candidate.lower()]
                return _model_name

        # در نهایت هر مدل متنیِ قابل‌استفاده را انتخاب می‌کنیم.
        if usable:
            _model_name = sorted(usable.values())[0]
            return _model_name

        raise RuntimeError(
            "هیچ مدل متنیِ سازگار با تولید محتوا برای این کلید API پیدا نشد."
        )


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/chat")
def chat():
    # درخواست باید JSON معتبر داشته باشد.
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(reply="", error="درخواست نامعتبر است؛ بدنه باید JSON باشد."), 400

    user_message = data.get("message")
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify(reply="", error="لطفاً یک پیام بنویس."), 400

    if not API_KEY:
        app.logger.error("GEMINI_API_KEY تنظیم نشده است.")
        return jsonify(
            reply="",
            error="کلید Gemini در تنظیمات سرور تنظیم نشده است."
        ), 503

    try:
        model_name = _discover_model()

        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_PROMPT,
        )

        response = model.generate_content(user_message.strip())

        # بعضی پاسخ‌ها ممکن است به‌دلیل فیلتر ایمنی متن نداشته باشند.
        reply = getattr(response, "text", None)

        if not isinstance(reply, str) or not reply.strip():
            app.logger.warning(
                "Gemini پاسخ متنی خالی برگرداند. مدل انتخاب‌شده: %s",
                model_name,
            )
            return jsonify(
                reply="",
                error="مدل پاسخ متنی برنگرداند؛ لطفاً پیام را دوباره یا ساده‌تر بفرست."
            ), 502

        return jsonify(reply=reply.strip(), error=None), 200

    except Exception:
        # جزئیات داخلی و کلید API به مرورگر فرستاده نمی‌شود.
        app.logger.exception("خطا هنگام ارتباط با Gemini")
        return jsonify(
            reply="",
            error="ارتباط با هوش مصنوعی ناموفق بود. تنظیمات مدل و کلید API را در Render بررسی کن."
        ), 502


if __name__ == "__main__":
    # برای اجرای محلی؛ در Render از دستور gunicorn استفاده می‌شود.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
