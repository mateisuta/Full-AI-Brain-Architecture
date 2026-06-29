import os
import json
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

class EgoRouter:
    """
    The Ego Router acts as the central decision engine.
    It evaluates the user's intent and scores every available 'lobe' (skill) 
    from 0.0 to 1.0. Any lobe scoring > 0.5 is queued for execution.
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.available_lobes = {
            "research_module": "Used for searching the web and extracting facts.",
            "creative_writer": "Used for drafting essays, code, or documentation.",
            "memory_retrieval": "Used when the user references past conversations."
        }

    async def evaluate_intent(self, user_prompt: str) -> list[str]:
        prompt = f"""
        You are the Ego Router of a cognitive architecture.
        Evaluate the following user prompt: "{user_prompt}"
        
        Score each of the following lobes from 0.0 to 1.0 based on how necessary they are to fulfill the user's request:
        {json.dumps(self.available_lobes, indent=2)}
        
        Return ONLY a JSON dictionary where keys are lobe names and values are floats.
        """
        
        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        
        scores = json.loads(response.choices[0].message.content)
        queued_lobes = [lobe for lobe, score in scores.items() if score > 0.5]
        
        print(f"[Ego Router] Queued Lobes: {queued_lobes}")
        return queued_lobes
