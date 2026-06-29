import os
import thread_context

def save_memory(data_to_remember: str) -> str:
    """
    Saves information about the user, their preferences, or the current conversation.
    Use this when the user explicitly asks you to remember something, save a conversation, or document a fact about them.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_memory_dir = os.path.join(base_dir, "Short_Term_Memory", user_id)
    try:
        os.makedirs(user_memory_dir, exist_ok=True)
    except OSError:
        pass
    
    file_path = os.path.join(user_memory_dir, f"[{user_id}]_Saved_Data.md")
    
    try:
        mode = "a" if os.path.exists(file_path) else "w"
        with open(file_path, mode, encoding="utf-8") as f:
            f.write(f"\n- {data_to_remember}\n")
        return f"Successfully saved memory to {file_path}"
    except Exception as e:
        return f"ERROR saving memory: {str(e)}"

def save_short_information(category: str, fact: str) -> str:
    """
    Saves a globally accessible bite-sized fact or rule into the Short_Information directory.
    This information is shared across ALL users.
    Use this when the user teaches you a general fact, rule, or piece of knowledge.
    Category examples: 'Health', 'AI', 'Music', 'Rules', 'General'.
    """
    safe_category = "".join([c if c.isalnum() else "_" for c in category])
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    info_dir = os.path.join(base_dir, "Short_Information", safe_category)
    try:
        os.makedirs(info_dir, exist_ok=True)
    except OSError:
        pass
    
    file_path = os.path.join(info_dir, f"{safe_category}_Facts.md")
    
    try:
        mode = "a" if os.path.exists(file_path) else "w"
        with open(file_path, mode, encoding="utf-8") as f:
            f.write(f"\n- {fact}\n")
        return f"Successfully saved global fact to {file_path}"
    except Exception as e:
        return f"ERROR saving short information: {str(e)}"

def search_memory(query: str) -> str:
    """
    Scans Long_Term_Memory and Short_Term_Memory for files containing the given tags or keywords.
    Use this tool to find the exact filenames of past memories or research so you can read them with read_memory.
    Example query: '#health supplements'
    """
    import glob
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    search_dirs = [
        os.path.join(base_dir, "Short_Term_Memory", user_id),
        os.path.join(base_dir, "Long_Term_Memory", user_id)
    ]
    
    keywords = query.lower().split()
    results = []
    
    for d in search_dirs:
        if not os.path.exists(d):
            continue
            
        for filepath in glob.glob(os.path.join(d, "*.md")):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().lower()
                    
                matches = sum(1 for k in keywords if k in content)
                if matches > 0:
                    filename = os.path.basename(filepath)
                    folder_type = "Short_Term" if "Short_Term" in d else "Long_Term"
                    results.append((matches, filename, folder_type))
            except Exception:
                pass
                
    if not results:
        return f"No memories found matching '{query}'."
        
    results.sort(key=lambda x: x[0], reverse=True)
    
    output = f"Found {len(results)} matches for '{query}':\n\n"
    for r in results[:5]:
        output += f"- {r[1]} ({r[2]} Memory, {r[0]} keyword hits)\n"
        
    output += "\nUse your read_memory tool with the exact filename to read the full context."
    return output
