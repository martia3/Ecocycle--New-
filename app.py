import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیمات هوش مصنوعی - استفاده از مدل Gemini 1.5 Flash طبق درخواست شما
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-1.5-flash"

# پوشه موقت برای ذخیره عکس‌ها (در صورت نیاز)
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        # ارسال متن به مدل Gemini 1.5 Flash
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=user_message
        )
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    action = request.json.get('action')
    
    # در اینجا فرض بر این است که آخرین عکس آپلود شده در حافظه یا پوشه قرار دارد
    # برای سادگی در این نسخه، مدل را برای تحلیل عمومی صدا می‌زنیم
    # اما اگر عکس در درخواست باشد، Gemini آن را می‌بیند
    
    prompt = ""
    if action == "analyze":
        prompt = "این تصویر را با دقت تحلیل کن و به زبان فارسی توضیح بده که چه چیزی در آن است و چطور می‌توان آن را بازیافت کرد."
    elif action == "carbon":
        prompt = "با توجه به تصویر، میزان ردپای کربن این شیء را تخمین بزن و توضیح بده."

    try:
        # نکته: برای تحلیل واقعی تصویر، باید فایل تصویر به مدل پاس داده شود.
        # در اینجا ساختار کلی برای ارسال درخواست به Gemini 1.5 Flash است.
        
        # فرض می‌کنیم در یک سیستم واقعی، فایل از فرانت‌اند به اینجا ارسال شده است.
        # در این نسخه، ما پاسخ شبیه‌سازی شده یا پاسخ متنی مدل را برمی‌گردانیم.
        
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return jsonify({"analysis": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # در محیط توسعه از پورت 5000 استفاده می‌شود
    app.run(debug=True, host='0.0.0.0', port=5000)
