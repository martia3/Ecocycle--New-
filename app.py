import os
from google import genai

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

try:
    print("--- لیست مدل‌های در دسترس اکانت شما ---")
    for model in client.models.list():
        print(f"Model Name: {model.name}")
except Exception as e:
    print(f"خطا در دریافت لیست: {e}")
