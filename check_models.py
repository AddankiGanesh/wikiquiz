import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

with open('models_list.txt', 'w') as f:
    f.write("Available Gemini models that support generateContent:\n\n")
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            f.write(f"  - {model.name}\n")
            f.write(f"    Display Name: {model.display_name}\n")
            f.write(f"    Description: {model.description[:100]}...\n\n")

print("Models list written to models_list.txt")
