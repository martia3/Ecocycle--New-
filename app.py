import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from PIL import Image # برای پردازش تصویر

app = Flask(__name__)

# --- تنظیمات هوش مصنوعی واقعی ---
# در رندر، این کلید رو در بخش Environment Variables وارد کن
API_KEY = os.getenv("GEMINI_API_KEY") 
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash') # مدل سریع و قدرتمند گوگل

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'error': 'پیام خالی است.'}), 400

    try:
        # ارسال مستقیم به گوگل جمینای
        response = model.generate_content(f"تو یک دستیار محیط زیست هستی. به فارسی پاسخ بده: {user_message}")
        return jsonify({'reply': response.text})
    except Exception as e:
        return jsonify({'error': f"خطای هوش مصنوعی: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'تصویری ارسال نشده.'}), 400
    
    file = request.files['image']
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'analysis.jpg')
    file.save(filepath)

    try:
        # باز کردن تصویر برای گوگل
        img = Image.open(filepath)
        
        # دستور دقیق برای تحلیل ۴ سوالی که خودت طراحی کردی
        prompt = """
        این تصویر را تحلیل کن و دقیقاً با این ساختار پاسخ بده:
        1. این شیء چیست؟
        2. کاربرد آن چیست؟
        3. در کجا استفاده می‌شود؟
        4. از چه موادی ساخته شده است؟
        همچنین در انتها یک پیشنهاد برای بازیافت آن بده.
        لطفاً فقط به زبان فارسی پاسخ بده.
        """
        
        # ارسال تصویر و متن همزمان به گوگل (Multimodal)
        response = model.generate_content([prompt, img])
        
        return jsonify({'result': response.text})
    except Exception as e:
        return jsonify({'error': f"خطای تحلیل تصویر: {str(e)}"}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
