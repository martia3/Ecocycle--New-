import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image

app = Flask(__name__)

# --- تنظیمات کلید و کلاینت گوگل ---
API_KEY = os.getenv("GEMINI_API_KEY")

# استفاده از کتابخانه رسمی گوگل و مدل درخواست شده (بدون تغییر)
client = genai.Client(api_key=API_KEY)
MODEL_ID = "gemini-3.5-flash"

UPLOAD_FOLDER = '/tmp' if os.environ.get('RENDER') else 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 15 * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت متنی (سریع و دوستانه) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() if request.is_json else request.form
        user_msg = data.get('message', '').strip()
        
        if not user_msg:
            return jsonify({'reply': 'لطفاً پیامی بنویسید.'})

        # پرامپت با تأکید بر سرعت بالا
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=f"Respond extremely fast, short and in Persian: {user_msg}"
        )
        
        return jsonify({'reply': response.text.strip()})

    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return jsonify({'reply': 'سهمیه استفاده رایگان امروز به پایان رسیده است! لطفاً فردا دوباره امتحان کنید. 🌿'})
        else:
            return jsonify({'reply': 'سیستم در حال حاضر کمی شلوغ است. لطفاً چند لحظه دیگر تلاش کنید.'})

# --- تحلیل تصویر (۴ سوال اصلی و مجزا) ---
@app.route('/analyze', methods=['POST'])
def analyze_object():
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری یافت نشد.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()

        # پرامپت برای تحلیل شئ
        analysis_prompt = "Analyze this object in detail: its name, material, use case, and how to recycle it. Be concise and professional."

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[analysis_prompt, {'mime_type': 'image/jpeg', 'data': img_bytes}]
        )
        
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        print(f"Error in analyze: {e}")
        return jsonify({'result': 'خطا در تحلیل شئ.'}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

# --- محاسبه کربن (فقط میزان کربن و کاملاً مجزا از تحلیل) ---
@app.route('/carbon', methods=['POST'])
def carbon_calculation():
    try:
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری ارسال نشده است.'}), 400
        
        file = request.files['image']
        img_bytes = file.read()
        
        # پرامپت جدید: هوشمندانه اما با خروجی تمیز
        # به مدل اجازه می‌دیم تحلیل کنه اما تاکید می‌کنیم خروجی نهایی در خط آخر باشه
        carbon_prompt = """
        Analyze this image for its carbon footprint. 
        1. Identify the objects and materials.
        2. Estimate their lifecycle/usage impact.
        3. Finally, provide ONLY the estimated carbon value in kg CO2e in the very last line.
        
        Format example:
        Analysis: ...
        Result: 0.05 kg CO2e
        
        IMPORTANT: Do not write a long essay, but think carefully. The very last line must be "Result: [number] kg CO2e".
        """

        # استفاده از مدل برای تحلیل
        response = client.models.generate_content(
            model="gemini-1.5-flash", # یا هر مدلی که در حال استفاده هستی
            contents=[carbon_prompt, {'mime_type': 'image/jpeg', 'data': img_bytes}]
        )
        
        full_text = response.text.strip()

        # حالا ما فقط خط آخر رو جدا می‌کنیم تا کاربر فقط عدد رو ببینه
        # اما برای اینکه مطمئن بشیم مدل درست کار کرده، چک می‌کنیم
        if "Result:" in full_text:
            # جدا کردن خط آخر (که شامل عدد هست)
            final_answer = full_text.split("Result:")[-1].strip()
            return jsonify({'result': final_answer})
        else:
            # اگر مدل طبق فرمت عمل نکرد، کل متن رو برگردون ولی اگر خیلی طولانی بود خلاصه کن
            return jsonify({'result': full_text.split('\n')[-1]})

    except Exception as e:
        print(f"Error in carbon: {e}")
        return jsonify({'result': 'خطا در محاسبه کربن.'}), 500
    finally:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
