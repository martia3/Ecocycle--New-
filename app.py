import os
from flask import Flask, render_template, request, jsonify
from PIL import Image
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# تنظیم API Key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

# استفاده از مدل قدرتمند و همه‌کاره (Multimodal)
# این مدل هم متن رو می‌فهمه هم عکس رو.
MODEL_NAME = "gemini-1.5-flash" 

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': 'لطفاً پیامی وارد کنید.'}), 400

    try:
        if not GOOGLE_API_KEY:
            return jsonify({'response': 'خطا: API Key تنظیم نشده است.'})
            
        # برای چت فقط متن می‌فرستیم
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(user_message)
        
        return jsonify({'response': response.text})
        
    except Exception as e:
        return jsonify({'response': f'خطا در چت: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'تصویری یافت نشد.'}), 400

    file = request.files['image']
    
    try:
        if not GOOGLE_API_KEY:
            return jsonify({'error': 'API Key تنظیم نشده است.'})

        image = Image.open(file)
        
        # استفاده از همان مدل برای تحلیل تصویر
        model = genai.GenerativeModel(MODEL_NAME)
        
        prompt = (
            "Analyze this waste image and answer in Persian:\n"
            "1. What is this object?\n"
            "2. How to recycle it?\n"
            "3. Where is it used?\n"
            "4. What material is it made of?\n"
            "Also, estimate the carbon footprint in kg."
        )
        
        # ارسال ترکیب متن و عکس
        response = model.generate_content([prompt, image])
        
        return jsonify({
            'analysis': response.text,
            'carbon': "محاسبه شده توسط هوش مصنوعی"
        })

    except Exception as e:
        # اگر مدل flash ارور داد، سریعاً مدل vision رو تست می‌کنیم (Fallback)
        try:
            model_vision = genai.GenerativeModel("gemini-pro-vision")
            image = Image.open(file)
            response = model_vision.generate_content([prompt, image])
            return jsonify({
                'analysis': response.text,
                'carbon': "محاسبه شده توسط هوش مصنوعی"
            })
        except:
            return jsonify({'error': f'خطا در تحلیل تصویر: {str(e)}'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
