import os
from flask import Flask, render_template, request, jsonify
from google import genai
from PIL import Image
import io

app = Flask(__name__)

# تنظیم کلاینت گوگل
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

# --- بخش چت (با استراتژی پاسخ فوری و بدون تاخیر) ---
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'response': 'پیامی ارسال نشده است.'}), 400

        # پرامپت مهندسی شده برای حذف هرگونه تاخیر ذهنی در مدل
        prompt = (
            f"Instruction: Respond INSTANTLY. No preamble. No 'Thinking' process. "
            f"You are EcoCycle Assistant. First greeting: 'سلام! من دستیار هوشمند EcoCycle هستم.' "
            f"Provide a concise, helpful, and natural response to the user. "
            f"Keep it informative but direct. Do not drag it out. "
            f"User: {user_message}"
        )
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt
        )
        return jsonify({'response': response.text.strip()})

    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({'response': 'خطایی در ارتباط رخ داد. دوباره تلاش کن.'}), 200

# --- بخش تحلیل (بدون تغییر در ساختار، فقط برای پایداری) ---
@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        action = request.form.get('action')
        if 'image' not in request.files:
            return jsonify({'result': 'تصویری یافت نشد.'}), 200
        
        file = request.files['image']
        img_bytes = file.read()
        image = Image.open(io.BytesIO(img_bytes))

        if action == 'carbon':
            # فقط میزان کربن
            prompt = "Output ONLY the estimated carbon footprint in kg CO2e. No other text."
        else:
            # تحلیل کامل ۴ موردی
            prompt = (
                "Analyze this object immediately and concisely in 4 points: "
                "1. Name & Material, 2. Usage, 3. Composition, 4. Recycling method. "
                "Be helpful and direct."
            )

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[prompt, image]
        )
        
        return jsonify({'result': response.text.strip()})

    except Exception as e:
        print(f"Analyze Error: {e}")
        return jsonify({'result': 'خطا در پردازش. دوباره امتحان کن.'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
