import os
import threading
import io
import json

import google.generativeai as genai
from flask import Flask, jsonify, render_template, request
from PIL import Image

app = Flask(__name__)

# محدودیت حجم آپلود (۱۰ مگابایت)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
PREFERRED_MODEL = os.getenv("GEMINI_MODEL", "").strip()

SYSTEM_PROMPT = """
تو دستیار فارسی‌زبان پروژه EcoCycle هستی.
فقط به زبان فارسی پاسخ بده.
فقط پاسخ نهایی را بنویس؛ تحلیل، زنجیره فکر، مراحل استدلال،
برچسب‌هایی مثل Thinking و متن‌های اضافی را نمایش نده.
اگر پاسخ را نمی‌دانی، صادقانه و کوتاه بگو.
""".strip()

# پرامپت بسیار دقیق برای خروجی JSON
IMAGE_ANALYSIS_PROMPT = """
Analyze this image for waste categorization. 
Return ONLY a valid JSON object in Persian language with these keys:
"type" (category of object), 
"materials" (what it's made of), 
"usage" (what it's used for), 
"carbon" (numeric value for carbon footprint or 0).

Format: {"type": "...", "materials": "...", "usage": "...", "carbon": 0}
"""

MODEL_PREFERENCES = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]
_model_name = None
_model_lock = threading.Lock()

def _is_text_generation_model(model_info):
    name = getattr(model_info, "name", "") or ""
    name = name.lower()
    methods = getattr(model_info, "supported_generation_methods", []) or []
    methods = [str(method).lower() for method in methods]
    excluded_terms = ("embedding", "embed", "tts", "text-to-speech", "speech", "audio", "transcription", "live")
    if any(term in name for term in excluded_terms):
        return False
    return any("generatecontent" in method for method in methods)

def _discover_model():
    global _model_name
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set.")

    with _model_lock:
        if _model_name:
            return _model_name

        genai.configure(api_key=API_KEY)
        try:
            available_models = list(genai.list_models())
        except Exception as exc:
            raise RuntimeError("Failed to list models.") from exc

        usable = {}
        for model_info in available_models:
            if not _is_text_generation_model(model_info):
                continue
            name = getattr(model_info, "name", "") or ""
            name = name.removeprefix("models/").strip()
            if name:
                usable[name.lower()] = name

        if PREFERRED_MODEL:
            wanted = PREFERRED_MODEL.removeprefix("models/").lower()
            if wanted in usable:
                _model_name = usable[wanted]
                return _model_name

        for candidate in MODEL_PREFERENCES:
            if candidate.lower() in usable:
                _model_name = usable[candidate.lower()]
                return _model_name

        if usable:
            _model_name = sorted(usable.values())[0]
            return _model_name

        raise RuntimeError("No suitable model found.")

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/chat")
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(reply="", error="Invalid request."), 400

    user_message = data.get("message")
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify(reply="", error="Please enter a message."), 400

    try:
        model_name = _discover_model()
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_PROMPT,
        )
        response = model.generate_content(user_message.strip())
        reply = getattr(response, "text", "")
        if not reply.strip():
            return jsonify(reply="", error="Empty response from AI."), 502
        return jsonify(reply=reply.strip(), error=None), 200
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify(reply="", error="Error communicating with AI."), 502

@app.post("/analyze-image")
def analyze_image():
    if 'image' not in request.files:
        return jsonify(error="No image uploaded."), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify(error="No file selected."), 400

    try:
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))
        
        model_name = _discover_model()
        model = genai.GenerativeModel(model_name=model_name)
        
        response = model.generate_content([IMAGE_ANALYSIS_PROMPT, img])
        result_text = response.text.strip()
        
        # تلاش برای استخراج JSON اگر مدل متن اضافه‌ای فرستاده باشد
        start_idx = result_text.find('{')
        end_idx = result_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != 0:
            json_str = result_text[start_idx:end_idx]
            analysis_data = json.loads(json_str)
            return jsonify(analysis=analysis_data, error=None), 200
        else:
            return jsonify(analysis={"type": "نامشخص", "materials": "نامشخص", "usage": "نامشخص", "carbon": 0}, error=None), 200

    except Exception as e:
        print(f"Image analysis error: {str(e)}")
        return jsonify(error=f"Analysis error: {str(e)}"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
