# dashboard/services.py
import os
from dotenv import load_dotenv
# from google import genai
import google.generativeai as genai



load_dotenv()
# os.environ["GENAI_API_KEY"] = os.getenv("GEMINI_API_KEY")

# # Initialize GenAI client
# client = genai.Client()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


async def call_gemini_api(prompt: str) -> str:
    """
    Call Gemini 2.5 Flash via official client and return the bot response.
    """
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"(Gemini API error: {e})"


# ------------------------------------------------------------------------------------------


