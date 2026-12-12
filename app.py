import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(____name__)

# ۱. تنظیم کلید از محیط رندر
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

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

model_name = get_text_model()

# دستور سیستمی را هم بسیار محکم‌تر کردیم
system_instruction = (
    "CRITICAL RULE: You are a direct-response engine. "
    "NEVER include thoughts, analysis, 'User says', or any formatting like '*' or 'Role:'. "
    "OUTPUT ONLY THE FINAL CONVERSATIONAL RESPONSE. "
    "If the user says hello, JUST say hello back. No extra text."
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
        # --- تغییر اصلی اینجاست ---
        # ما یک دستور "مجبورکننده" به انتهای پیام کاربر اضافه می‌کنیم
        forced_instruction = "\n\n(IMPORTANT: Respond ONLY with the final answer. Do not show your thinking process or any labels like 'Role' or 'User says'.)"
        full_prompt = user_message + forced_instruction
        
        response = model.generate_content(full_prompt)
        
        # پاکسازی نهایی: اگر مدل هنوز اشتباهاً ستاره یا عبارت خاصی آورد، حذفش می‌کنیم
        clean_reply = response.text.replace("* User says:", "").replace("* Role:", "").strip()
        
        return jsonify({"reply": clean_reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
