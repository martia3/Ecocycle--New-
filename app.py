import os
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
from PIL import Image
import io

app = Flask(__name__)

# --- تنظیمات ---
# در Render حتماً باید در قسمت Environment Variables، کلید زیر را اضافه کنی
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("⚠️ WARNING: GEMINI_API_KEY is not set! AI features will not work.")

# راه اندازی کلاینت Gemini
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-1.5-flash"

# --- مسیرهای API ---

@app.route("/chat", methods=["POST"])
def chat():
    """مدیریت چت متنی با EcoCycle"""
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "پیام ارسال نشده است."}), 400

        user_message = data["message"]

        # ارسال درخواست به Gemini
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=f"You are EcoCycle, a smart waste assistant. Help the user with recycling and environment questions in Persian. User says: {user_message}"
        )

        return jsonify({"reply": response.text})

    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/analyze", methods=["POST"])
def analyze():
    """تحلیل تصویر (تشخیص زباله یا کربن)"""
    try:
        if 'image' not in request.files:
            return jsonify({"error": "تصویری یافت نشد."}), 400

        file = request.files['image']
        action = request.form.get("action", "analyze") # 'analyze' or 'carbon'

        # تبدیل فایل به فرمت قابل فهم برای PIL و Gemini
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))

        # تنظیم پرامپت بر اساس نوع اکشن
        if action == "carbon":
            prompt = "Analyze this image for carbon footprint or environmental impact. Be concise in Persian."
        else:
            prompt = "Identify the waste object in this image and tell me how to recycle it properly. Respond in Persian."

        # ارسال تصویر و متن به Gemini
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[prompt, img]
        )

        return jsonify({"result": response.text})

    except Exception as e:
        print(f"Analysis Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # اجرای محلی
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
