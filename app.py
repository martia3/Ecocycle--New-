import os
import base64
import io
import requests
from flask import Flask, request, jsonify, render_template
from PIL import Image

app = Flask(__name__)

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
    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({"error": "چیزی آپلود نشد"}), 400
    
    if not MISTRAL_API_KEY:
        return jsonify({"error": "کلید API تنظیم نشده است"}), 500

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

        response = requests.post(
            MISTRAL_URL,
            headers={
                "Authorization": f"Bearer {MISTRAL_API_KEY}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=60
        )

        if not response.ok:
            return jsonify({"error": f"خطای ارتباط با هوش مصنوعی: {response.status_code}"}), 502

        data = response.json()
        answer = data['choices'][0]['message']['content']
        
        if not answer:
            return jsonify({"error": "خطا در تحلیل تصویر"}), 500

        return jsonify({"answer": answer})

    except Exception as e:
        return jsonify({"error": f"خطای سیستم: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=False)
