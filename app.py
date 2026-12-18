import os
import requests
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
# افزایش سقف حجم آپلود برای اطمینان از کارکرد درست عکس‌های باکیفیت
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = 'gemini-3.5-flash'
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

# مدیریت پوشه آپلود برای رندر و لوکال
UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def call_gemini_rest(prompt, image_path=None):
    if not API_KEY:
        return "خطا: کلید API تنظیم نشده است."

    # اضافه کردن دستور برای کوتاه و سریع بودن پاسخ (بسیار مهم برای سرعت)
    optimized_prompt = f"پاسخ بسیار کوتاه، مفید، سریع و به زبان فارسی بده: {prompt}"

    payload = {
        "contents": [{"parts": [{"text": optimized_prompt}]}]
    }

    if image_path:
        try:
            base64_image = encode_image(image_path)
            payload["contents"][0]["parts"].append({
                "inline_data": {"mime_type": "image/jpeg", "data": base64_image}
            })
        except Exception as e:
            return f"خطا در پردازش تصویر: {str(e)}"

    try:
        # افزایش تایم‌اوت به 50 ثانیه برای جلوگیری از قطع شدن ارتباط
        response = requests.post(GEMINI_URL, json=payload, timeout=50)
        
        if response.status_code == 200:
            data = response.json()
            if 'candidates' in data and len(data['candidates']) > 0:
                return data['candidates'][0]['content']['parts'][0]['text'].strip()
            else:
                return "هوش مصنوعی پاسخی پیدا نکرد."
        elif response.status_code == 429:
            return "سرور گوگل شلوغ است (محدودیت درخواست). لطفاً ۳۰ ثانیه صبر کنید و دوباره تلاش کنید."
        elif response.status_code == 503:
            return "خدمات گوگل موقتاً در دسترس نیست. لحظاتی دیگر تلاش کنید."
        else:
            return f"خطای سیستم (کد: {response.status_code})"
            
    except requests.exceptions.Timeout:
        # این همان پیامی بود که قبلاً می‌گفتی؛ حالا با افزایش زمان، کمتر رخ می‌دهد
        return "پردازش تصویر زمان زیادی برد. لطفاً دوباره تلاش کنید."
    except Exception as e:
        return f"خطای غیرمنتظره: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        reply = call_gemini_rest(user_message)
        return jsonify({'reply': reply})
    except Exception:
        return jsonify({'reply': 'خطا در ارتباط با چت.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        # پرامپت بسیار کوتاه برای سرعت حداکثری
        result = call_gemini_rest("تحلیل سریع: ۱. نام شیء ۲. مواد سازنده ۳. روش بازیافت. (خیلی کوتاه)", filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا در تحلیل تصویر.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        # پرامپت کوتاه برای سرعت
        result = call_gemini_rest("میزان ردپای کربن این پسماند را به صورت خیلی خلاصه و عددی اعلام کن.", filepath)
        return jsonify({'result': result})
    except Exception:
        return jsonify({'result': 'خطا در محاسبه کربن.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
