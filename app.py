import os
from flask import Flask, render_template, request, jsonify
from google import genai # تغییر کرد بر اساس لیست تو

app = Flask(__name__)

# تنظیمات API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        # استفاده از متد جدید کتابخانه google-genai
        response = client.models.generate_content(
            model="gemini-2.0-flash", # یا هر مدلی که در اکانتت داری
            contents=user_message
        )
        ai_response = response.text
        return jsonify({"response": ai_response})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": f"خطا در ارتباط: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    # در آینده برای ارسال عکس از کتابخانه Pillow که در لیستت بود استفاده می‌کنیم
    return jsonify({"analysis": "در حال آماده‌سازی برای پردازش تصویر..."})

if __name__ == '__main__':
    app.run(debug=True)
