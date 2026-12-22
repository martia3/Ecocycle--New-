import os
import base64
import io
import requests
from flask import Flask, request, jsonify, render_template
from PIL import Image

app = Flask(__name__)

# تنظیمات اصلی
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MODEL_NAME = "pixtral-12b-2409"
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"

def encode_image_to_base64(image_file):
    image = Image.open(image_file)
    image.thumbnail((1024, 1024))
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    # ۱. چک کردن فایل آپلود شده
    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({"error": "چیزی آپلود نشد"}), 400
    
    # ۲. چک کردن API Key در محیط Render
    if not MISTRAL_API_KEY:
        return jsonify({"error": "خطای پیکربندی: MISTRAL_API_KEY در Render یافت نشد!"}), 500

    try:
        file = request.files['file']
        base64_image = encode_image_to_base64(file)
        
        payload = {
            "model": MODEL_NAME,
            "messages": [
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
        }

        # ۳. ارسال درخواست به Mistral
        response = requests.post(
            MISTRAL_URL,
            headers={
                "Authorization": f"Bearer {MISTRAL_API_KEY}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=60
        )

        # ۴. اگر Mistral خطایی داد (مثل کلید اشتباه یا مدل نامعتبر)
        if not response.ok:
            try:
                # سعی می‌کنیم پیام خطای خودِ Mistral را بفهمیم
                mistral_error = response.json()
                error_msg = mistral_error.get('error', {}).get('message', 'خطای نامشخص از سمت Mistral')
                return jsonify({"error": f"خطای هوش مصنوعی: {error_msg}"}), response.status_code
            except:
                return jsonify({"error": f"خطای سرور Mistral (کد: {response.status_code})"}), response.status_code

        # ۵. اگر همه چیز درست بود
        data = response.json()
        answer = data['choices'][0]['message']['content']
        
        if not answer:
            return jsonify({"error": "پاسخ خالی از سمت مدل برگشت"}), 500

        return jsonify({"answer": answer})

    except Exception as e:
        # این بخش اگر کد پایتون کرش کند، علت را به تو می‌گوید
        return jsonify({"error": f"خطای داخلی سیستم: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=False)
