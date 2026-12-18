import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image

app = Flask(__name__)

# --- تنظیمات کلید و کلاینت گوگل ---
API_KEY = os.getenv("GEMINI_API_KEY")

# استفاده از کتابخانه رسمی جدید google-genai
client = genai.Client(api_key=API_KEY)
MODEL_ID = "gemini-3.5-flash" # درخواست شده توسط شما

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت متنی (سریع و مستقیم) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        
        if not user_msg:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        # درخواست از مدل با دستور پاسخ سریع
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=f"لطفاً خیلی سریع، کوتاه و مستقیم به فارسی پاسخ بده: {user_msg}"
        )
        
        return jsonify({'reply': response.text.strip()})

    except Exception as e:
        err = str(e)
        if "429" in err:
            return jsonify({'reply': "خطای محدودیت درخواست (Rate Limit). لطفاً چند ثانیه صبر کنید."})
        elif "403" in err or "401" in err:
            return jsonify({'reply': "خطای احراز هویت: کلید API نامعتبر است."})
        else:
            return jsonify({'reply': f"خطا در ارتباط با هوش مصنوعی: {err}"})

# --- تحلیل تصویر (۴ سوال اصلی) ---
@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'فایل تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        # باز کردن تصویر با Pillow برای ارسال به گوگل
        img = Image.open(filepath)

        prompt = (
            "این تصویر پسماند را بررسی کن و به این ۴ سوال به صورت کوتاه و واضح پاسخ بده:\n"
            "1- این شئ چیست؟\n"
            "2- از چه موادی ساخته شده است؟\n"
            "3- کاربرد آن چیست؟\n"
            "4- چگونه بازیافت می‌شود؟"
        )

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[img, prompt]
        )

        return jsonify({'result': response.text.strip()})

    except Exception as e:
        return jsonify({'result': f"خطا در پردازش و تحلیل تصویر: {str(e)}"})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

# --- محاسبه کربن ---
@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'فایل تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        img = Image.open(filepath)

        prompt = "فقط میزان ردپای کربن حاصل از این پسماند را به صورت عدد و واحد (مثلاً 0.5 kg CO2) به فارسی بنویس. توضیحات اضافه نده."

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[img, prompt]
        )

        return jsonify({'result': response.text.strip()})

    except Exception as e:
        return jsonify({'result': f"خطا در محاسبه کربن: {str(e)}"})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
