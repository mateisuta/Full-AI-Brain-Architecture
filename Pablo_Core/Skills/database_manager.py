import sqlite3
import datetime
import os
import thread_context

def _get_db():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "pablo_core.db")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS memories
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, category TEXT, content TEXT, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS metrics
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, tokens_used INTEGER, cost_usd REAL, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS settings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, setting_key TEXT, setting_value TEXT, UNIQUE(user_id, setting_key))''')
    conn.commit()
    return conn

def save_structured_memory(category: str, content: str) -> str:
    """
    Saves information permanently into Pablo's SQLite Database.
    Categories can be 'Profile', 'Preferences', 'Facts', 'Ideas', etc.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    try:
        conn = _get_db()
        c = conn.cursor()
        now = datetime.datetime.now().isoformat()
        c.execute("INSERT INTO memories (user_id, category, content, timestamp) VALUES (?, ?, ?, ?)",
                  (user_id, category, content, now))
        conn.commit()
        conn.close()
        return f"SUCCESS: Memory saved to Database under category '{category}'."
    except Exception as e:
        return f"ERROR saving to Database: {e}"

def search_structured_memory(query: str) -> str:
    """
    Searches Pablo's SQLite Database for past memories.
    Matches the query against the content of the memories.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    try:
        conn = _get_db()
        c = conn.cursor()
        c.execute("SELECT category, content, timestamp FROM memories WHERE user_id=? AND content LIKE ?", (user_id, f"%{query}%"))
        rows = c.fetchall()
        conn.close()
        
        if not rows:
            return f"No memories found matching '{query}' in the database."
            
        output = f"Found {len(rows)} database records for '{query}':\n"
        for r in rows:
            output += f"[{r[2]}] (Category: {r[0]}): {r[1]}\n"
        return output
    except Exception as e:
        return f"ERROR searching Database: {e}"
        
def log_token_usage(tokens: int) -> str:
    """
    Logs token usage to the Database for quantifiable tracking.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    cost_per_1m = 1.00 # roughly $1 per 1M tokens for Gemini Pro
    cost_usd = (tokens / 1000000) * cost_per_1m
    try:
        conn = _get_db()
        c = conn.cursor()
        now = datetime.datetime.now().isoformat()
        c.execute("INSERT INTO metrics (user_id, tokens_used, cost_usd, timestamp) VALUES (?, ?, ?, ?)",
                  (user_id, tokens, cost_usd, now))
        conn.commit()
        conn.close()
        return f"Logged {tokens} tokens (${cost_usd:.4f})"
    except Exception as e:
        return f"ERROR logging tokens: {e}"
        
def get_efficiency_report() -> str:
    """
    Generates a dashboard report of total tokens used, total cost, and savings vs a $20/mo subscription.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    try:
        conn = _get_db()
        c = conn.cursor()
        c.execute("SELECT SUM(tokens_used), SUM(cost_usd) FROM metrics WHERE user_id=?", (user_id,))
        row = c.fetchone()
        conn.close()
        
        tokens = row[0] or 0
        cost = row[1] or 0.0
        savings = 20.00 - cost
        
        report = f"📊 **Pablo Efficiency Dashboard** 📊\n"
        report += f"- Total Tokens Processed: {tokens:,}\n"
        report += f"- Actual API Cost: ${cost:.4f}\n"
        report += f"- Cost of Premium Sub: $20.00\n"
        report += f"💰 **Total Money Saved: ${savings:.2f}**\n"
        return report
    except Exception as e:
        return f"ERROR generating report: {e}"

def update_setting(key: str, value: str) -> str:
    """
    Updates a specific setting for the user in the database.
    Use this when the user asks to change a setting like 'bouncer_mode' or 'swearing_allowed'.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    try:
        conn = _get_db()
        c = conn.cursor()
        c.execute("INSERT INTO settings (user_id, setting_key, setting_value) VALUES (?, ?, ?) ON CONFLICT(user_id, setting_key) DO UPDATE SET setting_value=excluded.setting_value", (user_id, key, value))
        conn.commit()
        conn.close()
        return f"SUCCESS: Setting '{key}' updated to '{value}'."
    except Exception as e:
        return f"ERROR updating setting: {e}"

def get_settings() -> str:
    """
    Retrieves all settings for the current user.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    try:
        conn = _get_db()
        c = conn.cursor()
        c.execute("SELECT setting_key, setting_value FROM settings WHERE user_id=?", (user_id,))
        rows = c.fetchall()
        conn.close()
        if not rows:
            return "No custom settings found. Using system defaults."
        
        output = "Current Settings:\n"
        for r in rows:
            output += f"- {r[0]}: {r[1]}\n"
        return output
    except Exception as e:
        return f"ERROR retrieving settings: {e}"
