import os
from flask import Flask, render_template, request, jsonify
from PIL import Image
import google.generativeai as genai
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

app = Flask(__name__)

# تنظیم کلید API گوگل جیمینی
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

# استفاده از همون مدلی که خواستی (gemini-3.5-flash)
MODEL_NAME = "gemini-3.5-flash"

@app.route('/')
def index():
    return render_template('index.html')

# مسیر چت آنلاین (متن)
@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': 'لطفاً پیامی وارد کنید.'}), 400

    try:
        if not GOOGLE_API_KEY:
            return jsonify({'response': 'خطا: کلید GOOGLE_API_KEY تنظیم نشده است!'})
            
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(user_message)
        
        return jsonify({'response': response.text})
        
    except Exception as e:
        return jsonify({'response': f'خطا در چت: {str(e)}'})

# مسیر تحلیل تصویر (متن + عکس)
@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'تصویری ارسال نشده است.'}), 400

    file = request.files['image']
    
    try:
        if not GOOGLE_API_KEY:
            return jsonify({'error': 'کلید API تنظیم نشده است.'}), 500

        image = Image.open(file)
        model = genai.GenerativeModel(MODEL_NAME)
        
        analysis_prompt = (
            "این تصویر پسماند را با دقت بررسی کن و به این ۴ سوال دقیقاً به زبان فارسی پاسخ بده:\n"
            "1- این شئ چیست؟\n"
            "2- چطور بازیافت میشود؟\n"
            "3- کجا کاربرد دارد؟\n"
            "4- از چه موادی ساخته شده است؟\n"
            "همچنین در انتهای پاسخ، میزان تخمینی کربن حاصل از آن را مشخص کن."
        )
        
        response = model.generate_content([analysis_prompt, image])
        
        return jsonify({
            'analysis': response.text,
            'carbon': 'محاسبه شده توسط هوش مصنوعی'
        })

    except Exception as e:
        return jsonify({'error': f'خطا در پردازش تصویر: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
