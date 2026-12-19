import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیم کلاینت گوگل
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت (متعادل و فوری) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'response': 'پیامی ارسال نشده است.'}), 400

        # پرامپت جدید: معرفی خود + پاسخ کامل اما سریع (بدون زیاده‌گویی بیخود)
        prompt = (
            f"تو دستیار هوشمند EcoCycle هستی. "
            f"بسیار بسیار سریع و فوری پاسخ بده. "
            f"در ابتدای گفتگو حتماً بگو: 'سلام! من دستیار هوشمند EcoCycle هستم.' "
            f"پاسخ کاربر را به صورت کامل، مفید و در حد یک پاراگراف کوتاه یا چند جمله بنویس (خیلی خلاصه نکن اما خیلی هم طولانی نکن). "
            f"سوال کاربر: {user_message}"
        )
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )
        return jsonify({'response': response.text.strip()})

    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({'response': 'خطایی رخ داد، لطفاً دوباره تلاش کنید.'}), 200

# --- بخش تحلیل تصویر (دقیق و تفکیک شده) ---
@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        action = request.form.get('action')
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری یافت نشد.'}), 200
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        # تفکیک دقیق دستورات برای جلوگیری از اشتباه مدل
        if action == 'carbon':
            # برای کربن فقط مقدار!
            prompt = "فقط و فقط میزان تخمینی ردپای کربن این شیء را به کیلوگرم CO2e بنویس. هیچ توضیح اضافه‌ای نده."
        else:
            # برای تحلیل کلی: ۴ سوال کامل و مفید
            prompt = (
                "این شیء را به صورت بسیار کامل و مفید تحلیل کن و دقیقاً به این ۴ مورد پاسخ بده: "
                "۱. نام و جنس دقیق شیء. "
                "۲. کاربردهای اصلی آن. "
                "۳. مواد تشکیل دهنده آن. "
                "۴. بهترین روش برای بازیافت یا دفع آن. "
                "پاسخ را با جزئیات مفید ارائه بده."
            )

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({'result': 'خطا در پردازش تصویر. لطفا دوباره تلاش کنید.'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
