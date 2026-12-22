import os
import base64
import io
from flask import Flask, request, jsonify, render_template
from PIL import Image
from mistralai import Mistral  # اصلاح شد: مستقیم از mistralai وارد می‌شود

app = Flask(__name__)

# تنظیمات API
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
# استفاده از Pixtral برای تحلیل تصویر و متن
MODEL_NAME = "pixtral-12b-2409" 

client = Mistral(api_key=MISTRAL_API_KEY)

def encode_image_to_base64(image_file):
    """تبدیل فایل آپلود شده به فرمت base64 برای ارسال به Mistral"""
    image = Image.open(image_file)
    # تغییر اندازه برای بهینه‌سازی سرعت و رعایت محدودیت‌ها
    image.thumbnail((1024, 1024))
    
    buffer = io.BytesIO()
    # تبدیل به JPEG برای سازگاری بیشتر
    image.convert("RGB").save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({"error": "چیزی آپلود نشد"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "چیزی آپلود نشد"}), 400

    try:
        # تبدیل تصویر به base64
        base64_image = encode_image_to_base64(file)
        
        # ایجاد پیام برای مدل (ترکیب متن و تصویر)
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "لطفاً این تصویر را تحلیل کن و به سوالات زیر پاسخ بده. "
                            "پاسخ‌ها باید دقیقاً به زبان فارسی باشند.\n\n"
                            "1. این شیء چیست؟\n"
                            "2. وضعیت سلامت/نظافت آن چگونه است؟\n"
                            "3. آیا قابل بازیافت است؟\n"
                            "4. میزان کربن تقریبی حاصل از تخریب آن چقدر است؟ (با فرمت: میزان کربن حاصل= [مقدار])"
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": f"data:image/jpeg;base64,{base64_image}"
                    }
                ]
            }
        ]

        # فراخوانی API Mistral
        chat_response = client.chat.complete(
            model=MODEL_NAME,
            messages=messages
        )

        # استخراج متن پاسخ
        answer = chat_response.choices[0].message.content
        
        # اگر پاسخ خالی بود
        if not answer:
            return jsonify({"error": "خطا در تحلیل تصویر"}), 500

        return jsonify({"answer": answer})

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": f"خطای سیستم: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
