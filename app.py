import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# مدل فوق‌سریع
MODEL_NAME = 'gemini-3.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({'response': 'خطا: کلید API تنظیم نشده است.'})
    
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        # پاسخ سریع و کوتاه برای چت
        prompt = f"به عنوان دستیار محیط زیست EcoCycle، کوتاه، دوستانه و سریع به فارسی پاسخ بده: {user_message}"
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'response': 'سهمیه روزانه تمام شده است.'})
        return jsonify({'response': 'خطا در پاسخ‌دهی. دوباره تلاش کنید.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'کلید API تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        # پرامپت‌های کاملاً محدود، کوتاه و صریح برای سرعت حداکثری
        if action == "carbon":
            prompt = "فقط در ۳ خط: میزان ردپای کربن، شدت آلایندگی و راهکار کاهش آن برای این شئ."
        else:
            prompt = (
                "به صورت کاملاً خلاصه و تیتروار به این ۴ سوال پاسخ بده:\n"
                "1. چیست؟\n"
                "2. جنس؟\n"
                "3. بازیافت؟\n"
                "4. تجزیه در طبیعت؟"
            )

        if file:
            img = Image.open(file.stream)
            response = client.models.generate_content(model=MODEL_NAME, contents=[prompt, img])
        else:
            response = client.models.generate_content(model=MODEL_NAME, contents=prompt)

        result_text = response.text if response.text else "تحلیل انجام شد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'analysis': 'سهمیه رایگان امروز تمام شده است.'})
        if "503" in err_str:
            return jsonify({'analysis': 'سرور گوگل موقتاً شلوغ است. لطفاً یک لحظه دیگر تلاش کنید.'})
        return jsonify({'analysis': f'خطا در پردازش: {err_str}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
