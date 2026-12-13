import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# خواندن کلید API از محیط رندر
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)
else:
    print("⚠️ هشدار: GEMINI_API_KEY تنظیم نشده است!")

# استفاده از مدل حرفه‌ای و قدرتمند Gemini 1.5 Pro برای تحلیل دقیق متن و تصویر
model = genai.GenerativeModel('gemini-1.5-pro')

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
            return jsonify({'error': 'کلید API در تنظیمات سرور یافت نشد.'}), 500

        # پرامپت اختصاصی برای دستیار هوشمند محیط زیست EcoCycle
        prompt = (
            "تو دستیار هوشمند، حرفه‌ای و علمی محیط‌زیست و بازیافت سامانه EcoCycle هستی. "
            "به زبان فارسی روان، دقیق و صمیمی پاسخ بده. "
            f"سوال کاربر: {user_message}"
        )
        
        response = model.generate_content(prompt)
        return jsonify({'reply': response.text})
        
    except Exception as e:
        return jsonify({'error': f"خطا در هوش مصنوعی: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'فایلی انتخاب نشده است.'}), 400

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'target_image.jpg')
        file.save(filepath)

        if not API_KEY:
            return jsonify({'error': 'کلید API در تنظیمات سرور یافت نشد.'}), 500

        # باز کردن تصویر با PIL
        img = Image.open(filepath)

        # پرامپت دقیق برای پاسخ به ۴ سوال کلیدی شما با مدل پرو
        prompt = """
        این تصویر را با دقت بسیار بالا تحلیل کن و پاسخ را دقیقاً به زبان فارسی و با ساختار زیر ارائه بده:
        1️⃣ این شیء چیست؟
        2️⃣ کاربرد آن چیست؟
        3️⃣ در کجا استفاده می‌شود؟
        4️⃣ از چه موادی ساخته شده است؟
        همچنین در پایان یک پیشنهاد کاربردی برای بازیافت یا کاهش ردپای کربن آن بنویس.
        """

        # ارسال همزمان تصویر و پرامپت به جمینای پرو
        response = model.generate_content([prompt, img])
        
        return jsonify({'result': response.text})

    except Exception as e:
        return jsonify({'error': f"خطای تحلیل تصویر: {str(e)}"}), 500
        
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
