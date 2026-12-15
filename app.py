import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیمات هوش مصنوعی - استفاده از مدل 3.5 طبق دستور مستقیم شما
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-3.5-flash" # طبق دستور شما دقیقاً 3.5 نوشته شد

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "لطفاً پیامی بفرستید."})

    try:
        # ارسال مستقیم متن به مدل 3.5 برای جلوگیری از "خوابیدن" مدل
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=user_message
        )
        
        if response.text:
            return jsonify({"response": response.text})
        else:
            return jsonify({"response": "مدل پاسخی ارسال نکرد، دوباره امتحان کنید."})
            
    except Exception as e:
        print(f"Error in Chat: {e}")
        return jsonify({"error": "ارتباط با مدل 3.5 برقرار نشد."})

@app.route('/analyze', methods=['POST'])
def analyze():
    action = request.json.get('action')
    
    # ایجاد پرامپت‌های قوی برای اینکه مدل "خواب" نباشد و سریع جواب بدهد
    if action == "analyze":
        prompt = "تحلیل سریع و دقیق این شیء را به زبان فارسی بنویس و روش بازیافت آن را بگو."
    elif action == "carbon":
        prompt = "میزان ردپای کربن این شیء را به صورت کوتاه و دقیق بگو."
    else:
        prompt = "تحلیل کن."

    try:
        # فراخوانی مدل 3.5
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        
        if response.text:
            return jsonify({"analysis": response.text})
        else:
            return jsonify({"analysis": "مدل در حال پردازش است، لحظه‌ای صبر کنید..."})
            
    except Exception as e:
        print(f"Error in Analyze: {e}")
        return jsonify({"error": "خطا در تحلیل با مدل 3.5"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

