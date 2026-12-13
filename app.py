import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from PIL import Image
import io

app = Flask(__name__)

# --- تنظیمات هوش مصنوعی ---
# حتماً این کلید رو در Render یا سیستم خودت ست کن
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-pro')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    try:
        # ارسال متن به Gemini
        response = model.generate_content(user_message)
        return jsonify({"status": "success", "reply": response.text})
    except Exception as e:
        return jsonify({"status": "error", "reply": str(e)})

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({"status": "error", "reply": "فایلی پیدا نشد!"})
    
    file = request.files['image']
    
    # بررسی حجم فایل (باید کمتر از 50 مگابایت باشه)
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    if file_size > 50 * 1024 * 1024:
        return jsonify({"status": "error", "reply": "حجم فایل بیش از حد مجاز (50MB) است!"})
    
    file.seek(0) # بازگشت به ابتدای فایل برای خواندن

    try:
        img = Image.open(file.stream)
        
        # پرامپت اختصاصی برای تحلیل EcoCycle
        prompt = (
            "You are an expert environmental scientist. Analyze this image and provide: "
            "1. What is this object? "
            "2. What materials is it made of? "
            "3. What are its main uses? "
            "4. How should it be recycled or disposed of correctly? "
            "Please answer in Persian clearly and concisely."
        )
        
        response = model.generate_content([prompt, img])
        return jsonify({"status": "success", "reply": response.text})
    
    except Exception as e:
        return jsonify({"status": "error", "reply": f"خطا در تحلیل: {str(e)}"})

if __name__ == '__main__':
    # برای اجرا در سیستم خودت
    app.run(debug=True, host='0.0.0.0', port=5000)
