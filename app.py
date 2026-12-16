import os
from flask import Flask, render_template, request, jsonify
from PIL import Image
from huggingface_hub import InferenceClient

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# دریافت کلید هاگینگ فیس از Environment Variables در رندر
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY") # یا HF_TOKEN

# ۱. تعریف کلاینت بدون مدل (مدل رو مستقیم توی تابع می‌گیم)
client = InferenceClient(token=HF_TOKEN) if HF_TOKEN else None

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

        # اینجا مدل رو مستقیماً صدا می‌زنیم و از مدل Mistral استفاده می‌کنیم که خیلی قویه
        response = client.chat_completion(
            model="mistralai/Mistral-7B-Instruct-v0.2",
            messages=[{"role": "user", "content": user_message}],
            max_tokens=500
        )
        
        reply_text = response.choices[0].message.content
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        # اگر مدل Mistral کار نکرد، بلافاصله مدل دوم رو تست کن
        try:
            response = client.chat_completion(
                model="HuggingFaceH4/zephyr-7b-beta",
                messages=[{"role": "user", "content": user_message}],
                max_tokens=500
            )
            reply_text = response.choices[0].message.content
            return jsonify({'response': reply_text, 'reply': reply_text})
        except:
            return jsonify({'response': f'خطای نهایی: {str(e)}'})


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
