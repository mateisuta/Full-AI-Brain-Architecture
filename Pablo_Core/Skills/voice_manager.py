import os
import requests
from dotenv import load_dotenv

load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "YOUR_ELEVENLABS_KEY_HERE")
VOICE_ID = "EXAVITQu4vr4xnSDxMaL" # Bella (example)

def generate_voice_message(text: str, filename: str = "pablo_response.mp3") -> str:
    """
    Generates a human-sounding voice message from Pablo's text output using ElevenLabs TTS.
    Returns the absolute path to the generated MP3 file.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    audio_dir = os.path.join(base_dir, "System_Inbox", "Audio_Out")
    os.makedirs(audio_dir, exist_ok=True)
    
    output_path = os.path.join(audio_dir, filename)
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    data = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.5
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
            return output_path
        else:
            return f"ERROR: ElevenLabs API returned {response.status_code} - {response.text}"
    except Exception as e:
        return f"ERROR generating voice: {e}"
