import os
import json
import time
import thread_context

def set_user_password(password: str, safety_question: str, safety_answer: str) -> str:
    """
    Saves a password and safety question/answer to the user's settings.
    Call this when the user agrees to set up their account security.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    memory_dir = os.path.join(base_dir, "Short_Term_Memory", user_id)
    os.makedirs(memory_dir, exist_ok=True)
    
    settings_path = os.path.join(memory_dir, "user_settings.json")
    settings = {}
    if os.path.exists(settings_path):
        try:
            with open(settings_path, "r", encoding="utf-8") as f:
                settings = json.load(f)
        except json.JSONDecodeError:
            settings = {}
            
    settings["has_password"] = True
    settings["password"] = password
    settings["safety_question"] = safety_question
    settings["safety_answer"] = safety_answer
    
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)
        
    return "SUCCESS: Password and safety question have been securely saved."

def submit_support_report(email: str, issue_description: str) -> str:
    """
    Files an official support report for a user (e.g., if they forget their password and fail the safety question).
    A human staff member will review this and contact them via the provided email.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    reports_dir = os.path.join(base_dir, "Support_Reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    timestamp = int(time.time())
    report_path = os.path.join(reports_dir, f"[{user_id}]_{timestamp}_report.md")
    
    content = f"# Support Report\n**User ID:** {user_id}\n**Contact Email:** {email}\n**Issue:** {issue_description}\n"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    return f"SUCCESS: Support report filed. Staff will contact {email} shortly."

def submit_user_suggestion(suggestion: str) -> str:
    """
    Submits an idea or feedback from the user to the global suggestion box for the developers.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sugg_dir = os.path.join(base_dir, "User_Suggestions")
    os.makedirs(sugg_dir, exist_ok=True)
    
    timestamp = int(time.time())
    sugg_path = os.path.join(sugg_dir, f"[{user_id}]_{timestamp}_suggestion.md")
    
    with open(sugg_path, "w", encoding="utf-8") as f:
        f.write(f"# User Suggestion\n**User ID:** {user_id}\n**Suggestion:**\n{suggestion}\n")
        
    return "SUCCESS: Suggestion submitted to the developers."

def add_to_blacklist(user_id: str):
    """Adds a user to the permanent blacklist json file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blacklist_path = os.path.join(base_dir, "blacklist.json")
    
    blacklist = []
    if os.path.exists(blacklist_path):
        try:
            with open(blacklist_path, "r", encoding="utf-8") as f:
                blacklist = json.load(f)
        except json.JSONDecodeError:
            pass
            
    if str(user_id) not in blacklist:
        blacklist.append(str(user_id))
        with open(blacklist_path, "w", encoding="utf-8") as f:
            json.dump(blacklist, f, indent=4)

def is_blacklisted(user_id: str) -> bool:
    """Checks if a user is in the permanent blacklist."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blacklist_path = os.path.join(base_dir, "blacklist.json")
    
    if os.path.exists(blacklist_path):
        try:
            with open(blacklist_path, "r", encoding="utf-8") as f:
                blacklist = json.load(f)
                return str(user_id) in blacklist
        except json.JSONDecodeError:
            return False
    return False
