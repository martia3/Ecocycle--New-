import os
import sys
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیمات مسیر ذخیره سازی
UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    print("DEBUG: Route '/' has been accessed") # برای تست در کنسول رندر
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    print("DEBUG: Chat request received!") # وقتی پیام میاد این چاپ میشه
    try:
        data = request.get_json()
        if not data:
            print("DEBUG ERROR: No JSON data received")
            return jsonify({'error': 'دیتا دریافت نشد'}), 400
            
        user_message = data.get('message', '')
        print(f"DEBUG: User said: {user_message}")

        # اینجا فعلاً یک تست ساده می‌کنیم تا ببینیم ارتباط برقرار میشه یا نه
        # اگر این کار کرد، یعنی مشکل از وصل نشدن به گوگل بوده
        reply = f"من پیام شما را دریافت کردم: '{user_message}'. (ارتباط با سرور برقرار است، اما API Key تنظیم نشده)"
        
        return jsonify({'reply': reply})
    except Exception as e:
        print(f"DEBUG ERROR in /chat: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    print("DEBUG: Analyze request received!")
    try:
        if 'image' not in request.files:
            print("DEBUG ERROR: No file in request")
            return jsonify({'error': 'فایلی ارسال نشده'}), 400
        
        file = request.files['image']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'test_img.jpg')
        file.save(filepath)
        print(f"DEBUG: Image saved to {filepath}")

        # تست ساده برای بخش تحلیل (بدون نیاز به هوش مصنوعی سنگین برای تست ارتباط)
        result = "DEBUG: تصویر با موفقیت دریافت شد و آماده تحلیل توسط هوش مصنوعی است."
        
        return jsonify({'result': result})
    except Exception as e:
        print(f"DEBUG ERROR in /analyze: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
