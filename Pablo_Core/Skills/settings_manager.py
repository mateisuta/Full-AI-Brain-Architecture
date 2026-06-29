import os
import json

DEFAULT_SETTINGS = {
    "autonomous_profiling": True,
    "aggressive_bouncer": True,
    "spontaneous_images": False
}

def get_settings(user_id: str) -> dict:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_memory_dir = os.path.join(base_dir, "Short_Term_Memory", user_id)
    try:
        os.makedirs(user_memory_dir, exist_ok=True)
    except OSError:
        pass
    settings_file = os.path.join(user_memory_dir, f"[{user_id}]_settings.json")
    
    if os.path.exists(settings_file):
        try:
            with open(settings_file, "r") as f:
                settings = json.load(f)
                # Merge with defaults in case of new settings
                merged = DEFAULT_SETTINGS.copy()
                merged.update(settings)
                return merged
        except:
            return DEFAULT_SETTINGS.copy()
    else:
        return DEFAULT_SETTINGS.copy()

def save_settings(user_id: str, settings: dict):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_memory_dir = os.path.join(base_dir, "Short_Term_Memory", user_id)
    try:
        os.makedirs(user_memory_dir, exist_ok=True)
    except OSError:
        pass
    settings_file = os.path.join(user_memory_dir, f"[{user_id}]_settings.json")
    
    with open(settings_file, "w") as f:
        json.dump(settings, f, indent=4)

def toggle_setting(user_id: str, feature: str) -> str:
    settings = get_settings(user_id)
    feature_map = {
        "profiling": "autonomous_profiling",
        "swearing": "aggressive_bouncer",
        "images": "spontaneous_images"
    }
    
    if feature.lower() not in feature_map:
        return f"Unknown feature. Available toggles: {', '.join(feature_map.keys())}"
        
    actual_key = feature_map[feature.lower()]
    current_value = settings[actual_key]
    settings[actual_key] = not current_value
    
    save_settings(user_id, settings)
    state_str = "ON" if settings[actual_key] else "OFF"
    return f"Feature '{feature}' is now {state_str}."

def format_settings_ui(user_id: str) -> str:
    settings = get_settings(user_id)
    ui = "⚙️ **Pablo Settings Module** ⚙️\n\n"
    ui += f"1. Autonomous Profiling: **{'ON' if settings['autonomous_profiling'] else 'OFF'}**\n"
    ui += f"   *(Pablo learns your tone and facts in the background)*\n"
    ui += f"   Type `/toggle profiling` to change.\n\n"
    
    ui += f"2. Aggressive Bouncer (Swearing): **{'ON' if settings['aggressive_bouncer'] else 'OFF'}**\n"
    ui += f"   *(Pablo roasts you playfully when given bad prompts)*\n"
    ui += f"   Type `/toggle swearing` to change.\n\n"
    
    ui += f"3. Spontaneous Images: **{'ON' if settings['spontaneous_images'] else 'OFF'}**\n"
    ui += f"   *(Pablo occasionally sends unsolicited images based on conversation mood)*\n"
    ui += f"   Type `/toggle images` to change.\n"
    
    return ui
