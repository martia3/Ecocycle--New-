import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیم کلاینت گوگل با مدل gemini-3.5-flash
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

# روت چت متنی (بهینه شده برای پاسخ سریع و جلوگیری از Timeout)
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'پیامی ارسال نشده است.'}), 400

        # پرامپت کوتاه و صریح برای پاسخ‌دهی آنی
        prompt = f"به عنوان یک دستیار هوشمند زیست‌محیطی به این سوال پاسخ کوتاه و مفید بده: {user_message}"
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )
        return jsonify({'response': response.text})

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return jsonify({'error': '429: سهمیه رایگان روزانه تمام شده است. فردا امتحان کن!'}), 429
        elif "403" in error_msg:
            return jsonify({'error': '403: خطا در کلید API یا دسترسی.'}), 403
        else:
            return jsonify({'error': f'خطای سرور: {error_msg}'}), 500

# روت تحلیل تصویر و کربن (سبک و سریع)
@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        action = request.form.get('action')
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری یافت نشد.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        if action == 'carbon':
            # محاسبه سریع کربن
            prompt = "فقط و فقط میزان تخمینی ردپای کربن این شیء را به کیلوگرم CO2e بنویس (مثلاً: 0.2 kg CO2e). توضیح اضافه نده."
        else:
            # تحلیل سریع ۴ بندی
            prompt = "این شیء را سریع بررسی کن: ۱. نام و جنس ۲. کاربرد ۳. جنس مواد ۴. روش بازیافت."

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return jsonify({'error': '429: سهمیه روزانه تمام شده است. فردا برگرد!'}), 429
        elif "403" in error_msg:
            return jsonify({'error': '403: خطای دسترسی.'}), 403
        else:
            return jsonify({'error': f'خطا در پردازش تصویر: {error_msg}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
