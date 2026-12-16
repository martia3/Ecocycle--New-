import os
from google import genai # کتابخانه جدید طبق درخواست تو
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# تنظیمات کلاینت جدید
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# مدل دقیق 3.5 که تاکید داشتی
MODEL_NAME = 'gemini-3.5-flash'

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
        
        if not user_message or not client:
            return jsonify({'error': 'خطا در اتصال یا پیام خالی است.'}), 400

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        return jsonify({'reply': response.text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        if not client:
            return jsonify({'error': 'API Key یافت نشد.'}), 500

        img = Image.open(filepath)
        prompt = "این تصویر را برای بازیافت تحلیل کن و به فارسی بگو: 1. شیء چیست؟ 2. کاربرد؟ 3. مواد سازنده؟ 4. پیشنهاد بازیافت."
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, img]
        )
        return jsonify({'result': response.text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    """مسیر جداگانه برای دکمه کربن طبق خواسته تو"""
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        if not client:
            return jsonify({'error': 'API Key یافت نشد.'}), 500

        img = Image.open(filepath)
        prompt = "میزان ردپای کربن این پسماند را با واحد مربوطه به زبان فارسی و با دقت بالا اعلام کن."
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, img]
        )
        return jsonify({'result': response.text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
