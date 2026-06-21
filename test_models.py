import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
print("API Key starts with:", api_key[:10] if api_key else "None")

try:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-flash-latest',
        contents='Sema jambo moja tu la Kiswahili',
    )
    print("Response SUCCESS:")
    print(response.text)
except Exception as e:
    print("Error:", e)
