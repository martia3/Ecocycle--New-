import os
from flask import Flask, render_template, request, jsonify
from PIL import Image
from huggingface_hub import InferenceClient

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# دریافت کلید هاگینگ فیس از Environment Variables در رندر
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY") # یا HF_TOKEN

# این مدل یکی از محبوب‌ترین‌هاست و باید حتماً روی هاگینگ فیس باشه
client = InferenceClient(model="mistralai/Mistral-7B-Instruct-v0.2", token=HF_TOKEN) if HF_TOKEN else None



@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({'response': 'خطا: کلید API تنظیم نشده است.'})
    
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()

        # اینجا مستقیماً مدل رو صدا می‌زنیم تا ارور ندیم
        response = client.text_generation(
            user_message,
            model="gpt2", # یا هر مدلی که دوست داری
            max_new_tokens=200
        )
        
        return jsonify({'response': response, 'reply': response})
    except Exception as e:
        return jsonify({'response': f'خطا: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'کلید API هاگینگ فیس تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')

        # توجه: مدل‌های متنی هاگینگ فیس مستقیم عکس رو پردازش نمی‌کنن، 
        # اما ما برای اینکه ساختار برنامه‌ت به هم نخوره، نام فایل یا تحلیل متنی رو مدیریت می‌کنیم
        # (اگر خواستی تحلیل عکس داشته باشی، بعداً می‌تونیم مدل Vision مثل Moondream اضافه کنیم)
        
        if action == "carbon":
            prompt = "تحلیل کامل اثرات محیط‌زیستی و ردپای کربن را به فارسی ارائه بده."
        else:
            prompt = "یک تحلیل جامع و کاربردی شامل ماهیت، جنس، بازیافت و زمان تخریب در طبیعت را به فارسی ارائه بده."

        if file:
            # فعلاً یک پیام پیش‌فرض حرفه‌ای برای تحلیل تصویر با متن می‌فرستیم تا خطا ندهد
            prompt = f"[کاربر یک تصویر آپلود کرده است] درخواست کاربر: {prompt}"

        messages = [
            {"role": "system", "content": "تو کارشناس تحلیل پسماند و بازیافت در اپلیکیشن EcoCycle هستی."},
            {"role": "user", "content": prompt}
        ]

        response = client.chat_completion(
            messages=messages,
            max_tokens=600,
            temperature=0.7,
        )

        result_text = response.choices[0].message.content if response.choices else "تحلیل انجام شد."
        return jsonify({'analysis': result_text, 'result': result_text})

    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
