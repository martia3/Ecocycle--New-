import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# تنظیم کلید API
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)
else:
    print("⚠️ ALERT: GEMINI_API_KEY is missing!")

# استفاده از مدل پایدار 1.5-flash (بهترین گزینه برای پایداری در رندر)
# اگر باز هم نشد، در مرحله بعد مدل را به 'gemini-pro' تغییر می‌دهیم
MODEL_NAME = 'gemini-1.5-flash' 
model = genai.GenerativeModel(MODEL_NAME)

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
            return jsonify({'error': 'API Key Not Found in Environment!'}), 500

        # تلاش برای گرفتن پاسخ
        response = model.generate_content(f"You are EcoCycle Assistant. Respond in Persian: {user_message}")
        
        # اگر پاسخ خالی بود
        if not response.text:
            return jsonify({'reply': "هوش مصنوعی پاسخی فرستاد اما متن خالی بود. احتمالاً مشکل از فیلتر است."})

        return jsonify({'reply': response.text})
        
    except Exception as e:
        # این بخش خیلی مهمه! ارور واقعی گوگل رو به جای "پاسخی دریافت نشد" می‌فرسته
        error_msg = str(e)
        print(f"FULL ERROR LOG: {error_msg}")
        return jsonify({'error': f"خطای گوگل: {error_msg}"})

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

        img = Image.open(filepath)
        prompt = "Analyze this image for recycling: 1. What is it? 2. Use? 3. Material? 4. Recycling tip? (Answer in Persian)"
        
        # مدل flash هم تصویر رو خیلی خوب میفهمه
        response = model.generate_content([prompt, img])
        
        return jsonify({'result': response.text})

    except Exception as e:
        error_msg = str(e)
        print(f"FULL ANALYZE ERROR: {error_msg}")
        return jsonify({'error': f"خطای تحلیل: {error_msg}"})
        
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
