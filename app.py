import os
import io
import base64
from flask import Flask, request, jsonify, render_template
from PIL import Image
from mistralai import Mistral

app = Flask(__name__)

# تنظیمات کلید API - حتما در Render با نام MISTRAL_API_KEY ست شود
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
client = Mistral(api_key=MISTRAL_API_KEY)

# مدل مخصوص تحلیل تصویر
MODEL_NAME = 'pixtral-12b-2409'

# مدیریت وضعیت برای معرفی در اولین پیام چت
user_session_state = {"introduced": False}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_session_state["introduced"]:
            # دستور برای اولین پیام
            full_prompt = f"شما دستیار هوشمند EcoCycle هستید. حتما در پاسخ خود بگویید: من دستیار هوشمند EcoCycle هستم. پیام کاربر: {user_message}"
            user_session_state["introduced"] = True
        else:
            full_prompt = user_message

        # ارسال درخواست به Mistral
        response = client.chat.complete(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": full_prompt}]
        )
        return jsonify({'response': response.choices[0].message.content})

    except Exception as e:
        return jsonify({'response': f"❌ خطا: {str(e)}"}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action')
        image_file = request.files.get('image')

        if not image_file:
            return jsonify({'analysis': 'چیزی آپلود نشد', 'result': 'چیزی آپلود نشد'}), 200

        # پردازش تصویر
        img = Image.open(image_file.stream)
        img.thumbnail((1024, 1024)) # ریسایز برای سرعت و جلوگیری از خطا
        img_io = io.BytesIO()
        img.save(img_io, 'JPEG')
        img_bytes = img_io.getvalue()
        
        # تبدیل به Base64 برای ارسال به Mistral
        base64_image = base64.b64encode(img_bytes).decode('utf-8')

        if action == 'analyze':
            prompt = (
                "لطفاً به این ۴ سوال با پاسخ‌های بسیار سریع، کامل و مفید پاسخ دهید:\n"
                "1- این شئ چیست؟\n"
                "2- کاربرد آن چیست؟\n"
                "3- از چه موادی تشکیل شده است؟\n"
                "4- چگونه بازیافت می‌شود؟"
            )
            
            response = client.chat.complete(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                        ],
                    }
                ]
            )
            return jsonify({'analysis': response.choices[0].message.content})

        elif action == 'carbon':
            prompt = "بسیار سریع پاسخ دهید. فقط و فقط میزان کربن را با این فرمت بیان کنید: میزان کربن حاصل= [مقدار]"
            
            response = client.chat.complete(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                        ],
                    }
                ]
            )
            return jsonify({'result': response.choices[0].message.content})

        else:
            return jsonify({'result': 'عملیات نامعتبر است.'}), 400

    except Exception as e:
        if not request.files.get('image'):
             return jsonify({'result': 'چیزی آپلود نشد'}), 200
        return jsonify({'result': f"❌ خطا: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
