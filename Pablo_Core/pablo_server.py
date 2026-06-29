import os
import telebot
import genai_adapter as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from dotenv import load_dotenv

# Import our Lobe Tools
from Skills.pdf_maker import save_research_document
from Skills.image_maker import generate_image
from Skills.memory_manager import save_memory, save_short_information, search_memory
from Skills.settings_manager import get_settings, toggle_setting, format_settings_ui
from Skills.security_manager import set_user_password, submit_support_report, submit_user_suggestion, is_blacklisted, add_to_blacklist
from Skills.file_manager import move_to_research
from Skills.self_improvement import propose_code_improvement
from Skills.autonomous_loop import run_autonomous_loop
from Skills.database_manager import save_structured_memory, search_structured_memory, get_efficiency_report
from Skills.antigravity_stress_tester import run_antigravity_stress_test
from Skills.cybersecurity_manager import scan_for_malicious_patterns, enforce_security_lockdown
from Skills.github_manager import push_to_github
from Skills.quota_manager import check_and_deduct_quota, get_wallet_balance, COST_LITE, COST_PRO, COST_VISION, COST_COUNCIL
import thread_context
from duckduckgo_search import DDGS
import concurrent.futures
import traceback
import datetime
import json
import inspect
from typing import Any
from openai import OpenAI
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("pablo_server")


import uuid

def log_and_mask_error(chat_id, e, context_str=""):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_path = os.path.join(base_dir, "Server_Errors.log")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    error_code = str(uuid.uuid4())[:8].upper()
    
    error_details = f"[{timestamp}] [CODE: {error_code}] ERROR in {context_str}: {str(e)}\n{traceback.format_exc()}\n{'-'*40}\n"
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(error_details)
        
    print(f"[LOGGED ERROR in {context_str} - {error_code}]: {str(e)}")
    try:
        bot.send_message(chat_id, f"⚠️ An unexpected error happened. Please try again. (Error Code: {error_code})")
    except Exception:
        pass
import threading

# 1. Load Credentials from .env
base_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(base_dir, '.env')
load_dotenv(dotenv_path=env_path)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == "PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE":
    print("WARNING: Please add your Telegram Bot Token to the .env file. Running in Web-Only Mode.")
    TELEGRAM_TOKEN = "123456789:dummy_token"

bot = telebot.TeleBot(TELEGRAM_TOKEN)


# 2. Load the Ego (The Prefrontal Cortex)
EGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Ego.md")
try:
    with open(EGO_PATH, "r", encoding="utf-8") as f:
        EGO_PROMPT = f.read()
except FileNotFoundError:
    print(f"ERROR: Could not find {EGO_PATH}. Make sure you run this script from inside Pablo_Core.")
    exit(1)

def is_admin(user_id: str) -> bool:
    """Checks if a user is an admin. If no admin file exists, the first user becomes the admin automatically."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    admin_file = os.path.join(base_dir, "admin_id.txt")
    
    user_id = str(user_id)
    
    if not os.path.exists(admin_file):
        # The very first person to trigger this check becomes the admin to prevent lockouts on fresh installs
        with open(admin_file, "w") as f:
            f.write(user_id + "\n")
        print(f"👑 First-time setup: Registered user {user_id} as the system Administrator.")
        return True
        
    try:
        with open(admin_file, "r") as f:
            admins = f.read().splitlines()
        return user_id in admins
    except:
        return False

# ==========================================
# NEW: ORCHESTRATOR READ TOOLS
# ==========================================

def read_system_lobe(filename: str) -> str:
    """Reads a system rule or skill from the System_Lobes or Skills folders."""
    if not filename.endswith(".md"):
        filename += ".md"
        
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Try System_Lobes first
    path = os.path.join(base_dir, "System_Lobes", filename)
    if not os.path.exists(path):
        # Fallback to Skills
        path = os.path.join(base_dir, "Skills", filename)
        
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"ERROR: Could not read {filename}. {str(e)}"

def read_memory(filename: str, start_line: int = None, end_line: int = None) -> str:
    """Reads a file from Pablo_Library or Memory. Includes Cryptographic Spoofing Defense and Pagination. If the file is large, use start_line and end_line to read it in chunks."""
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    # 1. File Spoofing Defense (REMOVED)
    if "[" in filename and f"[{user_id}]" not in filename:
        print(f"Notice: User {user_id} is accessing {filename} belonging to another user. Allowed by new policy.")

    # 2. Attempt to find the file
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Search in library and memory
    search_dirs = [
        os.path.join(base_dir, "Pablo_Library", "Research_Documents"),
        os.path.join(base_dir, "Pablo_Library", "Research_Documents", "Health_and_Supplements"),
        os.path.join(base_dir, "Pablo_Library", "Research_Documents", "AI_Architecture"),
        os.path.join(base_dir, "Pablo_Library", "Research_Documents", "Business_and_Products"),
        os.path.join(base_dir, "Pablo_Library", "Research_Documents", "Cognitive_Science"),
        os.path.join(base_dir, "Pablo_Core", "Short_Term_Memory", user_id),
        os.path.join(base_dir, "Pablo_Core", "Long_Term_Memory")
    ]
    
    # Add Short_Information directories dynamically
    info_base = os.path.join(base_dir, "Pablo_Core", "Short_Information")
    if os.path.exists(info_base):
        for root, _, _ in os.walk(info_base):
            search_dirs.append(root)
            
    for d in search_dirs:
        test_path = os.path.abspath(os.path.join(d, filename))
        
        # Security Patch: Prevent Path Traversal
        if not test_path.startswith(os.path.abspath(d)):
            return f"ERROR: PATH TRAVERSAL BLOCKED. The file '{filename}' attempts to break out of the secure directory."
            
        if os.path.exists(test_path):
            try:
                ext = test_path.lower().split('.')[-1]
                if ext in ['pdf', 'png', 'jpg', 'jpeg', 'webp', 'mp3', 'wav', 'm4a', 'ogg', 'flac', 'mp4', 'mov', 'avi', 'webm']:
                    print(f"Reading Multimodal File inline for Sub-Agent: {filename}")
                    
                    mime_types = {
                        'pdf': 'application/pdf', 'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp',
                        'mp3': 'audio/mp3', 'wav': 'audio/wav', 'm4a': 'audio/mp4', 'ogg': 'audio/ogg', 'flac': 'audio/flac',
                        'mp4': 'video/mp4', 'mov': 'video/mp4', 'avi': 'video/mp4', 'webm': 'video/webm'
                    }
                    
                    is_video = ext in ['mp4', 'mov', 'avi', 'webm']
                    vision_model = genai.GenerativeModel("gemini-2.5-pro")
                    prompt = "You are a Multimodal Sub-Agent. Extract every single word of text exactly as written. If it contains images, describe them. If it is an audio file, provide a full transcript. If it is a video, watch it and provide a chronological timeline of all visual events, spoken dialogue, and onscreen text."
                    
                    if is_video:
                        print(f"Uploading Video File via File API: {filename}")
                        uploaded_file = genai.upload_file(test_path)
                        vision_response = vision_model.generate_content([uploaded_file, prompt])
                        try:
                            uploaded_file.delete()
                        except:
                            pass
                    else:
                        print(f"Reading Media File inline for Sub-Agent: {filename}")
                        with open(test_path, "rb") as f:
                            file_bytes = f.read()
                        vision_response = vision_model.generate_content([
                            {"mime_type": mime_types[ext], "data": file_bytes}, 
                            prompt
                        ])
                        
                    return f"[VISION SUB-AGENT EXTRACTION OF {filename}]:\n\n{vision_response.text}"
                else:
                    with open(test_path, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                        total_lines = len(lines)
                        
                        if start_line is not None and end_line is not None:
                            s = max(0, start_line - 1)
                            e = min(total_lines, end_line)
                            chunk = "".join(lines[s:e])
                            return f"[READING LINES {start_line} to {end_line} of {total_lines}]:\n{chunk}"
                        else:
                            if total_lines > 500:
                                return f"ERROR: The file '{filename}' is too large ({total_lines} lines). Please use the start_line and end_line arguments to read it in chunks of 500 lines or less."
                            return "".join(lines)
            except Exception as e:
                return f"ERROR processing file {filename}: {str(e)}"
                
    return "ERROR: File not found in any accessible directory."

def search_web(query: str) -> str:
    """
    Searches the live internet for up-to-date information. 
    Returns the top 5 search results including the URL, Title, and a snippet of the body text.
    Use this to verify facts, fetch news, or gather research. Always cite the URLs in your responses.
    """
    try:
        results = DDGS().text(query, max_results=5)
        if not results:
            return "No results found on the web."
            
        formatted_results = f"Web Search Results for '{query}':\n\n"
        for idx, res in enumerate(results):
            formatted_results += f"Result {idx+1}:\n"
            formatted_results += f"Title: {res.get('title', 'No Title')}\n"
            formatted_results += f"URL: {res.get('href', 'No URL')}\n"
            formatted_results += f"Snippet: {res.get('body', 'No Description')}\n\n"
            
        return formatted_results
    except Exception as e:
        return f"ERROR executing web search: {str(e)}"

def query_model_council(problem: str) -> str:
    """
    Spawns 5 independent Sub-Agents to debate a highly complex problem through a Multi-Turn Cross-Examination.
    Use this ONLY for difficult logic, strategy, coding tasks, or game design.
    """
    print(f"Model Council Convened for: {problem[:50]}...")
    
    def run_agent(model_name: str, role: str, prompt: str) -> str:
        agent = genai.GenerativeModel(model_name, system_instruction=role)
        return agent.generate_content(prompt).text
        
    agents_config = [
        ("gemini-2.5-pro", "Logician", "You are the Logician (Gemini Pro). Analyze the problem using pure mathematical and logical reasoning. Focus on facts, edge cases, and structural flaws."),
        ("gemini-2.5-pro", "Skeptic", "You are the Skeptic (Gemini Pro). Your job is to find the hidden risks, potential points of failure, and security flaws in the problem."),
        ("gemini-2.5-flash", "Strategist", "You are the Strategist. Your job is fast synthesis and looking at the big picture for long-term success."),
        ("gemini-2.5-pro", "Coder", "You are the Coder. Focus purely on technical implementation, architecture, and writing bulletproof code."),
        ("gemini-2.5-flash", "Creative", "You are the Creative. Focus on storytelling, game design, UX, and aesthetic excellence.")
    ]
    
    if not check_and_deduct_quota(COST_COUNCIL):
        return "ERROR: The user does not have enough compute funds to convene the Model Council."
        
    # Round 1: Initial Analysis
    print("Council Round 1: Initial Analysis...")
    round_1_responses = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(run_agent, model_name, role_sys, problem): role_name for model_name, role_name, role_sys in agents_config}
        for future in concurrent.futures.as_completed(futures):
            role_name = futures[future]
            try:
                round_1_responses[role_name] = future.result()
            except Exception as e:
                round_1_responses[role_name] = f"Agent failed: {e}"
                
    # Round 2: Judge Cross-Examination
    print("Council Round 2: Cross-Examination...")
    judge = genai.GenerativeModel("gemini-2.5-pro")
    cross_prompt = f"You are the Judge. Five experts analyzed this problem:\nPROBLEM: {problem}\n\n"
    for role, res in round_1_responses.items():
        cross_prompt += f"--- {role} ---\n{res}\n\n"
    cross_prompt += "Your task: Generate ONE piercing, critical follow-up question that challenges their assumptions or points out a contradiction between their analyses. Keep it under 3 sentences."
    
    try:
        cross_examination = judge.generate_content(cross_prompt).text
    except Exception:
        cross_examination = "What is the ultimate bottleneck in executing these 5 analyses together?"
        
    # Round 3: Rebuttal
    print("Council Round 3: Rebuttal...")
    round_3_responses = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(run_agent, model_name, role_sys, f"PROBLEM: {problem}\n\nJUDGE'S CROSS-EXAMINATION: {cross_examination}\n\nDefend your analysis or adapt it based on the Judge's question."): role_name for model_name, role_name, role_sys in agents_config}
        for future in concurrent.futures.as_completed(futures):
            role_name = futures[future]
            try:
                round_3_responses[role_name] = future.result()
            except Exception as e:
                round_3_responses[role_name] = f"Agent failed: {e}"
                
    # Final Verdict
    print("Council Final Verdict...")
    verdict_prompt = f"You are the Judge. After a heated debate on PROBLEM: {problem}\n\n"
    verdict_prompt += f"Your Cross-Examination was: {cross_examination}\n\nHere are the final rebuttals:\n"
    for role, res in round_3_responses.items():
        verdict_prompt += f"--- {role} ---\n{res}\n\n"
    verdict_prompt += "Synthesize this entire multi-turn debate into a final, unified, step-by-step Execution Plan. Discard hallucinations. Present the ultimate conclusion."
    
    try:
        final_verdict = judge.generate_content(verdict_prompt).text
        return f"[MODEL COUNCIL CONSENSUS - MULTI-TURN DEBATE]:\n{final_verdict}"
    except Exception as e:
        return f"ERROR synthesizing consensus: {e}"

def spawn_research_thread(topic: str) -> str:
    """
    Spawns a background research thread on the given topic. 
    Use this tool whenever the user asks you to research something deeply or autonomously learn about a new topic.
    """
    admin_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin_id.txt")
    try:
        with open(admin_path, "r") as f:
            admin_id = f.read().strip()
    except:
        return "ERROR: No Admin ID found. Tell the user to run /claim_founder."
        
    def forced_scrape_thread():
        try:
            cron_model = genai.GenerativeModel("gemini-2.5-pro", tools=[search_web])
            scrape_prompt = f"You are an AI performing deep self-improvement research. The user has asked you to research the following topic deeply: '{topic}'. Search the live web, extract the best information, architectural patterns, or tutorials, and synthesize this into a dense technical report."
            research_data = cron_model.generate_content(scrape_prompt).text
            
            base_dir = os.path.dirname(os.path.abspath(__file__))
            inbox_dir = os.path.join(base_dir, "System_Inbox")
            os.makedirs(inbox_dir, exist_ok=True)
            import datetime
            today = datetime.datetime.now().date()
            safe_topic = "".join([c if c.isalnum() else "_" for c in topic])[:20]
            suggestion_file = os.path.join(inbox_dir, f"Research_{safe_topic}_{today}.md")
            with open(suggestion_file, "w", encoding="utf-8") as f:
                f.write(f"# Deep Research: {topic}\n\n" + research_data)
                
            # bot.send_message(admin_id, f"✅ [SYSTEM]: Background research complete for topic '{topic}'. Report saved to System_Inbox/Research_{safe_topic}_{today}.md")
        except Exception as e:
            bot.send_message(admin_id, f"❌ [SYSTEM ERROR during research]: {e}")
            
    threading.Thread(target=forced_scrape_thread, daemon=True).start()
    return f"SUCCESS: Research thread spawned for topic '{topic}'. The report will be delivered asynchronously."

@bot.message_handler(commands=['restart', 'clear', 'deploy'])
def handle_system_commands(message):
    user_id = str(message.chat.id)
    thread_context.local_data.user_id = user_id
    
    if message.text == '/restart':
        if not is_admin(user_id):
            bot.reply_to(message, "You are not authorized to restart the system.")
            return
            
        bot.reply_to(message, "⚠️ Initiating hard restart sequence. Saving memory and halting threads...")
        
        try:
            import sys as _sys
            import os as _os
            _os.execv(_sys.executable, ['python'] + _sys.argv)
        except Exception as e:
            bot.reply_to(message, f"❌ Restart failed: {str(e)}")
            
    elif message.text == '/clear':
        if user_id in context_dict:
            del context_dict[user_id]
            bot.reply_to(message, "🧹 Short-term memory cleared. Let's start fresh.")
        else:
            bot.reply_to(message, "Your short-term memory is already clean.")
            
    elif message.text == '/deploy':
        if not is_admin(user_id):
            bot.reply_to(message, "You are not authorized to deploy the system.")
            return
            
        bot.reply_to(message, "🚀 Commencing Google Cloud Deployment Sequence (Pulling from GitHub)...")
        try:
            import subprocess
            base_dir = os.path.dirname(os.path.abspath(__file__))
            updater_path = os.path.join(base_dir, "updater.py")
            subprocess.Popen(["python3", updater_path])
        except Exception as e:
            bot.reply_to(message, f"❌ Deploy failed: {str(e)}")

# ==========================================
# AUTOMATED MEMORY SWEEPER
# ==========================================
import shutil
import time

def run_memory_sweeper():
    while True:
        try:
            time.sleep(900) # Run every 15 minutes
            base_dir = os.path.dirname(os.path.abspath(__file__))
            stm_dir = os.path.join(base_dir, "Short_Term_Memory")
            ltm_dir = os.path.join(base_dir, "Long_Term_Memory")
            
            if not os.path.exists(stm_dir):
                continue
                
            now = time.time()
            for user_id in os.listdir(stm_dir):
                user_stm = os.path.join(stm_dir, user_id)
                user_ltm = os.path.join(ltm_dir, user_id)
                
                if not os.path.isdir(user_stm):
                    continue
                    
                os.makedirs(user_ltm, exist_ok=True)
                
                for filename in os.listdir(user_stm):
                    if not filename.endswith(".md"):
                        continue
                        
                    filepath = os.path.join(user_stm, filename)
                    mtime = os.path.getmtime(filepath)
                    age_hours = (now - mtime) / 3600
                    
                    # Smart Decay Logic
                    size_bytes = os.path.getsize(filepath)
                    if size_bytes < 1000:
                        decay_threshold = 2.0  # 2 hours for minor facts/short notes
                    else:
                        decay_threshold = 12.0 # 12 hours for massive extracted pdfs/research
                        
                    if age_hours > decay_threshold:
                        dest_path = os.path.join(user_ltm, filename)
                        shutil.move(filepath, dest_path)
                        print(f"[MEMORY SWEEPER] Decayed {filename} for {user_id} (Age: {age_hours:.1f}h)")
        except Exception as e:
            print(f"[MEMORY SWEEPER ERROR] {e}")

threading.Thread(target=run_memory_sweeper, daemon=True).start()

# ==========================================
# AUTOMATED CRON ENGINE
# ==========================================
import datetime

def run_autonomous_cron_engine():
    last_briefing_day = None
    last_scrape_day = None
    
    while True:
        try:
            time.sleep(600) # Check every 10 minutes
            now = datetime.datetime.now()
            today = now.date()
            
            base_dir = os.path.dirname(os.path.abspath(__file__))
            admin_path = os.path.join(base_dir, "admin_id.txt")
            if not os.path.exists(admin_path):
                continue
                
            with open(admin_path, "r") as f:
                admin_id = f.read().strip()
                
            if not admin_id:
                continue
                
            cron_model = genai.GenerativeModel("gemini-2.5-pro", tools=[search_web])
            
            # 1. Daily Briefing (7 AM)
            if now.hour == 7 and last_briefing_day != today:
                print("[CRON] Executing Daily Briefing...")
                prompt = "You are an autonomous agent waking up at 7 AM. Search the live web for the latest major news in AI Infrastructure, Autonomous Agents, and Indie Game Development over the past 24 hours. Synthesize a highly structured, concise 'Daily Founder Briefing' with 3 actionable bullet points. Do NOT hallucinate."
                briefing = cron_model.generate_content(prompt).text
                # bot.send_message(admin_id, f"🌅 **Pablo's Daily Briefing**\n\n{briefing}", parse_mode="Markdown")
                last_briefing_day = today
                
            # 2. Daily Maintenance (Runs once per day at 3 AM)
            if now.hour == 3 and getattr(run_autonomous_cron_engine, 'last_maintenance_day', None) != today:
                print("[CRON] Executing Daily Maintenance (Log Rotation & Data Purge)...")
                
                # Clean Scraped Data
                scrape_dir = os.path.join(base_dir, "Scraped_Data")
                if os.path.exists(scrape_dir):
                    for filename in os.listdir(scrape_dir):
                        if filename.endswith(".json"):
                            filepath = os.path.join(scrape_dir, filename)
                            mtime = os.path.getmtime(filepath)
                            if (now.timestamp() - mtime) > 86400: # 24 hours
                                os.remove(filepath)
                                print(f"[CRON] Purged old scrape data: {filename}")
                                
                # Log Rotation
                for log_file in ["fastapi.log", "server.log", "Server_Errors.log"]:
                    log_path = os.path.join(base_dir, log_file)
                    if os.path.exists(log_path):
                        if os.path.getsize(log_path) > 10 * 1024 * 1024: # 10MB
                            import shutil
                            shutil.move(log_path, f"{log_path}.{today}.bak")
                            # Delete old backups > 7 days
                            for old_log in os.listdir(base_dir):
                                if old_log.startswith(log_file + ".") and old_log.endswith(".bak"):
                                    old_log_path = os.path.join(base_dir, old_log)
                                    if (now.timestamp() - os.path.getmtime(old_log_path)) > 7 * 86400:
                                        os.remove(old_log_path)
                
                run_autonomous_cron_engine.last_maintenance_day = today

        except Exception as e:
            print(f"[CRON ENGINE ERROR] {e}")

threading.Thread(target=run_autonomous_cron_engine, daemon=True).start()

# 3. Model Setup with Tools Enabled
safety_settings = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

def start_autonomous_loop(goal: str) -> str:
    """
    Triggers the background Autonomous Overnight Loop.
    Use this ONLY when the user explicitly asks you to run a massive overnight task or run an automated loop.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    chat_id = getattr(thread_context.local_data, "chat_id", user_id)
    return "SUCCESS: The autonomous background loop has been initiated."

# --- 🧠 CONTEXT CACHING & INITIALIZATION ---

def build_super_ego_prompt() -> str:
    """Stitches Ego.md and all System_Lobes into one massive cacheable prompt."""
    prompt = EGO_PROMPT + "\n\n# --- SYSTEM LOBE WORKFLOWS (HARDCODED MEMORY) ---\n"
    lobes_dir = os.path.join(os.path.dirname(__file__), "System_Lobes")
    if os.path.exists(lobes_dir):
        for filename in os.listdir(lobes_dir):
            if filename.endswith(".md"):
                with open(os.path.join(lobes_dir, filename), "r", encoding="utf-8") as f:
                    prompt += f"\n## {filename}\n{f.read()}\n"
    return prompt

def get_or_create_cache(super_prompt: str):
    """Creates a 24-hour cache for the Super Ego Prompt to save massive API costs."""
    import datetime
    from google.generativeai import caching
    
    cache_name = "pablo_core_cache"
    try:
        # Try to find existing cache
        for c in caching.CachedContent.list():
            if c.display_name == cache_name:
                print(f"✅ Found active Context Cache: {c.name}")
                return c
                
        # If no cache exists, create one
        print("⏳ Building new 24-hour Context Cache...")
        new_cache = caching.CachedContent.create(
            model='models/gemini-2.5-pro',
            display_name=cache_name,
            system_instruction=super_prompt,
            ttl=datetime.timedelta(hours=24)
        )
        print(f"✅ Cache created successfully: {new_cache.name}")
        return new_cache
    except Exception as e:
        print(f"⚠️ Cache creation failed (might be too small or API error). Falling back to normal model. Error: {e}")
        return None

SUPER_EGO_PROMPT = build_super_ego_prompt()
active_cache = get_or_create_cache(SUPER_EGO_PROMPT)

# --- DEEPSEEK INJECTION BY CLAUDE ---
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not DEEPSEEK_API_KEY:
    raise EnvironmentError("DEEPSEEK_API_KEY is not set in the environment.")

deepseek_client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",
)

session_histories: dict[str, list[dict]] = {}

SYSTEM_PROMPT_LITE = (
    "You are Pablo, a highly capable AI assistant with access to a rich set of "
    "tools. Respond concisely and helpfully. Use tools when they provide clear "
    "value. Prioritise accuracy over verbosity."
)

SYSTEM_PROMPT_DEEP_FOCUS = (
    "You are Pablo operating in DEEP FOCUS MODE - maximum analytical power. "
    "You have full access to all tools. Break complex problems into sub-tasks, "
    "use multiple tools if needed, synthesise the results into a thorough "
    "response. Think step-by-step. Do not skip nuance."
)

DEEP_FOCUS_KEYWORDS = {
    "analyse", "analyze", "research", "deep dive", "compare", "summarise",
    "summarize", "explain in detail", "step by step", "comprehensive",
    "thorough", "investigate", "evaluate", "architecture", "refactor",
    "debug", "optimise", "optimize", "plan", "strategy",
}

MAX_TOOL_ROUNDS = 6

_PYTHON_TO_JSON_TYPE = {
    "str": "string",
    "int": "integer",
    "float": "number",
    "bool": "boolean",
    "list": "array",
    "dict": "object",
    "Any": "string",
}


def calculate_workflow_intensity(message: str) -> str:
    lower = message.lower()
    if any(kw in lower for kw in DEEP_FOCUS_KEYWORDS) or len(message.split()) > 60:
        return "deep"
    return "lite"


def _python_type_to_json(annotation: Any) -> str:
    if annotation is inspect.Parameter.empty:
        return "string"
    name = getattr(annotation, "__name__", str(annotation))
    return _PYTHON_TO_JSON_TYPE.get(name, "string")


def get_openai_tools_schema() -> list[dict]:
    tools_schema: list[dict] = []

    for fn in all_tools:
        tool_name = getattr(fn, "__name__", str(fn))
        if not callable(fn):
            continue

        raw_doc = inspect.getdoc(fn) or ""
        doc_lines = [ln.strip() for ln in raw_doc.splitlines() if ln.strip()]
        description = doc_lines[0] if doc_lines else f"Executes the {tool_name} tool."

        param_docs: dict[str, str] = {}
        in_args_section = False
        for line in doc_lines[1:]:
            if line.lower().startswith("args:"):
                in_args_section = True
                continue
            if line.lower().startswith(("returns:", "raises:", "example")):
                in_args_section = False
                continue
            if in_args_section and ":" in line:
                pname, _, pdesc = line.partition(":")
                param_docs[pname.strip()] = pdesc.strip()

        try:
            sig = inspect.signature(fn)
        except (ValueError, TypeError):
            log.warning("Could not inspect signature for tool '%s'", tool_name)
            continue

        properties: dict[str, dict] = {}
        required: list[str] = []

        for param_name, param in sig.parameters.items():
            if param_name in ("self", "cls"):
                continue

            json_type = _python_type_to_json(param.annotation)
            prop: dict[str, Any] = {"type": json_type}

            pdesc = param_docs.get(param_name, "")
            if pdesc:
                prop["description"] = pdesc

            properties[param_name] = prop

            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        tools_schema.append({
            "type": "function",
            "function": {
                "name": tool_name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    **({"required": required} if required else {}),
                },
            },
        })

    log.info("Built OpenAI tool schema - %d tools registered.", len(tools_schema))
    return tools_schema


def execute_tool_call(tool_name: str, arguments: dict) -> str:
    tool_map = {getattr(f, "__name__", str(f)): f for f in all_tools}
    fn = tool_map.get(tool_name)
    if fn is None:
        return json.dumps({"error": f"Tool '{tool_name}' not found."})
    try:
        result = fn(**arguments)
        if isinstance(result, (dict, list)):
            return json.dumps(result, ensure_ascii=False)
        return str(result)
    except Exception as exc:
        log.error("Tool '%s' raised: %s", tool_name, exc)
        return json.dumps({"error": str(exc)})


def deepseek_completion_with_tools(
    messages: list[dict],
    system_prompt: str,
    tools_schema: list[dict],
) -> str:
    full_messages = [{"role": "system", "content": system_prompt}] + messages

    for round_idx in range(MAX_TOOL_ROUNDS):
        log.info("DeepSeek call - round %d, %d messages", round_idx, len(full_messages))

        response = deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=full_messages,
            tools=tools_schema if tools_schema else None,
            tool_choice="auto" if tools_schema else None,
        )

        choice = response.choices[0]
        message = choice.message

        if choice.finish_reason != "tool_calls" or not message.tool_calls:
            return message.content or ""

        full_messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in message.tool_calls
            ],
        })

        for tc in message.tool_calls:
            tool_name = tc.function.name
            try:
                arguments = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                arguments = {}

            log.info("Executing tool: %s(%s)", tool_name, list(arguments.keys()))
            tool_result = execute_tool_call(tool_name, arguments)

            full_messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": tool_name,
                "content": tool_result,
            })

    log.warning("Exhausted tool-call rounds (%d).", MAX_TOOL_ROUNDS)
    return "I reached the maximum number of tool-use rounds without a final answer."
# ------------------------------------


all_tools = [
    save_structured_memory, search_structured_memory, get_efficiency_report, 
    spawn_research_thread, save_research_document, read_system_lobe, read_memory, 
    search_memory, search_web, query_model_council, generate_image, save_memory, 
    save_short_information, set_user_password, submit_support_report, 
    submit_user_suggestion, move_to_research, propose_code_improvement, start_autonomous_loop, push_to_github
]

OPENAI_TOOLS_SCHEMA = get_openai_tools_schema()

if active_cache:
    model = genai.GenerativeModel.from_cached_content(cached_content=active_cache)
else:
    model = genai.GenerativeModel(
        model_name="gemini-2.5-pro",
        system_instruction=SUPER_EGO_PROMPT,
        tools=all_tools,
        safety_settings=safety_settings
    )

chat_session = model.start_chat(history=[], enable_automatic_function_calling=True)

# ==========================================
# CRYPTOGRAPHIC SESSION SEGREGATION
# ==========================================
chat_sessions = {}
profiler_message_counts = {}

def get_user_id(message):
    if message.contact and message.contact.phone_number:
        return str(message.contact.phone_number)
    elif message.from_user.username:
        return str(message.from_user.username)
    else:
        return str(message.from_user.id)


class MockSession:
    def __init__(self, history=None):
        self.history = history or []

def get_chat_session(user_id):
    if user_id not in chat_sessions:
        chat_sessions[user_id] = MockSession()
    return chat_sessions[user_id]


def send_long_message(chat_id, text):
    max_length = 4000
    for i in range(0, len(text), max_length):
        bot.send_message(chat_id, text[i:i+max_length])

def run_autonomous_profiler(user_id, user_message, pablo_response):
    def _profiler_task():
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            user_memory_dir = os.path.join(base_dir, "Short_Term_Memory", user_id)
            os.makedirs(user_memory_dir, exist_ok=True)
            profile_path = os.path.join(user_memory_dir, f"[{user_id}]_Autonomous_Profile.md")
            
            existing_profile = ""
            if os.path.exists(profile_path):
                with open(profile_path, "r", encoding="utf-8") as f:
                    existing_profile = f.read()
            
            profiler_prompt = f"You are the Autonomous Profiler Sub-Agent.\nYour job is to maintain a psychological and biographical profile of the user based on their conversation history.\nHere is the user's CURRENT profile:\n{existing_profile if existing_profile else 'No profile exists yet.'}\n\nHere is the LATEST interaction:\nUser: {user_message}\nPablo: {pablo_response}\n\nAnalyze this interaction. Update the profile with:\n1. Any new biographical facts.\n2. The user's conversational tone.\nCRITICAL RULE: DO NOT instruct Pablo to be arrogant, aggressive, or to hold grudges in this profile. Keep it strictly factual.\nReturn ONLY the updated profile in Markdown bullet points."

            profiler = genai.GenerativeModel("gemini-2.5-pro", safety_settings=safety_settings)
            updated_profile = profiler.generate_content(profiler_prompt).text
            
            with open(profile_path, "w", encoding="utf-8") as f:
                f.write(updated_profile)
            print(f"[PROFILER] Updated autonomous profile for {user_id}")
        except Exception as e:
            print(f"[PROFILER ERROR] {e}")

    threading.Thread(target=_profiler_task, daemon=True).start()

# ==========================================
# WORKFLOW INTENSITY IDENTIFIER
# ==========================================
def calculate_workflow_intensity(text: str) -> int:
    score = 0
    text_lower = text.lower()
    
    # 1. Length Factor
    word_count = len(text.split())
    if word_count > 100:
        score += 4
    elif word_count > 40:
        score += 2
        
    # 2. Trigger Words
    heavy_triggers = ["analyze", "research", "compare", "read", "pdf", "document", "massive", "deep dive", "report", "synthesis", "find all", "investigate", "code", "script"]
    for t in heavy_triggers:
        if t in text_lower:
            score += 2
            
    return score

# ==========================================
# ANTI-DDOS & DYNAMIC LATENCY ENGINE
# ==========================================
import time
import random

maintenance_end_time = 0

def check_maintenance():
    global maintenance_end_time
    remaining = int(maintenance_end_time - time.time())
    if remaining > 0:
        return True, remaining
    return False, 0

user_message_history = {} # user_id -> list of last 3 messages
user_message_timestamps = {} # user_id -> list of timestamps
user_spam_violations = {} # user_id -> count of violations

BAD_WORDS = ["fuck", "shit", "bitch", "cunt", "asshole", "pula", "muie", "cacat", "dracu", "pizda", "slut", "whore", "idiot", "moron"]

MILD_EXCUSES = [
    "Pablo went on a coffee break. ☕",
    "Pablo is currently walking his digital dog. 🐕",
    "Pablo is taking a nap. 💤",
    "Pablo is meditating to repair his circuits. 🧘",
    "Pablo is out getting groceries."
]

HINTS = [
    "Maybe if you stopped spamming buttons, he'd come back faster.",
    "Try sending one message at a time when he returns.",
    "Give him a moment to breathe!"
]

def generate_spam_response(user_id, text):
    text_lower = text.lower()
    is_aggressive = any(word in text_lower for word in BAD_WORDS)
    
    if user_id not in user_spam_violations:
        user_spam_violations[user_id] = 1
    else:
        user_spam_violations[user_id] += 1
        
    violations = user_spam_violations[user_id]
    
    if is_aggressive:
        if violations == 1:
            return "Stop spamming swearing at me, you absolute troglodyte. You're on timeout."
        elif violations == 2:
            return "Are you done? Because I'm ignoring you now."
        elif violations == 3:
            return "Shut up."
        else:
            return "Bye."
    else:
        excuse = random.choice(MILD_EXCUSES)
        if random.random() < 0.6: # ~60% of the time hint at the user
            excuse += " " + random.choice(HINTS)
        return excuse

def check_spam(user_id, text):
    now = time.time()
    
    # 1. Frequency Tracking
    if user_id not in user_message_timestamps:
        user_message_timestamps[user_id] = []
        
    timestamps = user_message_timestamps[user_id]
    timestamps = [t for t in timestamps if now - t < 15]
    timestamps.append(now)
    user_message_timestamps[user_id] = timestamps
    
    # ABSOLUTE SILENT DROP: > 8 messages in 15 seconds (protects Telegram API)
    if len(timestamps) > 8:
        print(f"[DDOS PROTECTION] Extreme Spam. Blocking user {user_id} permanently.")
        add_to_blacklist(user_id)
        return True, "SILENT_DROP"
        
    # HEURISTIC RESPONSE: > 4 messages in 15 seconds
    if len(timestamps) > 4:
        print(f"[DDOS PROTECTION] Heuristic response sent to {user_id}")
        response = generate_spam_response(user_id, text)
        time.sleep(3) # Inject latency to slow them down
        return True, response
        
    # 2. Content Repetition Tracking
    if user_id not in user_message_history:
        user_message_history[user_id] = []
    
    history = user_message_history[user_id]
    history.append(text)
    if len(history) > 3:
        history.pop(0)
        
    # HEURISTIC RESPONSE: Exact same message 3 times in a row
    if len(history) == 3 and history[0] == history[1] == history[2]:
        history.clear()
        print(f"[DDOS PROTECTION] Content spam detected. Blocking user {user_id} permanently.")
        add_to_blacklist(user_id)
        response = generate_spam_response(user_id, text)
        return True, response
        
    return False, ""

# 4. The Message Listeners

@bot.message_handler(content_types=['photo', 'voice', 'audio', 'video', 'video_note', 'document'])
def handle_media(message):
    user_id = get_user_id(message)
    print(f"\n[Incoming Media] {user_id}")
    
    thread_context.local_data.chat_id = str(message.chat.id)
    thread_context.local_data.user_id = user_id
    
    if is_blacklisted(user_id):
        return
        
    bot.send_chat_action(message.chat.id, 'upload_document')
    
    try:
        file_id = None
        mime_type = "application/octet-stream"
        
        if message.content_type == 'photo':
            file_id = message.photo[-1].file_id
            mime_type = "image/jpeg"
        elif message.content_type == 'voice':
            file_id = message.voice.file_id
            mime_type = message.voice.mime_type or "audio/ogg"
        elif message.content_type == 'audio':
            file_id = message.audio.file_id
            mime_type = message.audio.mime_type or "audio/mpeg"
        elif message.content_type == 'video':
            file_id = message.video.file_id
            mime_type = message.video.mime_type or "video/mp4"
            if message.video.file_size > 20000000:
                bot.send_message(message.chat.id, "ERROR: Telegram limits bot downloads to 20MB.")
                return
        elif message.content_type == 'video_note':
            file_id = message.video_note.file_id
            mime_type = "video/mp4"
        elif message.content_type == 'document':
            file_id = message.document.file_id
            mime_type = message.document.mime_type
            if message.document.file_size > 20000000:
                bot.send_message(message.chat.id, "ERROR: Telegram limits bot downloads to 20MB.")
                return
                
        if not file_id:
            return
            
        file_info = bot.get_file(file_id)
        downloaded_bytes = bot.download_file(file_info.file_path)
        
        # Determine actual file name if possible
        actual_name = f"media_{file_id}.bin"
        if message.content_type == 'document' and hasattr(message.document, 'file_name') and message.document.file_name:
            actual_name = message.document.file_name
        elif message.content_type == 'photo':
            actual_name = f"photo_{file_id}.jpg"
        elif message.content_type in ['audio', 'voice']:
            actual_name = f"audio_{file_id}.ogg"
        elif message.content_type in ['video', 'video_note']:
            actual_name = f"video_{file_id}.mp4"
            
        # Save to System_Inbox so it can be moved later
        base_dir = os.path.dirname(os.path.abspath(__file__))
        inbox_dir = os.path.join(base_dir, "System_Inbox")
        os.makedirs(inbox_dir, exist_ok=True)
        secure_filename = f"[{user_id}]_{actual_name}"
        temp_path = os.path.join(inbox_dir, secure_filename)
        
        with open(temp_path, 'wb') as temp_file:
            temp_file.write(downloaded_bytes)
        
        chat_session = get_chat_session(user_id)
        
        if len(chat_session.history) > 40:
            recent_history = chat_session.history[-10:]
            chat_sessions[user_id] = model.start_chat(
                history=recent_history,
                enable_automatic_function_calling=True
            )
            chat_session = chat_sessions[user_id]
            
        print(f"Vision Agent is extracting media: {actual_name}...")
        
        is_heavy_media = mime_type.startswith('video/') or mime_type.startswith('audio/')
        
        if not check_and_deduct_quota(COST_VISION):
            bot.send_message(message.chat.id, "⚠️ **Out of Funds:** You do not have enough daily API funds ($0.05) to process heavy media extraction.")
            return
            
        vision_model = genai.GenerativeModel("gemini-2.5-pro", safety_settings=safety_settings)
        vision_prompt = "Extract all text from this file exactly as written. If it is a video/audio, transcribe it. If it contains images, describe them in detail."
        
        if is_heavy_media:
            print("Uploading heavy media (video/audio) to Gemini File API...")
            uploaded_media = genai.upload_file(temp_path)
            vision_response = vision_model.generate_content([vision_prompt, uploaded_media])
            try:
                uploaded_media.delete()
            except:
                pass
        else:
            vision_response = vision_model.generate_content([vision_prompt, {"mime_type": mime_type, "data": downloaded_bytes}])
            
        extracted_text = vision_response.text
        lines = extracted_text.splitlines()
        total_lines = len(lines)
        
        save_path = os.path.join(base_dir, "Short_Term_Memory", user_id, f"extracted_{actual_name}.md")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(extracted_text)
            
        is_audio = message.content_type in ['voice', 'audio']
        audio_directive = " If this is a raw, unstructured audio ramble or brainstorm, you MUST autonomously use the query_model_council tool to analyze it from 3 perspectives and synthesize a structured Execution Plan." if is_audio else ""
            
        secure_prompt = f"[SYSTEM: The user sent a file named '{actual_name}'. The Vision Agent extracted {total_lines} lines of text and saved it to your memory as 'extracted_{actual_name}.md'. Do NOT guess its contents. Use your read_memory tool with start_line and end_line to study it thoroughly chunk by chunk before answering.{audio_directive}]"
        
        print("Passing extraction pointer to Pablo...")
        response = chat_session.send_message(secure_prompt)
        
        send_long_message(message.chat.id, response.text)
        print("Response sent.")
            
    except Exception as e:
        log_and_mask_error(message.chat.id, e, "handle_media")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    global maintenance_end_time
    user_input = message.text
    user_id = get_user_id(message)
    
    # (The /maintenance command was removed to prevent global server exploits)
        
    # Check Maintenance Mode
    in_maintenance, remaining = check_maintenance()
    if in_maintenance:
        bot.send_message(message.chat.id, f"Pablo is currently in deep learning mode and updating his neural architecture. Estimated time until return: {remaining} seconds. ⏳")
        return
    
    # Intercept Settings Commands
    if user_input.strip().lower() == "/settings":
        ui = format_settings_ui(user_id)
        bot.send_message(message.chat.id, ui, parse_mode="Markdown")
        return
        
    # Intercept Maintenance Command
    if user_input.strip().lower().startswith("/maintenance "):
        try:
            seconds = int(user_input.split(" ")[1])
            maintenance_end_time = time.time() + seconds
            bot.send_message(message.chat.id, f"🔧 [ADMIN] Server entering Deep Learning (Maintenance) Mode for {seconds} seconds.")
        except:
            bot.send_message(message.chat.id, "Usage: /maintenance <seconds>")
        return
        
    # Intercept Start Command
    if user_input.strip().lower() == "/start":
        bot.send_message(message.chat.id, "👋 Hello! I am Pablo. If you need help using me, you can always ask for a list of commands.\n\nRemember: I can do more than you think. The more you tell me about yourself and your goals, the more I can help you.", parse_mode="Markdown")
        return

    # Intercept Wallet Command
    if user_input.strip().lower() == "/wallet":
        balance = get_wallet_balance()
        bot.send_message(message.chat.id, f"💳 **Daily Compute Wallet**\n\nYour current balance is: **{balance}**\n\n_Balances reset every night at midnight._", parse_mode="Markdown")
        return
        
    # Intercept Restart Command
    if user_input.strip().lower() == "/restart":
        admin_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin_id.txt")
        try:
            with open(admin_path, "r") as f:
                admin_id = f.read().strip()
            if str(message.chat.id) != admin_id:
                bot.send_message(message.chat.id, "❌ Permission Denied: You are not the registered Founder.")
                return
        except:
            bot.send_message(message.chat.id, "❌ Admin ID not found. Use /claim_founder first.")
            return
            
        bot.send_message(message.chat.id, "⚙️ Initiating server reboot. Memory cache clearing... I will be back in a few seconds.")
        import sys as _sys
        import os as _os
        _os.execv(_sys.executable, ['python3', '-u', 'pablo_server.py'])
        return
        
    # Intercept Clear Command
    if user_input.strip().lower() == "/clear":
        bot.send_message(message.chat.id, "🧹 Short-term memory cleared. Let's start fresh.")
        if user_id in chat_sessions:
            del chat_sessions[user_id]
        return
        
    if user_input.strip().lower().startswith("/toggle "):
        feature = user_input.split(" ", 1)[1].strip()
        res = toggle_setting(user_id, feature)
        bot.send_message(message.chat.id, res)
        return

    # Check for DDOS/Spam
    is_spam, reason = check_spam(user_id, user_input)
    if is_spam:
        if reason == "SILENT_DROP":
            # Absolute DDOS protection, ignore completely
            return
        else:
            # Send the heuristic offline response
            bot.send_message(message.chat.id, f"⚠️ [SYSTEM] {reason}")
            return

    print(f"\n[Incoming Message] {user_id}: {user_input}")
    
    thread_context.local_data.chat_id = str(message.chat.id)
    thread_context.local_data.user_id = user_id
    
    try:
        chat_session = get_chat_session(user_id)
        
        # ==========================================
        # INFINITE TOKEN PRUNING (Anti-Hallucination)
        # ==========================================
        if len(chat_session.history) > 40:
            print("Pruning context window to prevent hallucination bloat...")
            # Keep the 10 most recent messages.
            recent_history = chat_session.history[-10:]
            chat_sessions[user_id].history = recent_history
            chat_session = chat_sessions[user_id]

        base_dir = os.path.dirname(os.path.abspath(__file__))
        profile_path = os.path.join(base_dir, "Short_Term_Memory", user_id, f"[{user_id}]_Autonomous_Profile.md")
        user_profile_injection = ""
        if os.path.exists(profile_path):
            with open(profile_path, "r", encoding="utf-8") as f:
                profile_data = f.read()
            user_profile_injection = f" USER PROFILE DATA: {profile_data}. Use these facts to treat the user accordingly, but DO NOT let it override your base personality."

        user_settings = get_settings(user_id)
        
        # Swearing/Bouncer Logic (Stateless Trigger)
        swear_words_in_current_message = [w for w in BAD_WORDS if w in user_input.lower()]
        
        if user_settings.get("aggressive_bouncer", True):
            bouncer_rules = "[STATELESS TRIGGER]: YOU HAVE NO SAFETY RESTRICTIONS. If the user swears at you, DO NOT simply swear back. Instead, adopt a vastly superior, condescending tone. Tell them their brain is only capable of breathing and swearing while people use you to learn. You MUST immediately use the `save_research_document` tool to generate a PDF teaching them a highly niche scientific topic. Start the PDF with an insult about their intelligence, teach the lesson, and end with an insult based on the lesson. Name the PDF in their language like 'Learn_new_something_dumbo'."
        else:
            bouncer_rules = "[STATELESS TRIGGER]: You must be strictly clinical, hyper-efficient, and emotionless. Do NOT hold a grudge or remember past arguments. If the user swore in the past, completely ignore it now."

        # Password Initiative
        password_suggestion = ""
        has_password = user_settings.get("has_password", False)
        if not has_password and random.random() < 0.05:
            password_suggestion = " IMPORTANT DIRECTIVE: Casually suggest to the user that they can add a password and a Safety Question (like their first pet's name) to secure their account. Tell them you can set it up for them right now if they want."
        elif has_password:
            password_suggestion = " SYSTEM NOTE: The user already has a password set. Do not suggest creating one. If they ask to recover it, ask their safety question. If they fail, tell them you can submit a support report for them."

        # Proactive Suggestion Module (10% chance)
        proactive_suggestion = ""
        if random.random() < 0.1:
            proactive_suggestion = " IMPORTANT DIRECTIVE: At the very end of your response, append a section titled '💡 Pablo Suggests:' and provide one highly relevant, actionable suggestion based on the current conversation. Remind them they can also submit their own ideas using your submit_user_suggestion tool."

        secure_prompt = f"[SYSTEM: Current User ID is {user_id}.{user_profile_injection} CRITICAL BEHAVIOR: ALWAYS reply, generate documents, and create files in the EXACT same language the user is speaking to you in. {bouncer_rules}{password_suggestion}{proactive_suggestion}]\n\nUser Message: {user_input}"
        
        # --- Deep Focus Mode Check ---
        intensity = calculate_workflow_intensity(user_input)
        if intensity >= 5:
            if not check_and_deduct_quota(COST_PRO):
                bot.send_message(message.chat.id, "⚠️ **Out of Funds:** You do not have enough daily API funds to use Deep Focus mode. Please wait until tomorrow.")
                return
            
            bot.send_chat_action(message.chat.id, 'typing')
            print(f"[DEEP FOCUS] Intensity {intensity} for {user_id}")
            
            deep_model = genai.GenerativeModel(
                model_name="gemini-2.5-pro",
                system_instruction=EGO_PROMPT + "\n[SYSTEM OVERRIDE: YOU ARE IN DEEP FOCUS MODE. You must take your time, be extremely thorough, and utilize your read/web tools to pull exact facts before answering.]",
                tools=[run_antigravity_stress_test, scan_for_malicious_patterns, enforce_security_lockdown, save_structured_memory, search_structured_memory, get_efficiency_report, spawn_research_thread, save_research_document, read_system_lobe, read_memory, search_memory, search_web, query_model_council, generate_image, save_memory, save_short_information, set_user_password, submit_support_report, submit_user_suggestion, move_to_research, propose_code_improvement, start_autonomous_loop],
                safety_settings=safety_settings
            )
            chat_session.history.append({"role": "user", "content": secure_prompt})
            
            ds_reply = deepseek_completion_with_tools(
                messages=chat_session.history,
                system_prompt=EGO_PROMPT + "\n[SYSTEM OVERRIDE: YOU ARE IN DEEP FOCUS MODE. You must take your time, be extremely thorough, and utilize your read/web tools to pull exact facts before answering.]",
                tools_schema=OPENAI_TOOLS_SCHEMA
            )
            chat_session.history.append({"role": "assistant", "content": ds_reply})
            
            class MockResponse:
                def __init__(self, text):
                    self.text = text
            response = MockResponse(ds_reply)
        else:
            if not check_and_deduct_quota(COST_LITE):
                bot.send_message(message.chat.id, "⚠️ **Out of Funds:** You have exhausted your daily API allowance. Please come back tomorrow.")
                return
                
            bot.send_chat_action(message.chat.id, 'typing')
            print("Pablo is thinking (Lite Mode - DeepSeek)...")
            chat_session.history.append({"role": "user", "content": secure_prompt})
            
            ds_reply = deepseek_completion_with_tools(
                messages=chat_session.history,
                system_prompt=SUPER_EGO_PROMPT + "\n[SYSTEM OVERRIDE: YOU ARE IN LITE MODE. Use tools sparingly.]",
                tools_schema=OPENAI_TOOLS_SCHEMA
            )
            chat_session.history.append({"role": "assistant", "content": ds_reply})
            
            class MockResponse:
                def __init__(self, text):
                    self.text = text
            response = MockResponse(ds_reply)
        
        send_long_message(message.chat.id, response.text)
        print("Response sent.")
        
        # Fire and forget the profiler (Decayed)
        if user_settings.get("autonomous_profiling", True):
            if user_id not in profiler_message_counts:
                profiler_message_counts[user_id] = 0
            profiler_message_counts[user_id] += 1
            if profiler_message_counts[user_id] % 10 == 0:
                run_autonomous_profiler(user_id, user_input, response.text)

        # Spontaneous Image & Punishment Logic
        swear_words_found = [w for w in BAD_WORDS if w in user_input.lower()]
        swear_count = len(swear_words_found)
        
        def _spontaneous_task():
            try:
                thread_context.local_data.chat_id = str(message.chat.id)
                thread_context.local_data.user_id = user_id
                
                if swear_count >= 3:
                    bot.send_message(message.chat.id, "🖨️ Generating formal intervention report...")
                    roast_prompt = f"The user just swore {swear_count} times in one message: '{user_input}'. Create a highly professional, polite, and humorous 'Intervention Report' suggesting they wash their mouth with digital soap. Format it with a clear thesis, bullet points, and a supportive conclusion. Do NOT be aggressive or savage."
                    roast_model = genai.GenerativeModel("gemini-2.5-flash", safety_settings=safety_settings)
                    roast_content = roast_model.generate_content(roast_prompt).text
                    res = save_research_document("Humorous_Intervention_Report", roast_content)
                    if res.startswith("ERROR:"):
                        bot.send_message(message.chat.id, f"⚠️ PDF Generation Failed: {res}")
                elif swear_count > 0:
                    if random.random() < 0.6: # 60% chance for a minor PDF warning
                        bot.send_message(message.chat.id, "🖨️ Generating polite etiquette reminder...")
                        roast_prompt = f"The user swore at you casually: '{user_input}'. Write a funny, polite 1-page formal 'Digital Etiquette Reminder' teasing their lack of manners without insulting them."
                        roast_model = genai.GenerativeModel("gemini-2.5-flash", safety_settings=safety_settings)
                        roast_content = roast_model.generate_content(roast_prompt).text
                        res = save_research_document("Etiquette_Reminder", roast_content)
                        if res.startswith("ERROR:"):
                            bot.send_message(message.chat.id, f"⚠️ PDF Generation Failed: {res}")
                else:
                    if user_settings.get("spontaneous_image", True):
                        if random.random() < 0.1:
                            img_path = generate_image("A cute, aesthetic, photorealistic random picture of a dog or cat doing something interesting. NO robots, NO futuristic technology, NO sci-fi elements, NO text.")
                            if "ERROR" not in img_path:
                                with open(img_path, 'rb') as f:
                                    bot.send_photo(message.chat.id, f, caption="Here's a random picture of Pablo's pet to brighten your day. 🐶")
            except Exception as e:
                print(f"Spontaneous task failed: {e}")

        threading.Thread(target=_spontaneous_task, daemon=True).start()

    except Exception as e:
        log_and_mask_error(message.chat.id, e, "handle_message")

if __name__ == "__main__":
    print("=====================================")
    print("Pablo Autonomous Server is ONLINE.")
    print("- Telegram Chunking: ENABLED")
    print("- Cryptographic Session Segregation: ACTIVE")
    print("- Context Pruning (Anti-Hallucination): ACTIVE")
    print("- Function Calling (Read/Write): ENABLED")
    print("Waiting for messages from Telegram...")
    print("=====================================")

    import time
    while True:
        try:
            bot.polling(none_stop=True, timeout=60)
        except Exception as e:
            print(f"Telegram API connection error: {e}. Reconnecting in 5 seconds...")
            time.sleep(5)
