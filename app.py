import os
from google import genai
from flask import Flask, render_template, request, jsonify
from PIL import Image
import io

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None
MODEL_NAME = 'gemini-3.5-flash'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        if not client: return jsonify({'response': 'API Key missing.'})
        data = request.get_json() or {}
        user_message = data.get('message', '')
        
        prompt = f"تو دستیار هوشمند محیط‌زیست EcoCycle هستی. به فارسی روان و صمیمی پاسخ بده: {user_message}"
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        reply_text = response.text if response.text else "پاسخی دریافت نشد."
        return jsonify({'response': reply_text, 'reply': reply_text})
    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'error': '429', 'response': 'Quota exceeded.'})
        return jsonify({'response': 'خطا در ارتباط.'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        if not client: return jsonify({'analysis': 'API Key missing.'})
        
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')
        
        prompt = (
            "1- این شئ چیست؟ 2- از چه موادی ساخته شده؟ 3- چگونه بازیافت می‌شود؟ 4- چقدر در طبیعت می‌ماند؟" 
            if action == "analyze" else 
            "فقط میزان ردپای کربن این شئ را بنویس."
        )

        if file:
            img = Image.open(file.stream)
            response = client.models.generate_content(model=MODEL_NAME, contents=[prompt, img])
        else:
            response = client.models.generate_content(model=MODEL_NAME, contents=prompt)

        return jsonify({'analysis': response.text, 'result': response.text})
    except Exception as e:
        err_str = str(e)
        if "429" in err_str:
            return jsonify({'error': '429', 'analysis': 'Quota exceeded.'})
        return jsonify({'analysis': f'Error: {err_str}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
