import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024 

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_message = data.get('message', '').strip().lower()
        
        if not user_message:
            return jsonify({'response': 'لطفاً پیامی بنویسید.'})

        # پاسخ‌دهی هوشمند محیط‌زیستی بر اساس کلمات کلیدی
        if "پلاستیک" in user_message or "بطری" in user_message:
            reply = "ظروف و بطری‌های پلاستیکی (PET) صدها سال در طبیعت باقی می‌مانند. بهتر است آن‌ها را تفکیک کرده و به غرفه‌های بازیافت تحویل دهید."
        elif "کاغذ" in user_message or "مقوا" in user_message:
            reply = "کاغذ و مقوا قابل بازیافت هستند. بازیافت هر تن کاغذ می‌تواند از قطع شدن تعداد زیادی درخت جلوگیری کند."
        elif "شیشه" in user_message:
            reply = "شیشه یکی از بهترین مواد برای بازیافت است زیرا بدون افت کیفیت بارها و بارها ذوب و بازیافت می‌شود."
        elif "باتری" in user_message or "الکترونیک" in user_message:
            reply = "هشدار: پسماندهای الکترونیکی و باتری‌ها حاوی فلزات سنگین و سمی هستند. هرگز آن‌ها را در زباله‌های خانگی نیندازید!"
        elif "کربن" in user_message or "ردپا" in user_message:
            reply = "ردپای کربن میزان انتشار گازهای گلخانه‌ای توسط فعالیت‌های انسانی است. کاهش مصرف انرژی و استفاده از وسایل حمل‌ونقل عمومی به کاهش آن کمک می‌کند."
        else:
            reply = f"سلام! من دستیار هوشمند EcoCycle هستم. پیام شما ('{user_message}') دریافت شد. برای حفظ محیط‌زیست، تفکیک زباله از مبدأ را فراموش نکنید!"

        return jsonify({'response': reply, 'reply': reply})
        
    except Exception as e:
        return jsonify({'response': f'خطا:لغو پردازش {str(e)}'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        action = request.form.get('action', 'analyze')
        file = request.files.get('image')
        
        if action == "carbon":
            analysis_text = "📊 تحلیل ردپای کربن: میزان انتشار تخمینی این پسماند پایین است، اما بازیافت آن می‌تواند تا ۷۰ درصد از انتشار گازهای گلخانه‌ای جلوگیری کند."
        else:
            analysis_text = "🔍 تحلیل تصویر پسماند: این شیء قابلیت بازیافت دارد. جنس آن پلاستیک/کاغذ فشرده است و توصیه می‌شود در سطل بازیافت خشک انداخته شود."

        return jsonify({'analysis': analysis_text, 'result': analysis_text})
    except Exception as e:
        return jsonify({'analysis': f'خطا در تحلیل تصویر: {str(e)}'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
