import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

# مدل فوق‌العاده سریع و دقیق
MODEL_NAME = 'gemini-3.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({'response': 'خطا: کلید API در سرور تنظیم نشده است.'})
    
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '')

        # پاسخ سریع، روان، فارسی و استاندارد (نه خیلی کوتاه، نه معطلی زیاد)
        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به زبان فارسی روان، دقیق و صمیمی پاسخ بده: {user_message}"
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'response': 'سهمیه امروز تمام شده است.'})
        if "503" in err_str:
            return jsonify({'response': 'سرور گوگل مودبانه شلوغ است، لطفاً یک لحظه دیگر دوباره تلاش کنید.'})
        return jsonify({'response': 'خطای ارتباطی. دوباره امتحان کن.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'کلید API تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        # پرامپت استاندارد، کامل و سریع برای تحلیل اشیاء و کربن
        if action == "carbon":
            prompt = "میزان تقریبی ردپای کربن یا اثرات محیط‌زیستی این شئ را به صورت کوتاه اما علمی و کاربردی به فارسی بنویس."
        else:
            prompt = (
                "با توجه به تصویر، این ۴ سوال را به صورت ساختاریافته و واضح به فارسی پاسخ بده: "
                "1- این شئ چیست و کاربرد آن چیست؟ "
                "2- از چه موادی ساخته شده است؟ "
                "3- روش صحیح بازیافت یا دفع آن چیست؟ "
                "4- چقدر طول می‌کشد تا در طبیعت تجزیه شود؟"
            )

        if file:
            img = Image.open(file.stream)
            response = client.models.generate_content(model=MODEL_NAME, contents=[prompt, img])
        else:
            response = client.models.generate_content(model=MODEL_NAME, contents=prompt)

        result_text = response.text if response.text else "تحلیل با موفقیت انجام شد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'analysis': 'سهمیه رایگان امروز تمام شده است.'})
        if "503" in err_str:
            return jsonify({'analysis': 'سرور گوگل موقتاً شلوغ است (خطای 503). لطفاً چند ثانیه دیگر دوباره دکمه را بزنید.'})
        return jsonify({'analysis': f'خطا در پردازش: {err_str}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
