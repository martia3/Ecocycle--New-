import os
import base64
import io
from flask import Flask, request, jsonify, render_template
from PIL import Image
from mistralai.client import Mistral
# --- بخش اصلاح شده برای جلوگیری از ImportError ---
try:
    # روش استاندارد نسخه جدید
    from mistralai import Mistral
    print("Successfully imported Mistral using the new SDK method.")
except ImportError:
    try:
        # روش جایگزین اگر ساختار پکیج متفاوت بود
        from mistralai.client import Mistral
        print("Successfully imported Mistral using the legacy client method.")
    except ImportError as e:
        print(f"Critical Error: Could not find Mistral in mistralai package. Error: {e}")
        # این بخش باعث می‌شود در لاگ‌های Render بفهمیم دقیقاً چه اتفاقی افتاده
        raise e
# ------------------------------------------------

app = Flask(__name__)

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MODEL_NAME = "pixtral-12b-2409"

# ساخت کلاینت با مدیریت خطا
try:
    client = Mistral(api_key=MISTRAL_API_KEY)
except Exception as e:
    print(f"Failed to initialize Mistral client: {e}")
    client = None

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
    if client is None:
        return jsonify({"error": "API Client is not initialized. Check logs."}), 500
    
    if 'file' not in request.files:
        return jsonify({"error": "چیزی آپلود نشد"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "چیزی آپلود نشد"}), 400

    try:
        base64_image = encode_image_to_base64(file)
        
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

        chat_response = client.chat.complete(
            model=MODEL_NAME,
            messages=messages
        )

        answer = chat_response.choices[0].message.content
        
        if not answer:
            return jsonify({"error": "خطا در تحلیل تصویر"}), 500

        return jsonify({"answer": answer})

    except Exception as e:
        print(f"Error during analysis: {str(e)}")
        return jsonify({"error": f"خطای سیستم: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
