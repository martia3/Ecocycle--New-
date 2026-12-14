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

# تنظیمات تولید محتوا
generation_config = {
    "temperature": 0.4,
    "top_p": 0.95,
    "top_k": 32,
    "max_output_tokens": 1024,
}

# مسیر اصلی - اصلاح شده: اضافه کردن @app.route
@app.route('/')
def index():
    return render_template('index.html')

# مسیر چت آنلاین با هوش مصنوعی
@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': 'لطفاً پیامی وارد کنید.'}), 400

    try:
        if not GOOGLE_API_KEY:
            return jsonify({'response': 'خطا: کلید GOOGLE_API_KEY در تنظیمات Render وارد نشده است!'})
            
        model = genai.GenerativeModel(model_name="gemini-1.5-flash", generation_config=generation_config)
        
        prompt = f"تو دستیار هوشمند و تخصصی پسماند و محیط زیست در پروژه EcoCycle هستی. به این سوال به زبان فارسی پاسخ دقیق و مفید بده: {user_message}"
        response = model.generate_content(prompt)
        
        reply_text = response.text
        return jsonify({'response': reply_text})
        
    except Exception as e:
        return jsonify({'response': f'خطا در ارتباط با هوش مصنوعی: {str(e)}'})

# مسیر تحلیل تصویر و محاسبه کربن
@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'هیچ تصویری ارسال نشده است.'}), 400

    file = request.files['image']
    
    try:
        image = Image.open(file)
        
        if not GOOGLE_API_KEY:
            return jsonify({'error': 'کلید API تنظیم نشده است!'}), 500

        model = genai.GenerativeModel(model_name="gemini-1.5-flash")
        
        analysis_prompt = (
            "این تصویر پسماند را با دقت بررسی کن و به این ۴ سوال دقیقاً پاسخ بده:\n"
            "1- این شئ چیست؟\n"
            "2- چطور بازیافت میشود؟\n"
            "3- کجا کاربرد دارد؟\n"
            "4- از چه موادی ساخته شده است؟\n"
            "همچنین در انتهای پاسخ، میزان تخمینی کربن حاصل از آن را به صورت دقیق (مثلاً 1.5 کیلوگرم) مشخص کن."
        )
        
        response = model.generate_content([analysis_prompt, image])
        result_text = response.text
        
        # تلاش برای استخراج مقدار کربن از متن (ساده شده)
        carbon_val = "تخمین زده شده"
        
        return jsonify({
            'analysis': result_text,
            'carbon': carbon_val
        })

    except Exception as e:
        return jsonify({'error': f'خطا در پردازش تصویر: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
