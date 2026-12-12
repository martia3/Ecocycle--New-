import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید از محیط رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. تابع هوشمند برای پیدا کردن مدل مخصوص متن
def get_text_model():
    try:
        available_models = genai.list_models()
        for m in available_models:
            if 'generateContent' in m.supported_generation_methods:
                if 'tts' in m.name.lower():
                    continue
                return m.name
    except Exception as e:
        print(f"Error searching models: {e}")
    
    return 'gemini-1.5-flash'

# انتخاب مدل با یک دستورالعمل سیستمی (System Instruction) برای جلوگیری از تفکر بلندمدت
model_name = get_text_model()

# اینجا به مدل شخصیت و قانون می‌دهیم که فقط پاسخ نهایی را بفرستد
system_instruction = (
    "You are a helpful assistant for the FecoCycle project. "
    "Always reply directly with the final response. "
    "Never output your internal thinking steps, chain of thought, intent analysis, or markdown breakdown. "
    "Just give the clean final answer in the user's language."
)

model = genai.GenerativeModel(
    model_name=model_name,
    system_instruction=system_instruction
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        response = model.generate_content(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
