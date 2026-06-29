import os
import json
import random
from database_interface import db_client
import genai_adapter as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

def run_memory_organizer(user_id: str):
    """
    Scans a user's unorganized conversations and automatically files them into
    Projects (Folders) or deletes them if they are useless one-off questions.
    """
    print(f"[Memory Organizer] Scanning unorganized sessions for user: {user_id}")
    
    try:
        # 1. Fetch unorganized sessions (The backend subagent will implement this)
        if not hasattr(db_client, 'get_unorganized_sessions'):
            print("[Memory Organizer] Waiting for Backend subagent to finish DB updates...")
            return
            
        unorganized_sessions = db_client.get_unorganized_sessions(user_id)
        if not unorganized_sessions:
            print("[Memory Organizer] No unorganized sessions found.")
            return

        # 2. Fetch existing projects
        existing_projects = db_client.get_projects(user_id)
        project_names = {p['id']: p['name'] for p in existing_projects}
        
        # 3. Setup Gemini API for autonomous classification
        safety_settings = [
            genai.types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
            genai.types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
            genai.types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
            genai.types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
        ]
        
        model = genai.GenerativeModel('gemini-3.5-flash', safety_settings=safety_settings)
        
        for session in unorganized_sessions:
            session_id = session['session_id']
            # Fetch the first few messages of the session to understand context
            history = db_client.get_chat_history(user_id, session_id=session_id)
            if not history:
                continue
                
            # Limit context to save tokens
            context_text = "\n".join([f"{msg['role']}: {msg['content'][:200]}" for msg in history[:5]])
            
            prompt = f"""
You are the Autonomous Memory Organizer for the Orbit's World neural drive.
Read the following conversation snippet and decide where it belongs.

Existing Projects: {json.dumps(project_names)}

Rules:
1. If the conversation is a useless "one-off" test (e.g. "hi", "test", "fuck you", "what time is it"), mark action as "DELETE".
2. If it fits perfectly into an existing project, mark action as "MOVE" and provide the existing project_id.
3. If it is a new, substantial topic that deserves its own folder, mark action as "CREATE", provide a short 2-3 word project_name, and leave project_id null.

Conversation Snippet:
{context_text}

Output ONLY raw JSON with keys: "action" (DELETE, MOVE, CREATE), "project_id" (int or null), "project_name" (str or null).
"""
            response = model.generate_content(prompt)
            try:
                decision = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
                
                if decision.get("action") == "DELETE":
                    print(f"🗑️ Deleting useless session: {session_id}")
                    db_client.delete_session(user_id, session_id)
                    
                elif decision.get("action") == "MOVE":
                    target_id = decision.get("project_id")
                    if target_id in project_names:
                        print(f"📁 Moving session {session_id} to project {target_id}")
                        db_client.assign_session_to_project(user_id, session_id, target_id)
                        
                elif decision.get("action") == "CREATE":
                    new_name = decision.get("project_name", "Untitled Project")
                    print(f"✨ Creating new project '{new_name}' and moving session {session_id}")
                    new_project_id = db_client.create_project(user_id, new_name)
                    db_client.assign_session_to_project(user_id, session_id, new_project_id)
                    # Update local cache so next iterations know about it
                    project_names[new_project_id] = new_name
            except Exception as parse_e:
                print(f"[Memory Organizer] JSON parsing failed: {parse_e}")
                
    except Exception as e:
        print(f"[Memory Organizer] Critical Error: {e}")
