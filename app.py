import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

# محدودیت آپلود تا ۳۰ مگابایت
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# استفاده از مدل فوق‌سریع و دقیق 3.5
MODEL_NAME = 'gemini-3.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '').strip()
        
        if not user_message or not client:
            return jsonify({'response': 'خطا در ارتباط یا پیام خالی است.'})

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        # هماهنگ‌سازی کلید پاسخ با کدهای فرانت‌اند شما (response یا reply)
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        print(f"CHAT ERROR: {str(e)}")
        return jsonify({'response': "خطا در ارتباط با هوش مصنوعی.", 'reply': "خطا در ارتباط با هوش مصنوعی."})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        if not client:
            return jsonify({'analysis': 'کلید API تنظیم نشده است.', 'result': 'خطا در تنظیمات سرور.'})

        # بررسی اینکه آیا درخواست به صورت فرم (همراه عکس) آمده یا جیسون
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        # پرامپت‌ها دقیقاً مطابق خواسته‌ی شما
        if action == "carbon":
            prompt = "فقط میزان ردپای کربن حاصل از این شیء یا پسماند را به صورت کوتاه، صریح و با واحد مربوطه بنویس."
        else:
            prompt = (
                "با توجه به تصویر، خیلی سریع و دقیق این ۴ سوال را جواب بده: "
                "1- این شئ چیست؟ و کاربرد آن چیست؟ "
                "2- از چه موادی ساخته می‌شود؟ "
                "3- چگونه بازیافت می‌شود؟ "
                "4- چند سال طول می‌کشد تا در طبیعت از بین برود؟"
            )

        if file:
            img = Image.open(file.stream)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img]
            )
        else:
            # اگر عکس ارسال نشده بود، از متن پیش‌فرض استفاده کند
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

        result_text = response.text if response.text else "تحلیل با موفقیت انجام شد."
        # ارسال همزمان کلیدهای مختلف تا فرانت‌اند هرکدام را خواست بخواند
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        print(f"ANALYZE ERROR: {str(e)}")
        err_msg = f"خطا در پردازش هوشمند: {str(e)}"
        return jsonify({'analysis': err_msg, 'result': err_msg})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
