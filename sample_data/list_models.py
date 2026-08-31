import os
from google import genai
from dotenv import load_dotenv

load_dotenv(".env")
api_key = os.getenv("GEMINI_API_KEY")
print("API Key:", api_key[:15] + "..." if api_key else "None")

client = genai.Client(api_key=api_key)
try:
    print("Listing models...")
    for m in client.models.list():
        print(f"Name: {m.name}, Supported Actions: {m.supported_actions}")
except Exception as e:
    print("Error:", e)
