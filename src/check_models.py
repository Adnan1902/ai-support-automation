import os
from google import genai
from dotenv import load_dotenv

# Load your API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Initialize client
client = genai.Client(api_key=api_key)

print("--- CHECKING AVAILABLE MODELS ---")
try:
    # List all models your key can access
    for m in client.models.list():
        # Only show generation models (filtering out embedding models for clarity)
        if "generateContent" in m.supported_actions:
            print(f"- {m.name}")
            
except Exception as e:
    print(f"Error listing models: {e}")