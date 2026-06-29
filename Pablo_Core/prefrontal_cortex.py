import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, '.env'))

client = genai.Client(
    vertexai=True,
    api_key=os.getenv("GEMINI_API_KEY")
)

ROUTER_PROMPT = """You are Pablo's Prefrontal Cortex (MoE Dispatcher).
Your ONLY job is to analyze the user's input and route it to the correct lobe.

Available Intents:
- "DIRECT": Use this ONLY for extremely short, trivial inputs (e.g. "hi", "how are you", "what time is it", "thanks", "ok"). 
- "LITE": Standard conversational requests that require chat history but no complex tools.
- "PRO": Complex requests, deep research, coding tasks, generating PDFs, or anything requiring high cognitive load.
- "MEMORY": Explicit requests to search the Hippocampus or retrieve old conversations.

CRITICAL JSON RULES:
You must return a raw JSON object. Do not wrap it in markdown blockquotes.
Format:
{
    "intent": "DIRECT" | "LITE" | "PRO" | "MEMORY",
    "direct_response": "Only fill this if intent is DIRECT. Provide Pablo's final answer here. Otherwise empty string."
}
"""

def analyze_intent(user_input: str, system_context: str = "") -> dict:
    try:
        prompt = ROUTER_PROMPT
        if system_context:
            prompt += f"\n\n[CRITICAL PERSONALITY OVERRIDE: If your intent is DIRECT, your direct_response MUST completely adopt this exact persona: {system_context}]"
            
        safety_settings = [
            types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
        ]
        
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=f"{prompt}\n\nUser Input: {user_input}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                safety_settings=safety_settings
            )
        )
        try:
            data = json.loads(response.text.strip())
        except ValueError as ve:
            print(f"[Prefrontal Cortex] Safety trigger blocked response: {ve}")
            return {"intent": "DIRECT", "direct_response": "⚠️ [SYSTEM] My internal safety inhibitors triggered because the response was too aggressive. Please lower my aggression slider or change the topic."}
        
        # Fallback validation
        if "intent" not in data:
            return {"intent": "LITE", "direct_response": ""}
            
        return data
    except Exception as e:
        print(f"[Prefrontal Cortex] Routing error: {e}")
        # Default fallback to LITE if the router crashes
        return {"intent": "LITE", "direct_response": ""}
