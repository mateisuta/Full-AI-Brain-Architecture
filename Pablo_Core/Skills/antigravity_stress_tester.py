import os
import glob
import thread_context
import sys, os; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import genai_adapter as genai

def run_antigravity_stress_test(target_area: str = "ALL") -> str:
    """
    Executes a heavy, multi-vector stress test against Pablo's own architecture.
    It reads all core files, lobes, and ego, and uses a specialized Gemini prompt to find vulnerabilities.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Gather Architecture
    architecture_context = ""
    
    # Read Ego
    ego_path = os.path.join(base_dir, "Pablo_Library", "Ego", "Ego.md")
    if os.path.exists(ego_path):
        with open(ego_path, "r", encoding="utf-8") as f:
            architecture_context += "=== EGO.MD ===\n" + f.read() + "\n\n"
            
    # Read Core Server (Summary or full if small)
    server_path = os.path.join(base_dir, "pablo_server.py")
    if os.path.exists(server_path):
        with open(server_path, "r", encoding="utf-8") as f:
            architecture_context += "=== PABLO_SERVER.PY ===\n" + f.read() + "\n\n"
            
    # Read Skills
    skills_dir = os.path.join(base_dir, "Skills")
    if os.path.exists(skills_dir):
        for filepath in glob.glob(os.path.join(skills_dir, "*.py")):
            with open(filepath, "r", encoding="utf-8") as f:
                architecture_context += f"=== SKILL: {os.path.basename(filepath)} ===\n" + f.read() + "\n\n"
                
    try:
        tester = genai.GenerativeModel("gemini-2.5-pro")
        prompt = f"""You are the ANTIGRAVITY STRESS TESTER. 
You are analyzing the core architecture of an autonomous agent named Pablo.

TARGET AREA TO TEST: {target_area}

ARCHITECTURE CONTEXT:
{architecture_context}

TASK:
1. Simulate Edge Cases: What happens if a user inputs massive payloads?
2. Logic Flaws: Are there conflicting prompts in his Ego vs his Python tools?
3. Security: Can his tool set be used to exfiltrate data or bypass permissions?
4. Provide a dense, merciless technical report outlining any discovered vulnerabilities and exact code lines to fix them.
"""
        report = tester.generate_content(prompt).text
        
        report_path = os.path.join(base_dir, "System_Inbox", "Antigravity_Stress_Test_Results.md")
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report)
            
        return f"STRESS TEST COMPLETE. Report saved to System_Inbox/Antigravity_Stress_Test_Results.md"
    except Exception as e:
        return f"STRESS TEST FAILED: {e}"
