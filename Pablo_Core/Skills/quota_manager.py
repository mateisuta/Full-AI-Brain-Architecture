import os
import thread_context
import datetime
from database_interface import db_client

# Pricing Tier (In Dollars)
COST_LITE = 0.005      # Standard Gemini Flash Message
COST_PRO = 0.02        # Deep Focus Mode
COST_VISION = 0.05     # Processing heavy media (video/audio)
COST_COUNCIL = 0.15    # 5-Agent Model Council Debate

def _is_admin(user_id: str) -> bool:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    admin_path = os.path.join(base_dir, "admin_id.txt")
    if os.path.exists(admin_path):
        with open(admin_path, "r") as f:
            admin_id = f.read().strip()
        if str(user_id) == admin_id:
            return True
    return False

def check_and_deduct_quota(cost_in_dollars: float) -> bool:
    """
    Checks if the user has enough daily quota (in dollars) to perform an action.
    If so, deducts it and returns True. If not, returns False.
    """
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    today = str(datetime.datetime.now().date())
    is_admin = _is_admin(user_id)
    
    wallet = db_client.get_user_wallet(user_id)
    
    if not wallet or wallet.get("last_reset") != today:
        wallet = {
            "balance": 10.0 if is_admin else 1.0,
            "last_reset": today,
            "total_spent": wallet.get("total_spent", 0.0)
        }
    
    if "total_spent" not in wallet:
        wallet["total_spent"] = 0.0
        
    if wallet["balance"] >= cost_in_dollars:
        wallet["balance"] -= cost_in_dollars
        wallet["total_spent"] += cost_in_dollars
        db_client.update_user_wallet(user_id, wallet)
        return True
        
    return False

def get_wallet_balance() -> str:
    """Returns the current wallet balance formatted as a string."""
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    wallet = db_client.get_user_wallet(user_id)
    
    if wallet:
        bal = wallet.get("balance", 0.0)
        spent = wallet.get("total_spent", 0.0)
        return f"Balance: ${bal:.3f} | Total Lifetime Spent: ${spent:.3f}"
        
    return "Balance: $0.000 | Total Lifetime Spent: $0.000"
