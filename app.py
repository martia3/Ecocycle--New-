import os
import json
import requests
import base64
from flask import Flask, render_template, request, Response, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = 'gemini-3.5-flash'
# استفاده از endpoint مخصوص استریم (streamGenerateContent)
GEMINI_STREAM_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:streamGenerateContent?alt=sse&key={API_KEY}"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

# تابع استریم برای چت (متنی)
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'reply': 'پیامی بنویس.'})

        payload = {
            "contents": [{"parts": [{"text": f"به فارسی روان، مستقیم و مفید پاسخ بده: {user_message}"}]}]
        }

        def generate():
            try:
                response = requests.post(GEMINI_STREAM_URL, json=payload, stream=True, timeout=30)
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith("data: "):
                            json_str = decoded_line[6:]
                            try:
                                chunk = json.loads(json_str)
                                text = chunk['candidates'][0]['content']['parts'][0]['text']
                                # ارسال تکه تکه کلمات به فرانت‌اند
                                yield text
                            except Exception:
                                pass
            except Exception:
                yield " خطا در دریافت پاسخ."

        return Response(generate(), mimetype='text/plain')

    except Exception:
        return jsonify({'reply': 'خطا.'})

# آنالیز تصویر (چون عکس تحلیلش سنگینه، مستقیم و سریع جواب میده)
@app.route('/analyze', methods=['POST'])
def analyze():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'عکس نیست.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analyze.jpg')
        file.save(filepath)

        base64_image = encode_image(filepath)
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": "Identify object and recycling steps in 2 short lines in Persian."},
                        {"inline_data": {"mime_type": "image/jpeg", "data": base64_image}}
                    ]
                }
            ]
        }

        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            result = data['candidates'][0]['content']['parts'][0]['text'].strip()
            return jsonify({'result': result})
        else:
            return jsonify({'result': 'خطا در ارتباط با سرور.'})
            
    except Exception:
        return jsonify({'result': 'خطا در پردازش تصویر.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

@app.route('/carbon', methods=['POST'])
def carbon():
    filepath = None
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'عکس نیست.'})
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'carbon.jpg')
        file.save(filepath)

        base64_image = encode_image(filepath)
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": "Carbon footprint amount in numbers only in Persian."},
                        {"inline_data": {"mime_type": "image/jpeg", "data": base64_image}}
                    ]
                }
            ]
        }

        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            result = data['candidates'][0]['content']['parts'][0]['text'].strip()
            return jsonify({'result': result})
        else:
            return jsonify({'result': 'خطا در محاسبه.'})
            
    except Exception:
        return jsonify({'result': 'خطا.'})
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
