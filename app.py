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

# روت چت متنی (با تاکید بر پاسخ فوق‌العاده سریع)
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'response': 'پیامی ارسال نشده است.'}), 400

        # تاکید شدید روی سرعت بالا به گوگل
        prompt = f"فقط و فقط خیلی خیلی خیلی خیلی سریع و کوتاه پاسخ بده: {user_message}"
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )
        return jsonify({'response': response.text})

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return jsonify({'response': 'سهمیه رایگان روزانه تمام شده است. فردا امتحان کن!'}), 200
        else:
            return jsonify({'response': 'خطا در ارتباط با سرور. لطفاً دوباره تلاش کنید.'}), 200

# روت تحلیل تصویر و کربن (فوق‌العاده سریع و مختصر)
@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        action = request.form.get('action')
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری یافت نشد.'}), 200
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        if action == 'carbon':
            prompt = "فقط و فقط خیلی خیلی خیلی خیلی سریع مقدار ردپای کربن را به کیلوگرم CO2e بنویس (توضیح اضافه ممنوع)."
        else:
            prompt = "فقط و فقط خیلی خیلی خیلی خیلی سریع در یک خط: ۱. نام و جنس ۲. کاربرد ۳. مواد ۴. بازیافت."

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return jsonify({'result': 'سهمیه روزانه تمام شده است.'}), 200
        else:
            return jsonify({'result': 'خطا در پردازش تصویر. لطفاً دوباره امتحان کنید.'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
