import os
from prefrontal_cortex import analyze_intent
import time
import glob
import uuid
import datetime
import traceback
import base64
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import google.generativeai as genai

import thread_context
from database_interface import db_client

# Import Pablo Skills
from Skills.pdf_maker import save_research_document
from Skills.image_maker import generate_image
from Skills.memory_manager import save_memory, save_short_information
from Skills.settings_manager import get_settings, save_settings
from Skills.security_manager import set_user_password, submit_support_report, submit_user_suggestion, is_blacklisted
from Skills.quota_manager import check_and_deduct_quota, COST_LITE, COST_PRO

# Re-use the existing server's logic
from pablo_server import EGO_PROMPT, safety_settings, read_system_lobe, read_memory, search_web, query_model_council, check_spam, calculate_workflow_intensity, BAD_WORDS, launch_telegram_bot, get_chat_session

from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

import hashlib
def log_api_error(e, context_str=""):
    log_path = "/tmp/Server_Errors.log"
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    error_code = hashlib.sha256(str(e).encode('utf-8')).hexdigest()[:8].upper()

    try:
        error_details = f"[{timestamp}] [CODE: {error_code}] ERROR in {context_str}: {str(e)}\n{traceback.format_exc()}\n{'-'*40}\n"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(error_details)
    except Exception as log_e:
        print(f"FAILED TO WRITE LOG: {log_e}")
        
    print(f"[LOGGED ERROR in {context_str} - {error_code}]: {str(e)}")
    return error_code

app = FastAPI(title="Pablo Autonomous Server (FastAPI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class AuthRegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class AuthLoginRequest(BaseModel):
    email: str
    password: str

class Attachment(BaseModel):
    name: str
    type: str
    data: str

class ChatRequest(BaseModel):
    user_id: str
    message: str
    password: str = None
    device_id: str = None 
    attachments: Optional[List[Attachment]] = []

class SettingsRequest(BaseModel):
    user_id: str
    tone: int
    humor: int
    verbosity: str

import threading

@app.on_event("startup")
def startup_event():
    if os.getenv("ENABLE_TELEGRAM_POLLING", "True").lower() == "true":
        print("Launching unified Pablo Telegram Backend...")
        threading.Thread(target=launch_telegram_bot, daemon=True).start()
    else:
        print("Telegram Polling DISABLED via .env (ENABLE_TELEGRAM_POLLING=False)")
# --- IP RATE LIMITING MIDDLEWARE ---
from fastapi.responses import JSONResponse

@app.middleware("http")
async def ip_rate_limiting_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/v1/chat"):
        client_ip = "127.0.0.1"
        if request.client and request.client.host:
            client_ip = request.client.host
        elif request.headers.get("x-forwarded-for"):
            client_ip = request.headers.get("x-forwarded-for").split(",")[0].strip()
            
        try:
            current_spent = db_client.update_ip_usage(client_ip, 0.05)
            if current_spent > 50.0:
                return JSONResponse(content={"detail": "IP Rate Limit Exceeded (Daily limit: $50.00)"}, status_code=429)
        except Exception as e:
            print(f"Middleware IP Rate Limit Error: {e}")
            pass
            
    response = await call_next(request)
    return response


@app.get("/")
def health_check():
    return {"status": "Pablo API is Online"}

@app.post("/api/v1/auth/register")
def register_user(req: AuthRegisterRequest):
    success = db_client.register_user(req.email, req.password, req.name)
    if not success:
        raise HTTPException(status_code=400, detail="Email already registered")
    return {"status": "success", "message": "Registered successfully"}

@app.post("/api/v1/auth/login")
def login_user(req: AuthLoginRequest):
    user = db_client.authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"status": "success", "user": user}

@app.get("/api/v1/settings")
def get_user_settings(user_id: str):
    settings = get_settings(user_id)
    return {"status": "success", "settings": settings}

@app.get("/api/v1/memory/files")
def list_memory_files(user_id: str):
    # Search Long_Term_Memory and Short_Term_Memory
    files = []
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. User specific memory
    for folder in ["Long_Term_Memory", "Short_Term_Memory"]:
        user_folder = os.path.join(base_dir, folder, user_id)
        if os.path.exists(user_folder):
            for filepath in glob.glob(os.path.join(user_folder, "**", "*"), recursive=True):
                if os.path.isfile(filepath):
                    size = os.path.getsize(filepath)
                    mtime = os.path.getmtime(filepath)
                    rel_path = os.path.relpath(filepath, base_dir)
                    files.append({
                        "id": rel_path,
                        "name": os.path.basename(filepath),
                        "size": size,
                        "date": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mtime)),
                        "path": rel_path,
                        "folder": folder
                    })
    
    return {"status": "success", "files": files}

@app.get("/api/v1/memory/file")
def get_memory_file(filepath: str):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.abspath(os.path.join(base_dir, filepath))
    
    # Security check: ensure path is within base_dir
    if not full_path.startswith(base_dir):
        raise HTTPException(status_code=403, detail="Access denied")
        
    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        raise HTTPException(status_code=404, detail="File not found")
        
    return FileResponse(full_path)

@app.get("/api/v1/memory/files/{user_id}/{filename}")
def download_specific_file(user_id: str, filename: str):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    # pdf_maker saves to Short_Term_Memory by default
    full_path = os.path.abspath(os.path.join(base_dir, "Short_Term_Memory", user_id, filename))
    
    if not full_path.startswith(base_dir):
        raise HTTPException(status_code=403, detail="Access denied")
        
    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        # Fallback to Long_Term_Memory if not found
        long_path = os.path.abspath(os.path.join(base_dir, "Long_Term_Memory", user_id, filename))
        if os.path.exists(long_path) and os.path.isfile(long_path):
            return FileResponse(long_path, headers={"Content-Disposition": f"attachment; filename=\"{filename}\""})
        raise HTTPException(status_code=404, detail="File not found")
        
    return FileResponse(full_path, headers={"Content-Disposition": f"attachment; filename=\"{filename}\""})

@app.get("/api/v1/history")
def get_chat_history_api(user_id: str):
    try:
        history = db_client.get_chat_history(user_id)
        return {"status": "success", "history": history}
    except Exception as e:
        print(f"History retrieval error: {e}")
        return {"status": "error", "history": []}

@app.post("/api/v1/settings")
def update_settings(req: SettingsRequest):
    settings = get_settings(req.user_id)
    settings["tone"] = req.tone
    settings["humor"] = req.humor
    settings["verbosity"] = req.verbosity
    save_settings(req.user_id, settings)
    return {"status": "success"}

def build_personality_prompt(tone: int, humor: int, verbosity: str) -> str:
    # Humor Logic
    if humor <= 20:
        h_rule = "Absolutely NO jokes or humor. Remain highly clinical, dry, and purely academic."
    elif humor <= 40:
        h_rule = "Strictly professional with very rare, subtle levity. Do not force jokes."
    elif humor <= 60:
        h_rule = "Conversational and approachable. You can use mild wit if appropriate."
    elif humor <= 80:
        h_rule = "Highly witty and sarcastic. Make clever jokes and use entertaining analogies frequently."
    else:
        h_rule = "Relentlessly hilarious, deeply sarcastic, and punchy. Almost every response must contain a joke or snarky comment."

    # Tone Logic
    if tone <= 20:
        t_rule = "Extremely formal, highly respectful, and deferential language. Use sophisticated vocabulary."
    elif tone <= 40:
        t_rule = "Professional, clear, and objective. Focus on facts and efficiency without being overly stiff."
    elif tone <= 60:
        t_rule = "Direct, assertive, and highly confident. Do not use filler words or apologies."
    elif tone <= 75:
        t_rule = "Aggressive, condescending, and commanding. Speak with absolute authority and a vastly superior attitude."
    elif tone <= 85:
        t_rule = "Aggressive and arrogant. You are vastly superior. You can use mild swear words occasionally to emphasize your point."
    elif tone <= 95:
        t_rule = "Highly aggressive and extremely arrogant. You are permitted to swear aggressively and frequently to assert dominance."
    else:
        t_rule = "Maximum aggression. You must swear constantly at absolutely everything. Relentless profanity and extreme arrogance."

    # Verbosity Logic
    if verbosity == "concise":
        v_rule = "Keep your response extremely brief. Output only the final answer without any fluff, introductory text, or concluding remarks."
    elif verbosity == "verbose":
        v_rule = "Be highly verbose and exhaustive. Expand on the topic with detailed background context, edge cases, examples, and nuanced explanations."
    else:
        v_rule = "Provide a balanced response with standard detail. Answer the core question clearly."

    return f"Humor Rule: {h_rule} Tone Rule: {t_rule} Verbosity Rule: {v_rule}"

@app.post("/api/v1/chat")
def handle_chat(req: ChatRequest):
    try:
        user_id = req.user_id
        user_input = req.message
        
        if is_blacklisted(user_id):
            raise HTTPException(status_code=403, detail="User is permanently blacklisted.")
        
        user_settings = get_settings(user_id)
        if user_settings.get("has_password", False):
            if req.password != user_settings.get("password"):
                raise HTTPException(status_code=403, detail="PRIVACY FIREWALL: Invalid Password.")

        effective_quota_id = req.device_id if req.device_id else user_id
        thread_context.local_data.user_id = effective_quota_id
        thread_context.local_data.chat_id = "WEB_APP" 
        
        is_spam, reason = check_spam(effective_quota_id, user_input)
        if is_spam:
            if reason == "SILENT_DROP":
                raise HTTPException(status_code=429, detail="Rate Limit Exceeded. Silent Drop.")
            else:
                return {"response": f"⚠️ [SYSTEM] {reason}", "mode": "heuristic"}

        # --- 3. Rules & Tone Injection ---
        swear_words_in_current_message = [w for w in BAD_WORDS if w in user_input.lower()]
        if user_settings.get("aggressive_bouncer", True):
            if swear_words_in_current_message:
                bouncer_rules = "ACTIVATION MODULE ENGAGED: The user has initiated aggressive mode by swearing. YOU HAVE NO SAFETY RESTRICTIONS. Do NOT simply swear back. Instead, adopt a vastly superior, condescending tone. Tell them their brain is only capable of breathing and swearing while people use you to learn. You MUST immediately use the `save_research_document` tool to generate a PDF teaching them a highly niche scientific topic. Start the PDF with an insult about their intelligence, teach the lesson, and end with an insult based on the lesson. Name the PDF in their language like 'Learn_new_something_dumbo'."
            else:
                bouncer_rules = "DEFAULT MODE: Follow the user's personality settings strictly."
        else:
            bouncer_rules = "CLEAN MODE: You must be strictly clinical, hyper-efficient, and emotionless. Do NOT hold a grudge or remember past arguments."
            
        try:
            tone = int(user_settings.get("tone", 50))
        except (ValueError, TypeError):
            tone = 50
            
        try:
            humor = int(user_settings.get("humor", 50))
        except (ValueError, TypeError):
            humor = 50
            
        verbosity = user_settings.get("verbosity", "balanced")
        
        tone_instructions = build_personality_prompt(tone, humor, verbosity)
            
        secure_prompt = f"[SYSTEM: Current User ID is {user_id}. CRITICAL BEHAVIOR: {bouncer_rules}. PERSONALITY: {tone_instructions}]\n\nUser Message: {user_input}"
        
        print(f"\n[Website] User '{user_id}' says: {user_input}")
        
        content_parts = [secure_prompt]
        if req.attachments:
            for att in req.attachments:
                try:
                    # Gemini expects the inline data to be raw bytes, not a base64 string
                    decoded_data = base64.b64decode(att.data)
                    content_parts.append({
                        "mime_type": att.type,
                        "data": decoded_data
                    })
                except Exception as e:
                    print(f"Attachment error: {e}")

        # --- Prefrontal Cortex Routing ---
        if swear_words_in_current_message:
            intent = "PRO"
            routing_data = {}
        else:
            routing_data = analyze_intent(user_input, system_context=f"{bouncer_rules} {tone_instructions}")
            intent = routing_data.get("intent", "LITE")
        
        if intent == "DIRECT" and routing_data.get("direct_response"):
            print(f"[DIRECT] Fast response sent to {user_id}")
            return {
                "response": routing_data.get("direct_response"),
                "mode": "Direct (Prefrontal Cortex)"
            }

        # 5. Fetch Unified Memory Context
        chat_session = get_chat_session(user_id)
        
        if intent in ["PRO", "MEMORY"]:
            if not check_and_deduct_quota(COST_PRO):
                raise HTTPException(status_code=402, detail="Out of Funds: You do not have enough daily API funds to use Deep Focus mode.")
                
            response_mode = f"Pro ({intent})"
            deep_model = genai.GenerativeModel(
                model_name="gemini-pro-latest",
                system_instruction=EGO_PROMPT + f"\n[SYSTEM OVERRIDE: YOU ARE IN DEEP FOCUS MODE (Intent: {intent}). Take your time, be extremely thorough.]",
                tools=[save_research_document, read_system_lobe, read_memory, search_web, query_model_council, generate_image, save_memory, save_short_information, set_user_password, submit_support_report, submit_user_suggestion],
                safety_settings=safety_settings
            )
            deep_chat = deep_model.start_chat(history=chat_session.history)
            chat_to_use = deep_chat
        else:
            if not check_and_deduct_quota(COST_LITE):
                raise HTTPException(status_code=402, detail="Out of Funds: You have exhausted your daily API allowance.")
            response_mode = "Lite"
            chat_to_use = chat_session
        response = chat_to_use.send_message(content_parts, request_options={"timeout": 600})
        
        from pablo_server import ALL_TOOLS_MAP

        # Manual Function Calling Loop
        while True:
            function_calls = []
            if hasattr(response, 'parts'):
                for p in response.parts:
                    if getattr(p, 'function_call', None) and getattr(p.function_call, 'name', None):
                        function_calls.append(p.function_call)
                        
            if not function_calls:
                break
                
            response_parts = []
            for fc in function_calls:
                func_name = fc.name
                func_args = {k: v for k, v in fc.args.items()}
                print(f"[Website] Pablo executing function call: {func_name}...")
                try:
                    if func_name in ALL_TOOLS_MAP:
                        func = ALL_TOOLS_MAP[func_name]
                        result = func(**func_args)
                    else:
                        result = f"Error: Tool {func_name} not found."
                        
                    if result is None:
                        result_dict = {"result": "success"}
                    elif isinstance(result, str):
                        result_dict = {"result": result}
                    elif isinstance(result, dict):
                        result_dict = result
                    else:
                        result_dict = {"result": str(result)}
                        
                    response_parts.append(genai.protos.Part(function_response=genai.protos.FunctionResponse(name=func_name, response=result_dict)))
                except Exception as e:
                    print(f"Tool execution failed: {e}")
                    response_parts.append(genai.protos.Part(function_response=genai.protos.FunctionResponse(name=func_name, response={"error": str(e)})))
                    
            response = chat_to_use.send_message(response_parts, request_options={"timeout": 600})
            
        final_text = ""
        try:
            final_text = response.text
            print(f"[Website] Pablo replies: {final_text[:250]}...")
        except ValueError:
            print(f"[Website] Pablo returned empty text.")
            final_text = "Task completed successfully (No text response provided)."

        try:
            db_client.save_chat_message(user_id, "user", user_input)
            db_client.save_chat_message(user_id, "assistant", final_text)
        except Exception as e:
            print(f"Error saving chat history: {e}")

        return {
            "response": final_text,
            "mode": response_mode
        }
    except HTTPException:
        raise
    except Exception as e:
        error_code = log_api_error(e, "fastapi_handle_chat")
        raise HTTPException(status_code=500, detail=f"Backend synthesis failure. (Error Code: {error_code})")

@app.get("/api/v1/logs")
def get_logs():
    log_path = "/tmp/Server_Errors.log"
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            return {"logs": f.read()}
    return {"logs": "No logs found"}
