import os
import time
import threading
import sys, os; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import genai_adapter as genai
from Skills.pdf_maker import save_research_document

def run_autonomous_loop(goal: str, chat_id, bot, api_key: str):
    """
    Runs the overnight task loop asynchronously.
    It breaks the goal into sub-tasks, executes them, and passes them through a strict Judge for anti-slop verification.
    """
    def _loop():
        try:
            bot.send_message(chat_id, "Alright, I'm working on that in the background. This is a massive task, so give me a few minutes to process everything. I'll drop the final PDF here when it's done.")
            genai.configure(api_key=api_key)
            planner = genai.GenerativeModel("gemini-2.5-pro")
            
            plan_prompt = f"Break this massive goal into 3 to 5 distinct, sequential sub-tasks for a research compilation: {goal}. Return ONLY a numbered list."
            plan_text = planner.generate_content(plan_prompt).text
            tasks = [t.strip() for t in plan_text.split("\n") if t.strip()]
            
            # Using Pro for worker as well to ensure high baseline, but we could use Flash
            worker = genai.GenerativeModel("gemini-2.5-pro")
            judge = genai.GenerativeModel("gemini-2.5-pro")
            
            final_compilation = f"# Research Report: {goal}\n\n"
            
            for i, task in enumerate(tasks):
                
                # Worker Draft
                draft = worker.generate_content(f"Execute this task comprehensively: {task}.").text
                
                # Judge Stress Test (M7 / E4 Guardrail)
                judge_prompt = f"""
                [STRESS TEST PROTOCOL]
                Review the following draft. Strip away all generic filler, marketing fluff, and 'noisy corpus' text.
                Isolate the raw facts. If it hallucinates or lacks evidence, delete those parts.
                Return ONLY the refined, highly dense, actionable Markdown. DO NOT include pleasantries.
                
                DRAFT:
                {draft}
                """
                refined = judge.generate_content(judge_prompt).text
                
                final_compilation += f"## Phase {i+1}: {task}\n{refined}\n\n---\n\n"
                time.sleep(2) # Avoid aggressive rate limits
                
            filename = f"Deep_Research_{int(time.time())}"
            save_research_document(filename, final_compilation)
        except Exception as e:
            bot.send_message(chat_id, f"⚠️ Autonomous Loop Encountered an Error: {e}")

    # Start thread
    thread = threading.Thread(target=_loop)
    thread.start()
