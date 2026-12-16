import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image
import io

app = Flask(__name__)

# تنظیمات محدودیت حجم فایل (۳۰ مگابایت)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None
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
            return jsonify({'response': 'خطا در ارتباط.'})
        
        prompt = f"تو دستیار EcoCycle هستی. به فارسی صمیمی پاسخ بده: {user_message}"
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        return jsonify({'response': response.text if response.text else "پاسخی دریافت نشد."})
    except Exception as e:
        return jsonify({'response': "خطا در ارتباط با هوش مصنوعی."})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        if not client:
            return jsonify({'analysis': 'خطا در تنظیمات سرور.'})

        # دریافت اکشن (analyze یا carbon)
        action = request.form.get('action', 'analyze')
        
        # دریافت فایل از FormData
        file = request.files.get('image')
        
        if not file:
            return jsonify({'analysis': 'لطفاً ابتدا یک عکس انتخاب یا ثبت کنید.'})

        # باز کردن تصویر با PIL
        img = Image.open(file.stream)

        if action == "carbon":
            prompt = "فقط میزان ردپای کربن این شیء را به صورت بسیار کوتاه و دقیق بنویس."
        else:
            prompt = (
                "با توجه به تصویر، خیلی سریع و دقیق این ۴ سوال را با فرمت شماره‌گذاری شده جواب بده: "
                "1- این شئ چیست؟ و کاربرد آن چیست؟ "
                "2- از چه موادی ساخته می‌شود؟ "
                "3- چگونه بازیافت می‌شود؟ "
                "4- چند سال طول می‌کشد تا در طبیعت از بین برود؟"
            )

        # ارسال عکس و پرامپت به مدل
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, img]
        )
        
        result_text = response.text if response.text else "تحلیل انجام نشد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        print(f"ERROR: {str(e)}")
        return jsonify({'analysis': f"خطا در پردازش: {str(e)}", 'result': "خطا."})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
