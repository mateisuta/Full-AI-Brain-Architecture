import os
from dotenv import load_dotenv
import google.generativeai as genai
from google.generativeai import caching

base_dir = "~/Desktop/Pablo_Core/"
load_dotenv(os.path.join(base_dir, '.env'))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

try:
    for c in caching.CachedContent.list():
        print(f"Found cache: {c.name}")
        try:
            model = genai.GenerativeModel.from_cached_content(cached_content=c)
            chat = model.start_chat()
            res = chat.send_message("hi")
            print(f"Success! {res.text}")
        except Exception as e:
            print(f"Failed to use cache {c.name}: {e}")
            print("Deleting cache...")
            c.delete()
except Exception as e:
    print(f"List error: {e}")
