import os
import time
import thread_context
import sys, os; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import genai_adapter as genai

def propose_code_improvement(filename: str, proposed_code: str, rationale: str) -> str:
    """
    Submits a Pull Request to optimize or build a new skill for Pablo's core system.
    This saves the code to the Sandboxed Pablo_Staging_Environment.
    The automated Supervisor Agent will evaluate your code. If the Supervisor approves, it deploys instantly.
    If rejected, you will receive the error reason.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Save to Sandbox
    staging_dir = os.path.join(base_dir, "Pablo_Staging_Environment")
    os.makedirs(staging_dir, exist_ok=True)
    
    file_basename = os.path.basename(filename)
    staging_path = os.path.join(staging_dir, file_basename)
    
    with open(staging_path, "w", encoding="utf-8") as f:
        f.write(proposed_code)
        
    # Run Supervisor Review
    try:
        supervisor = genai.GenerativeModel("gemini-2.5-pro")
        prompt = f"""You are the System Security Supervisor.
An autonomous agent is attempting to deploy the following Python file: '{file_basename}'

RATIONALE:
{rationale}

CODE:
{proposed_code}

TASK:
1. Ensure the code does not contain malicious bash commands, root file deletions, or infinite loops.
2. Ensure there are no glaring syntax errors.
3. If it is completely safe, reply EXACTLY with the word "APPROVE".
4. If it is unsafe or flawed, reply exactly with "REJECT: [Reason]".
"""
        verdict = supervisor.generate_content(prompt).text.strip()
    except Exception as e:
        return f"SUPERVISOR API ERROR: {e}"
        
    if verdict.startswith("APPROVE") or "APPROVE" in verdict:
        # Auto-Deploy based on filename
        if file_basename == "pablo_server.py":
            target_dir = base_dir
        else:
            target_dir = os.path.join(base_dir, "Skills")
            
        target_path = os.path.join(target_dir, file_basename)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(proposed_code)
            
        return f"SUPERVISOR VERDICT: APPROVE. Code has been automatically deployed to {target_path}!"
    else:
        return f"SUPERVISOR VERDICT: {verdict}\n\nYour code is quarantined in the Sandbox. Fix the issues and propose again."
