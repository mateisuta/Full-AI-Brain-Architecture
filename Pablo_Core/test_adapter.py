import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv
load_dotenv()
import genai_adapter as genai

def my_weather_tool(location: str) -> str:
    """Returns the weather in a given location."""
    return f"The weather in {location} is 72 degrees."

model = genai.GenerativeModel("gemini-pro-latest", tools=[my_weather_tool])
print("Starting chat with tools...")
chat = model.start_chat(enable_automatic_function_calling=True)
print("Sending message...")
response = chat.send_message("What's the weather in Paris?")
print("Response text:", response.text)
