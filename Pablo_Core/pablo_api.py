from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import sys
import os

# Ensure Pablo_Core is in path
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(base_dir)

# Import Pablo's core skills and Google Generative AI
import google.generativeai as genai
from Skills.voice_manager import generate_voice_message
from pablo_server import model # We import the pre-configured model from the server

app = FastAPI(title="Pablo API Backend")

class ChatRequest(BaseModel):
    user_id: str
    message: str

class VoiceRequest(BaseModel):
    text: str
    voice_id: str = "EXAVITQu4vr4xnSDxMaL"

@app.get("/")
def read_root():
    return {"status": "Pablo API is running."}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Standard text-based chat endpoint.
    Sends message to Pablo's LLM and returns the text response.
    """
    try:
        # Start a chat session (in a real scenario, cache the chat object per user)
        chat = model.start_chat(history=[])
        response = chat.send_message(request.message)
        return {"user_id": request.user_id, "response": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/voice")
async def voice_endpoint(request: VoiceRequest):
    """
    Voice generation endpoint.
    Takes a text string and uses ElevenLabs to convert it to an MP3.
    """
    try:
        audio_path = generate_voice_message(request.text)
        if audio_path.startswith("ERROR"):
            raise HTTPException(status_code=500, detail=audio_path)
            
        return {"status": "success", "audio_file_path": audio_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# To run this server:
# pip install fastapi uvicorn pydantic requests
# uvicorn pablo_api:app --host 0.0.0.0 --port 8000
