import os
from flask import Flask, request, jsonify, render_template
from google import genai
from google.genai import types
from PIL import Image
import io

app = Flask(__name__)

# --- پیکربندی اصلی ---
# حتماً مطمئن شو که API Key در محیط Render یا سیستم خودت ست شده باشه
API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY_HERE")
MODEL_NAME = "gemini-3.5-flash-lite" # مدل فوق سریع و حرفه‌ای

client = genai.Client(api_key=API_KEY)

# --- توابع کمکی ---

def get_ai_response(prompt, image_data=None):
    """
    تابع اصلی برای ارتباط با هوش مصنوعی. 
    هم برای چت (بدون عکس) و هم برای تحلیل (با عکس) استفاده میشه.
    """
    try:
        if image_data:
            # حالت تحلیل تصویر (Vision + Prompt)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    prompt,
                    types.Part.from_bytes(data=image_data, mime_type="image/jpeg")
                ]
            )
        else:
            # حالت چت معمولی (Text only)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
        
        return response.text
    except Exception as e:
        print(f"Error during AI generation: {e}")
        return f"خطای هوش مصنوعی: {str(e)}"

# --- مسیرهای اصلی (Routes) ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """مسیر مربوط به چت متنی"""
    data = request.json
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    # اضافه کردن دستورالعمل لحن به پیام کاربر (System Instruction)
    # اینجا به هوش مصنوعی میگیم که خیلی رسمی نباشه
    refined_prompt = f"Be friendly, casual, and direct. Don't be overly polite or formal. Answer this: {user_message}"
    
    ai_reply = get_ai_response(refined_prompt)
    return jsonify({"reply": ai_reply})

@app.route('/analyze', methods=['POST'])
def analyze():
    """مسیر مربوط به تحلیل تصویر (هم برای تحلیل شیء و هم کربن)"""
    if 'image' not in request.files:
        return jsonify({"error": "تصویری ارسال نشده است"}), 400
    
    file = request.files['image']
    image_bytes = file.read()
    
    # تشخیص اینکه کاربر چه چیزی می‌خواد (بر اساس پارامتر احتمالی یا context)
    # فعلاً اینجا فرض بر تحلیل کلی شیء است.
    prompt = "Analyze this object in detail. Identify what it is and its environmental impact. Keep it concise and professional."

    # اگر بخوای تفکیک دقیق‌تر کنی، می‌تونی یک پارامتر از فرانت‌اند بگیری
    # مثلاً اگر کاربر دکمه کربن رو زد، prompt رو عوض کنی.
    
    ai_result = get_ai_response(prompt, image_bytes)
    
    return jsonify({"result": ai_result})

# برای تفکیک دکمه تحلیل کربن (اگر بخواهی مستقیم از فرانت صدا بزنی)
@app.route('/analyze_carbon', methods=['POST'])
def analyze_carbon():
    if 'image' not in request.files:
        return jsonify({"error": "تصویری ارسال نشده است"}), 400
    
    file = request.files['image']
    image_bytes = file.read()
    prompt = "Calculate the approximate carbon footprint or environmental impact of this object. Provide a brief and scientific estimation."
    
    ai_result = get_ai_response(prompt, image_bytes)
    return jsonify({"result": ai_result})

if __name__ == '__main__':
    # در حالت توسعه از پورت 10000 استفاده کن که با Render همخوانی داشته باشه
    app.run(host='0.0.0.0', port=10000, debug=True)
