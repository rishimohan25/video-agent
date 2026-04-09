import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
try:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
    response = client.models.generate_content(
        model='gemini-1.5-flash-latest',
        contents='Explain how AI works',
    )
    print(response.text)
except Exception as e:
    print("Error:", e)
