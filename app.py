import os
from flask import Flask, render_template, request, jsonify
from huggingface_hub import InferenceClient

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

# فقط کلاینت رو با توکن تعریف کن
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY")
client = InferenceClient(model="gpt2", token=HF_TOKEN) if HF_TOKEN else None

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

        # استفاده از مدلی که بسیار سبک و عمومی هست و معمولاً مشکل دسترسی نداره
        # اگر این هم ارور داد، یعنی هاگینگ فیس اکانت تو رو برای Inference محدود کرده
        response = client.chat_completion(
            model="facebook/blenderbot-400M-distill", 
            messages=[{"role": "user", "content": user_message}],
            max_tokens=200
        )
        
        reply_text = response.choices[0].message.content
        return jsonify({'response': reply_text, 'reply': reply_text})
        
    except Exception as e:
        return jsonify({'response': f'خطا: {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    if not client:
        return jsonify({'analysis': 'خطا: کلید API تنظیم نشده است.'})
    
    try:
        action = request.form.get('action', 'analyze')
        # برای تحلیل، از مدل ساده استفاده می‌کنیم تا ارور نده
        prompt = "Analyze this environmental issue briefly in Persian."
        
        response = client.text_generation(
            prompt,
            model="facebook/blenderbot-400M-distill",
            max_new_tokens=200
        )
        
        return jsonify({'analysis': response, 'result': response})
    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
