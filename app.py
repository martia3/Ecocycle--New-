import os
import time
import requests
from flask import Flask, render_template, request, jsonify
from PIL import Image
from google import genai
from google.genai import errors

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# تنظیمات API ها
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
HF_TOKEN = os.getenv("HF_TOKEN") 
HF_MODEL_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
MODEL_ID = 'gemini-1.5-flash'

def call_hf_primary(prompt):
    """فراخوانی مدل اصلی (Hugging Face)"""
    if not HF_TOKEN:
        return None # اگر توکن نبود، می‌گیم که نشد تا بره سراغ گزینه بعدی
    
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": f"<s>[INST] {prompt} [/INST]",
        "parameters": {"max_new_tokens": 300, "return_full_text": False}
    }
    
    try:
        response = requests.post(HF_MODEL_URL, headers=headers, json=payload, timeout=15)
        if response.status_code == 200:
            result = response.json()
            return result[0]['generated_text'].strip()
        return None
    except:
        return None

def call_gemini_fallback(contents):
    """فراخوانی مدل پشتیبان (Gemini) در صورت مشکل در HF"""
    if not GEMINI_API_KEY:
        return "خطا: کلید جمینای تنظیم نشده است."
    
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(model=MODEL_ID, contents=contents)
        return response.text
    except Exception as e:
        return f"خطای سیستم پشتیبان: {str(e)}"

def smart_ai_call(contents, is_image=False):
    """سیستم هوشمند: اول Hugging Face، اگر نشد Gemini"""
    
    # ۱. تلاش اول با Hugging Face (اولویت اصلی)
    prompt_text = contents[0] if is_image else contents
    hf_result = call_hf_primary(prompt_text)
    
    if hf_result:
        return hf_result

    # ۲. اگر HF جواب نداد یا توکن نداشت، برو سراغ Gemini
    if is_image:
        # برای تصویر چون HF مستقیم نمی‌گیره، باید حتماً Gemini رو صدا بزنیم
        return call_gemini_fallback(contents)
    else:
        return call_gemini_fallback(prompt_text)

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

        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به زبان فارسی پاسخ بده: {user_message}"
        reply_text = smart_ai_call(prompt)
        return jsonify({'response': reply_text, 'reply': reply_text})
    except Exception as e:
        return jsonify({'response': f'خطا: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')
        prompt = "تحلیل ردپای کربن:" if action == "carbon" else "تحلیل این پسماند:"

        if file:
            image = Image.open(file)
            # در تحلیل تصویر، اولویت با Gemini هست چون HF تصویر نمی‌گیره
            result_text = call_gemini_fallback([prompt, image])
        else:
            result_text = smart_ai_call(prompt)

        return jsonify({'analysis': result_text, 'result': result_text})
    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
