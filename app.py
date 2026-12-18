import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image

app = Flask(__name__)

# --- تنظیمات کلید و کلاینت گوگل ---
API_KEY = os.getenv("GEMINI_API_KEY")

# استفاده از کتابخانه رسمی گوگل و مدل درخواست شده (بدون تغییر)
client = genai.Client(api_key=API_KEY)
MODEL_ID = "gemini-3.5-flash"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت متنی (سریع و دوستانه) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        
        if not user_msg:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        # پرامپت با تأکید بر سرعت بالا
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=f"Respond extremely fast, short and in Persian: {user_msg}"
        )
        
        return jsonify({'reply': response.text.strip()})

    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return jsonify({'reply': 'سهمیه استفاده رایگان امروز به پایان رسیده است! لطفاً فردا دوباره امتحان کنید. 🌿'})
        else:
            return jsonify({'reply': 'سیستم در حال حاضر کمی شلوغ است. لطفاً چند لحظه دیگر تلاش کنید.'})

# --- تحلیل تصویر (۴ سوال اصلی و مجزا) ---
@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'فایل تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        img = Image.open(filepath)

        # پرامپت کاملاً مشخص برای ۴ سوال تحلیل تصویر
        prompt = (
            "خیلی سریع و کوتاه به این ۴ سوال پاسخ بده:\n"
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
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return jsonify({'result': 'سهمیه تحلیل تصویر برای امروز تمام شده است. لطفاً فردا مراجعه کنید! ♻️'})
        return jsonify({'result': 'پردازش تصویر زمان زیادی برد یا با خطا مواجه شد. لطفاً دوباره تلاش کنید.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

# --- محاسبه کربن (فقط میزان کربن و کاملاً مجزا از تحلیل) ---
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

        # پرامپت اختصاصی و سخت‌گیرانه برای اینکه فقط میزان کربن را بگوید
        prompt = "فقط و فقط میزان ردپای کربن حاصل از این پسماند را به صورت عدد و واحد (مثلاً 0.5 کیلوگرم CO2) به فارسی بنویس. هیچ توضیح اضافه یا متن دیگری نده."

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[img, prompt]
        )

        return jsonify({'result': response.text.strip()})

    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return jsonify({'result': 'سهمیه محاسبه کربن تمام شده است. فردا منتظرتان هستیم! 🌱'})
        return jsonify({'result': 'محاسبه ردپای کربن با خطا مواجه شد. لطفاً دوباره تلاش کنید.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
