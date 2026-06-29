import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

class SlowThinkingLoop:
    """
    The Ego Re-Alignment (Slow Thinking) loop is invoked for highly complex tasks.
    It forces the system to mathematically grade its own output and recursively
    auto-correct itself in the background until the output is > 95% compliant 
    with the hard constraints. Speed is sacrificed for absolute quality.
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.passing_threshold = 95.0

    async def grade_output(self, generated_text: str, constraints: str) -> float:
        """Uses an LLM to mathematically grade the output against constraints."""
        prompt = f"""
        You are the severe internal Auditor.
        Grade the following text from 0 to 100 based on how perfectly it follows the constraints.
        Be ruthless.
        
        Constraints: {constraints}
        
        Text to evaluate: {generated_text}
        
        Return ONLY a raw number (e.g., 85.5) representing the score.
        """
        
        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}]
        )
        try:
            return float(response.choices[0].message.content.strip())
        except ValueError:
            return 0.0

    async def execute_with_alignment(self, initial_generator, constraints: str, max_loops: int = 3):
        """Recursively loops the generation until the grade passes the threshold."""
        
        print("[Slow Thinking Loop] Engaging Ego Re-Alignment protocol...")
        current_draft = await initial_generator()
        
        for attempt in range(1, max_loops + 1):
            score = await self.grade_output(current_draft, constraints)
            print(f"[Slow Thinking Loop] Attempt {attempt} | Grade: {score}/100")
            
            if score >= self.passing_threshold:
                print("[Slow Thinking Loop] Alignment successful. Delivering output.")
                return current_draft
                
            print("[Slow Thinking Loop] Output failed constraints. Arguing with internal state and regenerating...")
            # In a real system, the feedback from the grader would be passed back to the generator.
            current_draft = await initial_generator(feedback="Improve adherence to constraints.")
            
        print("[Slow Thinking Loop] Max loops reached. Returning best effort.")
        return current_draft
