import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io
import time

app = Flask(__name__)

# تنظیم کلید API و کلاینت گوگل جنرتیو AI
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

# روت چت متنی
# روت چت اصلاح شده برای جلوگیری از Timeout (بدون تغییر در ساختار بقیه کدها)
@app.route('/chat', methods=['POST'])
def chat():
    def generate():
        max_retries = 3  # حداکثر ۳ بار تلاش مجدد
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                data = request.get_json()
                user_message = data.get('message', '')
                
                responses = client.models.generate_content(
                    model='gemini-3.5-flash',
                    contents=user_message,
                    config={'stream': True}
                )

                for chunk in responses:
                    if chunk.text:
                        yield chunk.text
                return # اگر با موفقیت تموم شد، از حلقه خارج شو

            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    retry_count += 1
                    print(f"گوگل شلوغه، تلاش مجدد شماره {retry_count}...")
                    time.sleep(2)  # ۲ ثانیه صبر کن و دوباره تلاش کن
                else:
                    yield f"خطای غیرمنتظره: {str(e)}"
                    return
        
        yield "گوگل فعلاً خیلی شلوغه، لطفاً چند لحظه دیگه امتحان کن."

    return Response(generate(), mimetype='text/event-stream')
# روت تحلیل شئ (شامل نام، جنس، کاربرد و بازیافت)
@app.route('/analyze', methods=['POST'])
def analyze_object():
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        prompt = """
        این شیء را به‌دقت تحلیل کن و موارد زیر را به صورت واضح و ساختاریافته بنویس:
        ۱. نام شیء و جنس آن چیست؟
        ۲. کاربرد اصلی آن چیست؟
        ۳. تأثیر آن بر محیط زیست چگونه است؟
        ۴. روش صحیح بازیافت یا دفع آن چیست؟
        """

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        return jsonify({'result': response.text})
    except Exception as e:
        print(f"Error in analyze: {e}")
        return jsonify({'result': 'خطا در ارتباط با سرور یا پردازش تصویر.'}), 500

# روت محاسبه کربن
@app.route('/carbon', methods=['POST'])
def carbon_calculation():
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        prompt = """
        با توجه به تصویر این شیء، ردپای کربن (Carbon Footprint) آن را تخمین بزن.
        لطفاً ابتدا یک تحلیل کوتاه درباره وزن، جنس و فرآیند ساخت آن داشته باش، 
        و حتماً در **خط آخر** مقدار عددی تخمینی را به کیلوگرم CO2e (مثلاً: 0.12 kg CO2e) به صورت دقیق و متناسب با خود شیء بنویس.
        """

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        full_text = response.text.strip()
        return jsonify({'result': full_text})
    except Exception as e:
        print(f"Error in carbon: {e}")
        return jsonify({'result': 'خطا در محاسبه کربن.'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
