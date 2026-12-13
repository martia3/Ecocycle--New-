import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# تنظیم مسیر آپلود - در رندر از مسیر موقت استفاده می‌کنیم
UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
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

    # اینجا اگر کلید API داشتی فعالش کن، در غیر این صورت پاسخ‌های هوشمندتر زیر:
    responses = {
        "سلام": "سلام مرتیا عزیز! چطور می‌تونم در مورد محیط زیست کمکت کنم؟",
        "خوبی": "خیلی ممنون! آماده‌ام تا با هم دنیای رو تمیزتر کنیم. سوالی داری؟",
        "help": "من می‌تونم درباره بازیافت، انواع مواد و ردپای کربن بهت کمک کنم."
    }

    # جستجوی پاسخ ساده در لیست بالا
    reply = responses.get(user_message, f"سوال جالبی بود! در مورد '{user_message}' باید بگم که مدیریت صحیح این مورد در چرخه بازیافت بسیار مهمه. می‌خوای در مورد نحوه تفکیکش بدونی؟")
    
    return jsonify({'reply': reply})

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({'error': 'تصویری یافت نشد.'}), 400
    
    file = request.files['image']
    action = request.form.get('action', 'analyze')
    
    if file.filename == '':
        return jsonify({'error': 'فایلی انتخاب نشده.'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_img.jpg')
    
    try:
        file.save(filepath)
        img = cv2.imread(filepath)
        
        if img is None:
            return jsonify({'error': 'خطا در خواندن تصویر'}), 400

        # شبیه‌سازی تحلیل (چون روی رندر دسترسی به مدل‌های سنگین کم هست)
        if action == 'carbon':
            result = "🌱 برآورد کربن: این شیء با بازیافت صحیح، می‌تواند حدود 0.5 کیلوگرم CO2 کاهش تولید کند."
        else:
            result = "♻️ تحلیل شیء:\n1. نوع: پسماند خشک\n2. کاربرد: بسته‌بندی\n3. مکان: خانگی\n4. ماده: پلیمر/پلاستیک"

        return jsonify({'result': result})

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': f"خطا در پردازش: {str(e)}"}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
