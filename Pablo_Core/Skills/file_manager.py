import os
import shutil
import thread_context

def move_to_research(filename: str) -> str:
    """
    Moves an uploaded file from the temporary System_Inbox permanently into the Research_Documents library.
    Use this tool ONLY when the user explicitly asks you to save, store, or move a file they just sent you into their research or library.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inbox_dir = os.path.join(base_dir, "System_Inbox")
    research_dir = os.path.join(os.path.dirname(base_dir), "Pablo_Library", "Research_Documents")
    
    # Secure filename resolution
    if not filename.startswith(f"[{user_id}]_"):
        secure_filename = f"[{user_id}]_{filename}"
    else:
        secure_filename = filename
        
    source_path = os.path.join(inbox_dir, secure_filename)
    
    # Fallback to check without secure prefix if not found (in case it was saved differently)
    if not os.path.exists(source_path):
        source_path = os.path.join(inbox_dir, filename)
        
    if not os.path.exists(source_path):
        return f"ERROR: Could not find '{filename}' in the System_Inbox. Ensure the file was actually uploaded and you have the correct name."
        
    # Ensure Research_Documents exists
    os.makedirs(research_dir, exist_ok=True)
    
    dest_path = os.path.join(research_dir, secure_filename)
    
    try:
        shutil.copy2(source_path, dest_path)
        return f"SUCCESS: The file '{filename}' has been permanently saved to the Research Documents library."
    except Exception as e:
        return f"ERROR saving file: {str(e)}"
