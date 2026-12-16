import os
import google.generativeai as genai # تغییر این خط
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# تنظیمات API
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# استفاده از مدل 3.5
MODEL_NAME = 'gemini-1.5-flash' # در این کتابخانه، flash-lite با همین نام یا نسخه مشابه کار می‌کنه

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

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
            return jsonify({'error': 'کلید API تنظیم نشده است.'}), 500

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(prompt)
        
        if response.text:
            return jsonify({'reply': response.text})
        else:
            return jsonify({'reply': "پاسخی دریافت نشد."})
            
    except Exception as e:
        print(f"CHAT ERROR: {str(e)}")
        return jsonify({'error': f"خطا در ارتباط با هوش مصنوعی: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        if not API_KEY:
            return jsonify({'error': 'کلید API تنظیم نشده است.'}), 500

        # آماده‌سازی تصویر برای مدل
        img = Image.open(filepath)
        prompt = "این تصویر را برای بازیافت تحلیل کن و به فارسی بگو: 1. شیء چیست؟ 2. کاربرد؟ 3. مواد سازنده؟ 4. پیشنهاد بازیافت."
        
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content([prompt, img])
        
        return jsonify({'result': response.text})

    except Exception as e:
        print(f"ANALYZE ERROR: {str(e)}")
        return jsonify({'error': f"خطا در تحلیل تصویر: {str(e)}"}), 500
        
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
