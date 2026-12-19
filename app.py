import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیم کلاینت گوگل با مدل انتخابی شما
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

# روت چت متنی
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'پیامی ارسال نشده است.'}), 400

        # دستور به مدل برای پاسخ سریع و کامل
        prompt = f"لطفاً با سرعت بالا و به صورت بسیار کامل به این سوال پاسخ بده: {user_message}"
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )
        return jsonify({'response': response.text})

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return jsonify({'error': '429: سهمیه رایگان روزانه شما تمام شده است. لطفا فردا دوباره تلاش کنید.'}), 429
        elif "403" in error_msg:
            return jsonify({'error': '403: دسترسی به سرویس گوگل امکان‌پذیر نیست (مشکل در کلید API).'}), 403
        elif "404" in error_msg:
            return jsonify({'error': '404: مسیری پیدا نشد.'}), 404
        else:
            return jsonify({'error': f'خطای سرور: {error_msg}'}), 500

# روت تحلیل تصویر و محاسبه کربن (هماهنگ با sendAnalysisRequest)
@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        # دریافت اکشن از formData
        action = request.form.get('action')
        if 'image' not in request.files:
            return jsonify({'error': 'تصویری یافت نشد.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        if action == 'carbon':
            # دستور مخصوص دکمه کربن
            prompt = """
            با دقت بسیار بالا و سریع، فقط میزان تخمینی ردپای کربن این شیء را به کیلوگرم CO2e محاسبه کن. 
            فقط و فقط مقدار عددی و واحد آن را بنویس (مثلاً: 0.5 kg CO2e). هیچ توضیح اضافی نده!
            """
        else:
            # دستور مخصوص دکمه تحلیل شئ (default)
            prompt = """
            لطفاً با سرعت بالا و به صورت کامل به این ۴ سوال پاسخ بده:
            ۱- این شئ چیست؟
            ۲- در کجا کاربرد دارد؟
            ۳- از چه موادی تشکیل شده است؟
            ۴- چگونه بازیافت می‌شود؟
            """

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        # اگر اکشن کربن بود، مقدار را در کلید result قرار می‌دهیم تا جاوااسکریپت شما آن را بخواند
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        error_msg = str(e)
        # مدیریت خطاهای مختلف با پیام‌های مهربانانه
        if "429" in error_msg:
            return jsonify({'error': '429: سهمیه روزانه تمام شده است. فردا دوباره برگرد!'}), 429
        elif "403" in error_msg:
            return jsonify({'error': '403: خطا در دسترسی به سرویس.'}), 403
        elif "404" in error_msg:
            return jsonify({'error': '404: تصویر یافت نشد.'}), 404
        else:
            return jsonify({'error': f'متاسفانه خطایی رخ داد: {error_msg}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
