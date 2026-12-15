from flask import Flask, request, jsonify
from google import genai
from PIL import Image
import io
import os

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = "gemini-3.5-flash"

# اضافه کردن / در انتهای مسیرها برای جلوگیری از خطای 404
@app.route("/chat", methods=["POST"])
@app.route("/chat/", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "پیام ارسال نشده است."}), 400

        user_message = data["message"]
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=f"You are EcoCycle, a smart waste assistant. Help the user with recycling and environment questions in Persian. User says: {user_message}"
        )
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/analyze", methods=["POST"])
@app.route("/analyze/", methods=["POST"])
def analyze():
    try:
        if 'image' not in request.files:
            return jsonify({"error": "تصویری یافت نشد."}), 400

        file = request.files['image']
        action = request.form.get("action", "analyze")

        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))

        prompt = "Analyze this image for recycling in Persian." if action != "carbon" else "Analyze carbon footprint in Persian."

        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[prompt, img]
        )
        return jsonify({"result": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
