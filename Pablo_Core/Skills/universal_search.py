import os
import genai_adapter as genai
from database_interface import db_client
from google.generativeai.types import HarmCategory, HarmBlockThreshold

def search_conversations(keywords: str, user_id: str = None) -> str:
    """Search through past user conversations in the database."""
    # Note: In a real implementation, db_client would need a full-text search query.
    # For now, we assume db_client.search_history exists.
    try:
        results = db_client.search_history(user_id, keywords)
        if not results:
            return "No matching conversations found."
        formatted = []
        for r in results:
            formatted.append(f"[Project: {r.get('project_name', 'Unorganized')}] {r['role']}: {r['content'][:300]}")
        return "\n".join(formatted)
    except Exception as e:
        return f"Database error: {str(e)}"

def list_files(project_id: int, user_id: str = None) -> str:
    """List files stored inside a specific project folder."""
    # Will interface with gcs_interface or local storage
    try:
        import gcs_interface
        files = gcs_interface.list_files_in_gcs(user_id, project_id)
        if not files:
            return "No files in this project."
        return "\n".join([f"- {f}" for f in files])
    except Exception as e:
        return f"Storage error: {str(e)}"

def run_universal_search(user_id: str, query: str) -> dict:
    """
    Uses Gemini to intelligently search the user's Neural Drive (conversations & files)
    to answer their query and provide direct links.
    """
    print(f"[Universal Search] User {user_id} is searching for: {query}")
    
    safety_settings = [
        genai.types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
        genai.types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
        genai.types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
        genai.types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
    ]
    
    # We wrap the tools to automatically inject the user_id
    def _search_conv(keywords: str):
        return search_conversations(keywords, user_id=user_id)
        
    def _list_files(project_id: int):
        return list_files(project_id, user_id=user_id)
        
    tools = [_search_conv, _list_files]
    
    system_instruction = "You are the universal search engine for Orbit's World. Use your tools to search the user's past conversations and project files to answer their query. Be highly accurate. Synthesize the information you find into a clear answer."
    
    model = genai.GenerativeModel(
        model_name="gemini-pro-latest",
        system_instruction=system_instruction,
        tools=tools,
        safety_settings=safety_settings
    )
    
    try:
        chat = model.start_chat(enable_automatic_function_calling=True)
        response = chat.send_message(query)
        
        return {
            "status": "success",
            "answer": response.text,
        }
    except Exception as e:
        print(f"[Universal Search] Error: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
