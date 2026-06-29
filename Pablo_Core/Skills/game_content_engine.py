import json

# This module serves as the core Game Content Engine for Aethelgard.
# It converts raw user inputs into structured Game RPG data (Stats, Lore, Rarity).

def generate_character_from_concept(raw_description: str) -> str:
    """
    Takes a raw concept from the user (e.g., 'a rogue who uses shadow magic and daggers')
    and synthesizes a complete, balanced RPG character sheet in JSON format.
    """
    
    # In production, this would call the Gemini API with a strict JSON schema prompt.
    # We are simulating the architecture for the MVP.
    
    system_prompt = """
    You are the Game Content Engine.
    Analyze the user's raw description and generate a balanced RPG character.
    Must output strictly valid JSON with the following keys:
    - name, class, backstory
    - stats: hp, mana, strength, agility, intelligence
    - starting_equipment (Array of item names)
    - concept_art_prompt (A detailed prompt to generate an image of this character)
    """
    
    mock_output = {
        "name": "Shadow Weaver",
        "class": "Rogue",
        "backstory": f"Forged in the concept of: {raw_description}. This character strikes from the dark.",
        "stats": {
            "hp": 120,
            "mana": 80,
            "strength": 10,
            "agility": 25,
            "intelligence": 15
        },
        "starting_equipment": [
            "Rusty Obsidian Dagger",
            "Tattered Cloak of Shadows"
        ],
        "concept_art_prompt": "A stealthy rogue cloaked in dark shadows, wielding jagged obsidian daggers, cyberpunk dark fantasy aesthetic, volumetric lighting."
    }
    
    return json.dumps(mock_output, indent=4)

def calculate_item_drop(player_level: int, zone_difficulty: int) -> dict:
    """
    Generates a randomized loot drop when a player defeats an enemy.
    Incorporates the CS2 Float-Value economy math.
    """
    import random
    
    # Generate the CS2 Float Value (0.000 to 1.000)
    float_value = round(random.uniform(0.000, 1.000), 5)
    
    wear_tier = "Battle-Scarred"
    if float_value < 0.07:
        wear_tier = "Factory New"
    elif float_value < 0.15:
        wear_tier = "Minimal Wear"
    elif float_value < 0.38:
        wear_tier = "Field-Tested"
    elif float_value < 0.45:
        wear_tier = "Well-Worn"
        
    # Generate base item
    items = ["Iron Sword", "Leather Boots", "Health Potion", "Mystic Amulet"]
    dropped_item = random.choice(items)
    
    return {
        "item_name": dropped_item,
        "float_value": float_value,
        "wear_tier": wear_tier,
        "combat_power": player_level * zone_difficulty # Float value does NOT affect combat power
    }
