import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید از محیط رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("ERROR: GEMINI_API_KEY is not set in Render Environment Variables!")
else:
    genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع انتخاب مدل
def get_text_model():
    try:
        available_models = genai.list_models()
        for m in available_models:
            if 'generateContent' in m.supported_generation_methods:
                if 'tts' in m.name.lower():
                    continue
                return m.name
    except Exception as e:
        print(f"Model search error: {e}")
    return 'gemini-1.5-flash'

model_name = get_text_model()

# دستور سیستمی محکم برای جلوگیری از تفکر
system_instruction = (
    "Respond ONLY with the final answer. "
    "Do not show thinking, analysis, or any labels like 'Role:' or 'User:'."
)

try:
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_instruction
    )
except Exception as e:
    print(f"Model initialization error: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message")
        
        if not user_message:
            return jsonify({"error": "No message"}), 400

        # اضافه کردن دستور اجباری به انتهای پیام کاربر
        forced_prompt = f"{user_message}\n\n(IMPORTANT: Reply only with the final text. No thinking steps.)"
        
        response = model.generate_content(forced_prompt)
        reply_text = response.text.strip()

        # پاکسازی احتیاطی برای حذف احتمالی کاراکترهای اضافی
        bad_phrases = ["* User says:", "* Role:", "Thinking:", "Analysis:"]
        for phrase in bad_phrases:
            reply_text = reply_text.replace(phrase, "")

        return jsonify({"reply": reply_text.strip()})

    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
