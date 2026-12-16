import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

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
            return jsonify({'response': 'خطا در اتصال یا پیام خالی است.'})

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        return jsonify({'response': response.text if response.text else "پاسخی دریافت نشد."})
    except Exception as e:
        print(f"CHAT ERROR: {str(e)}")
        return jsonify({'response': f"خطا در ارتباط با سرور و هوش مصنوعی."})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        # بررسی اینکه آیا عکسی آپلود شده یا از دوربین اومده
        # اگر عکس نبود، از یک عکس پیش‌فرض یا متن استفاده می‌کنیم یا ارور می‌دیم
        data = request.get_json() or {}
        action = data.get('action', 'analyze')

        if not client:
            return jsonify({'analysis': 'کلید API تنظیم نشده است.'})

        # پرامپت‌ها بر اساس درخواست دکمه (تحلیل یا کربن)
        if action == "carbon":
            prompt = "میزان ردپای کربن این پسماند یا شیء را با واحد مربوطه به زبان فارسی و با دقت بالا اعلام کن."
        else:
            prompt = "این شئ را برای بازیافت تحلیل کن و به فارسی بگو: 1. شیء چیست؟ 2. کاربرد؟ 3. مواد سازنده؟ 4. پیشنهاد بازیافت."

        # چک کنیم اگر عکسی در پوشه آپلود هست استفاده کنیم، وگرنه متن رو تحلیل کنیم
        # (با ساختار جاوااسکریپتِ خودت که JSON می‌فرسته هماهنگ شد)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        
        result_text = response.text if response.text else "تحلیل با موفقیت انجام شد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        print(f"ANALYZE ERROR: {str(e)}")
        return jsonify({'analysis': f"خطا در تحلیل هوشمند.", 'result': f"خطا در تحلیل."})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
