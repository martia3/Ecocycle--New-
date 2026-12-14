import os
import io
import base64
import logging
from flask import Flask, request, jsonify, render_template, send_from_directory
from openai import OpenAI
from PIL import Image
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

# تنظیمات لاگ
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='templates')

# --- پیکربندی هوش مصنوعی ---
# کلید API از تنظیمات محیطی Render خوانده می‌شود
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL_NAME = "gpt-3.5-turbo"
VISION_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT_CHAT = (
    "You are the EcoCycle Smart Waste Assistant. Your goal is to help users "
    "identify waste, provide eco-friendly advice, and answer questions about recycling. "
    "Be concise, helpful, and friendly. Use Persian (Farsi) for all responses."
)

SYSTEM_PROMPT_ANALYSIS = (
    "You are an expert environmental scientist. Analyze the provided image of an object. "
    "Provide exactly four parts in your response, formatted clearly:\n"
    "1. What is the object?\n"
    "2. What is its use?\n"
    "3. Where is it commonly used?\n"
    "4. What materials is it made of?\n"
    "Respond strictly in Persian (Farsi)."
)

SYSTEM_PROMPT_CARBON = (
    "Analyze the object in the image and estimate its carbon footprint/impact. "
    "Provide ONLY a single line in this format: 'میزان کربن حاصل = [value/impact description]'. "
    "Do not add any other text or explanations. Respond in Persian."
)

# --- مسیرها (Routes) ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message:
        return jsonify({"error": "پیام خالی است"}), 400

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_CHAT},
                {"role": "user", "content": user_message}
            ],
            max_tokens=300,
            temperature=0.7
        )
        return jsonify({"reply": response.choices[0].message.content})
    except Exception as e:
        logger.error(f"Chat Error: {str(e)}")
        return jsonify({"error": f"خطا: {str(e)}"}), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'image' not in request.files:
        return jsonify({"error": "تصویری یافت نشد"}), 400

    file = request.files['image']
    action = request.form.get('action', 'analyze')

    try:
        image_bytes = file.read()
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        current_system_prompt = SYSTEM_PROMPT_CARBON if action == 'carbon' else SYSTEM_PROMPT_ANALYSIS

        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {"role": "system", "content": current_system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ],
                }
            ],
            max_tokens=500
        )
        return jsonify({"result": response.choices[0].message.content})
    except Exception as e:
        logger.error(f"Analysis Error: {str(e)}")
        return jsonify({"error": f"خطا: {str(e)}"}), 500

@app.route('/transcribe', methods=['POST'])
def transcribe():
    return jsonify({"text": "متن تستی صوتی"})

@app.route('/<path:path>')
def send_static(path):
    return send_from_directory('.', path)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
