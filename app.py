import os
import io
import json
import threading

import google.generativeai as genai
from flask import Flask, jsonify, render_template, request
from PIL import Image

app = Flask(__name__)

# محدودیت حجم آپلود (۱۰ مگابایت)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

# تنظیمات API
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
# اینجا مستقیماً از مدل پرو استفاده می‌کنیم
MODEL_NAME = "gemini-3.7-flash"

genai.configure(api_key=API_KEY)

SYSTEM_PROMPT = """
تو دستیار فارسی‌زبان پروژه EcoCycle هستی.
فقط به زبان فارسی پاسخ بده.
فقط پاسخ نهایی را بنویس؛ تحلیل، زنجیره فکر، مراحل استدلال،
برچسب‌هایی مثل Thinking و متن‌های اضافی را نمایش نده.
اگر پاسخ را نمی‌دانی، صادقانه و کوتاه بگو.
""".strip()

IMAGE_ANALYSIS_PROMPT = """
Analyze this image for waste categorization. 
Return ONLY a valid JSON object in Persian language with these keys:
"type" (category of object), 
"materials" (what it's made of), 
"usage" (what it's used for), 
"carbon" (numeric value for carbon footprint or 0).

Format: {"type": "...", "materials": "...", "usage": "...", "carbon": 0}
"""

# ایجاد مدل با دستورالعمل سیستم (System Instruction) برای چت
chat_model = genai.GenerativeModel(
    model_name=MODEL_NAME,
    system_instruction=SYSTEM_PROMPT
)

# ایجاد مدل برای تحلیل تصویر
vision_model = genai.GenerativeModel(model_name=MODEL_NAME)

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/chat")
def chat():
    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return jsonify(reply="", error="Invalid request format."), 400

    user_message = data.get("message")
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify(reply="", error="Please enter a valid message."), 400

    try:
        # ارسال پیام به مدل
        response = chat_model.generate_content(user_message.strip())
        
        if not response.text:
            return jsonify(reply="", error="Empty response from AI."), 502
            
        return jsonify(reply=response.text.strip(), error=None), 200
    except Exception as e:
        print(f"Chat Error: {str(e)}")
        return jsonify(reply="", error="Error communicating with AI."), 502

@app.post("/analyze-image")
def analyze_image():
    # چک کردن اینکه آیا فایل در درخواست هست یا نه
    if 'image' not in request.files:
        return jsonify(error="No image file provided in request."), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify(error="No file selected."), 400

    try:
        # خواندن تصویر
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))
        
        # ارسال عکس به مدل Vision
        response = vision_model.generate_content([IMAGE_ANALYSIS_PROMPT, img])
        result_text = response.text.strip()
        
        # تلاش برای استخراج JSON از دل متن (چون مدل‌ها گاهی توضیحات اضافه می‌ذارن)
        start_idx = result_text.find('{')
        end_idx = result_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != 0:
            json_str = result_text[start_idx:end_idx]
            analysis_data = json.loads(json_str)
            return jsonify(analysis=analysis_data, error=None), 200
        else:
            # اگر مدل JSON برنگرداند، یک ساختار پیش‌فرض می‌سازیم
            return jsonify(analysis={"type": "نامشخص", "materials": "نامشخص", "usage": "نامشخص", "carbon": 0}, error=None), 200

    except Exception as e:
        print(f"Image analysis error: {str(e)}")
        return jsonify(error=f"Analysis error: {str(e)}"), 500

if __name__ == "__main__":
    # برای اجرا روی Render از پورت محیطی استفاده می‌کنیم
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
