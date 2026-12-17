import os
import requests
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# تنظیمات هاگینگ فیس
HF_TOKEN = os.getenv("HF_TOKEN") 
HF_MODEL_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"

def call_huggingface(prompt_text):
    """ارسال درخواست به هاگینگ فیس با مدیریت خطاهای شبکه"""
    if not HF_TOKEN:
        return "خطا: توکن هاگینگ فیس (HF_TOKEN) در تنظیمات رندر تعریف نشده است."
    
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": f"<s>[INST] {prompt_text} [/INST]",
        "parameters": {"max_new_tokens": 300, "return_full_text": False}
    }
    
    try:
        response = requests.post(HF_MODEL_URL, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0 and 'generated_text' in result[0]:
                return result[0]['generated_text'].strip()
            elif isinstance(result, dict) and 'error' in result:
                return f"خطای هاگینگ فیس: {result['error']}"
            return "پاسخی از مدل دریافت نشد."
        
        elif response.status_code == 503:
            return "مدل در حال بارگذاری است، لطفاً چند ثانیه صبر کنید و دوباره امتحان کنید."
        else:
            return f"خطای سرور (کد: {response.status_code}). لطفا دوباره تلاش کنید."

    except requests.exceptions.ConnectionError:
        return "خطا در اتصال به شبکه: نمی‌توان به سرور هاگینگ فیس متصل شد. لطفاً دوباره تلاش کنید."
    except Exception as e:
        return f"خطای سیستمی: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        prompt = f"You are an eco-friendly assistant. Answer in Persian: {user_message}"
        reply_text = call_huggingface(prompt)
        return jsonify({'response': reply_text, 'reply': reply_text})
    except Exception as e:
        return jsonify({'response': f'خطا: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')
        
        if file:
            if action == "carbon":
                prompt_text = "Please explain about carbon footprint and how to reduce it in Persian."
            else:
                prompt_text = "Please provide advice on waste sorting and recycling in Persian."
        else:
            prompt_text = "Please provide environmental advice in Persian."

        result_text = call_huggingface(prompt_text)
        return jsonify({'analysis': result_text, 'result': result_text})
    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
