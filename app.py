import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# استفاده از مدل Flash برای سرعت حداکثری در چت و تحلیل
MODEL_NAME = 'gemini-3.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({'response': 'خطا: کلید API تنظیم نشده است.'})
    
    try:
        # اضافه کردن قابلیت خواندن از هر فرمتی (JSON یا Form Data) برای جلوگیری از خطا
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        # پرامپت بسیار سبک برای سرعت فوق‌العاده
        prompt = f"پاسخ بسیار کوتاه، سریع و صمیمی به فارسی: {user_message}"
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        err_str = str(e)
        print(f"Chat Error: {err_str}") # چاپ خطا در کنسول برای عیب‌یابی
        if "429" in err_str:
            return jsonify({'response': 'سهمیه تمام شده. کمی صبر کن.'})
        return jsonify({'response': 'خطای ارتباطی. دوباره بفرست.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'کلید API تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        # همان پرامپت‌های فوق‌سریع قبلی
        if action == "carbon":
            prompt = "فقط در ۳ خط: میزان ردپای کربن، شدت آلایندگی و راهکار کاهش آن برای این شئ."
        else:
            prompt = (
                "خیلی کوتاه و تیتروار: \n"
                "1. چیست؟\n"
                "2. جنس؟\n"
                "3. بازیافت؟\n"
                "4. تجزیه؟"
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
            return jsonify({'analysis': 'سهمیه تمام شده.'})
        return jsonify({'analysis': 'خطا در تحلیل.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
