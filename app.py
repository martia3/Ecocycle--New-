import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ۱. تنظیم کلید
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# ۲. پیدا کردن خودکار اولین مدل موجود در حساب تو
def get_available_model():
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Found model: {m.name}")
                return m.name
    except Exception as e:
        print(f"Error listing models: {e}")
    return None

# پیدا کردن مدل در لحظه شروع برنامه
SELECTED_MODEL_NAME = get_available_model()
if SELECTED_MODEL_NAME:
    model = genai.GenerativeModel(SELECTED_MODEL_NAME)
    print(f"Using model: {SELECTED_MODEL_NAME}")
else:
    model = None
    print("No supported model found!")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not model:
        return jsonify({"error": "No model available. Check API Key or Internet."}), 500
    
    user_message = request.json.get("message")
    try:
        response = model.generate_content(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
