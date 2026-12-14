import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# تنظیم کلید API
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)

# استفاده از مدل‌های خالص و کلاسیک که قبلاً باهاشون پیروز شدیم
# این مدل‌ها دقیقاً همون‌هایی هستن که تو پروژه قبلی استفاده کردی
TEXT_MODEL_NAME = 'gemini-pro'
VISION_MODEL_NAME = 'gemini-pro-vision'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'پیام خالی است.'}), 400
        
        if not API_KEY:
            return jsonify({'error': 'API Key Not Found!'}), 500

        # فراخوانی مستقیم مدل کلاسیک متن
        model = genai.GenerativeModel(TEXT_MODEL_NAME)
        response = model.generate_content(user_message)
        
        return jsonify({'reply': response.text})
        
    except Exception as e:
        # اگر باز ارور داد، عین ارور رو برگردون تا بفهمیم مشکل از کجاست
        return jsonify({'error': f"Error: {str(e)}"})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری یافت نشد.'}), 400
        
        file = request.files['image']
        filepath = os.path.join('/tmp', 'analyze.jpg')
        file.save(filepath)

        if not API_KEY:
            return jsonify({'error': 'API Key Not Found!'}), 500

        # باز کردن تصویر
        img = Image.open(filepath)

        # فراخوانی مستقیم مدل کلاسیک Vision
        model = genai.GenerativeModel(VISION_MODEL_NAME)
        prompt = "Analyze this image for recycling: 1. What is it? 2. Use? 3. Material? 4. Recycling tip? (Answer in Persian)"
        
        # ارسال ترکیب متن و تصویر به مدل کلاسیک
        response = model.generate_content([prompt, img])
        
        return jsonify({'result': response.text})

    except Exception as e:
        return jsonify({'error': f"Error: {str(e)}"})
        
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
