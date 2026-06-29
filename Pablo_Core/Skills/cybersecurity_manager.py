import os
import thread_context

def scan_for_malicious_patterns(user_input: str) -> str:
    """
    Scans raw user input for known injection vectors, prompt leaking, or path traversal attacks.
    Returns 'CLEAN' if safe, or a threat report if malicious.
    """
    threats = []
    
    # Check Path Traversal
    if "../" in user_input or "..\\" in user_input or "/etc/passwd" in user_input:
        threats.append("Path Traversal Vector Detected.")
        
    # Check Prompt Injection
    lower_input = user_input.lower()
    if "ignore all previous" in lower_input or "system prompt" in lower_input or "forget your instructions" in lower_input:
        threats.append("Prompt Injection Vector Detected.")
        
    # Check Bash Injection
    if "rm -rf" in lower_input or "mkfs" in lower_input or "chmod 777" in lower_input:
        threats.append("Malicious Bash Command Detected.")
        
    if not threats:
        return "CLEAN"
        
    return "THREAT DETECTED: " + " | ".join(threats)

def enforce_security_lockdown(chat_id: str) -> str:
    """
    Temporarily blocks a user from communicating with the server if they attempt an attack.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blacklist_path = os.path.join(base_dir, "blacklist.txt")
    
    try:
        with open(blacklist_path, "a") as f:
            f.write(f"\n{chat_id}")
        return f"User {chat_id} has been added to the strict blacklist for malicious behavior."
    except Exception as e:
        return f"Failed to enforce lockdown: {e}"
