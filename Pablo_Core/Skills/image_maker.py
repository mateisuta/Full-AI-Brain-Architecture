import os
import telebot
import replicate
import requests
import thread_context

def generate_image(prompt: str) -> str:
    """
    Generates a high-quality image based on the prompt using the uncensored FLUX model via Replicate.
    Saves the image locally and automatically sends it to the user's Telegram chat.
    Use this tool whenever the user asks you to create, generate, or draw a picture, mockup, or image.
    Make sure your prompt is extremely detailed for the best visual results.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    chat_id = getattr(thread_context.local_data, "chat_id", None)
    
    print(f"Generating image via Replicate for {user_id} with prompt: {prompt[:50]}...")
    
    try:
        import sys, os; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import genai_adapter as genai
        from google.generativeai.types import HarmCategory, HarmBlockThreshold
        
        safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }
        enhancer = genai.GenerativeModel("gemini-2.5-pro", safety_settings=safety_settings)
        enhanced_prompt = enhancer.generate_content(
            f"You are an elite Prompt Engineer for the FLUX photorealism model. The user requested: '{prompt}'. "
            f"Rewrite this prompt to be EXTREMELY detailed, photorealistic, and STRICTLY adhere to the user's exact subjects. "
            f"Do not hallucinate or change the subject. If they ask for something anatomically specific (like 'human ass cheeks'), make sure the prompt strictly specifies human anatomy so the image generator does not accidentally draw an animal. "
            f"Return ONLY the raw prompt text, nothing else."
        ).text
        
        print(f"Enhanced Prompt: {enhanced_prompt}")
        
        # Call Replicate FLUX Dev model for maximum quality
        output = replicate.run(
            "black-forest-labs/flux-dev",
            input={
                "prompt": enhanced_prompt,
                "megapixels": "1",
                "num_outputs": 1,
                "output_format": "jpg",
                "output_quality": 90,
                "aspect_ratio": "1:1",
                "num_inference_steps": 28,
                "guidance": 3.5,
                "disable_safety_checker": True
            }
        )
        
        # Replicate returns a list of URLs for the generated images
        if not output or len(output) == 0:
            return "ERROR: Replicate failed to generate an image."
            
        image_url = output[0]
        
        # Download the image
        response = requests.get(image_url)
        if response.status_code != 200:
            return f"ERROR: Failed to download image from Replicate URL. Status code: {response.status_code}"
            
        image_bytes = response.content
        
        # Save the image locally
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        images_dir = os.path.join(base_dir, "Pablo_Library", "Generated_Images")
        os.makedirs(images_dir, exist_ok=True)
        
        safe_name = "".join([c if c.isalnum() else "_" for c in prompt[:20]])
        filename = f"[{user_id}]_{safe_name}.jpg"
        filepath = os.path.join(images_dir, filename)
        
        with open(filepath, "wb") as f:
            f.write(image_bytes)
            
        print(f"Image saved to {filepath}")
        
        # Send via Telegram
        telegram_token = os.getenv("TELEGRAM_TOKEN")
        if chat_id and telegram_token:
            print("Sending generated image via Telegram...")
            bot = telebot.TeleBot(telegram_token)
            with open(filepath, "rb") as photo:
                bot.send_photo(chat_id, photo)
            return f"SUCCESS: Image generated and sent directly to the user via Telegram. Saved locally as {filename}."
        else:
            return f"SUCCESS: Image generated and saved locally as {filename}. (Telegram delivery skipped)"
            
    except Exception as e:
        return f"ERROR generating image via Replicate: {str(e)}"
