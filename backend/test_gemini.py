
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: Gemini API key not found!")
    raise SystemExit(1)

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Introduce yourself as NIYAM in one short sentence."
    )

    print("\nGemini response:")
    print(response.text)

except Exception as e:
    print("\nGemini API error:")
    print(e)
