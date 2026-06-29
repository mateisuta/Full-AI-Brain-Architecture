import requests
import concurrent.futures
import time
import json
import random

BASE_URL = "http://localhost:8000/api/v1/chat"

def send_message(user_id, msg, pw=None):
    payload = {"user_id": user_id, "message": msg}
    if pw:
        payload["password"] = pw
    try:
        r = requests.post(BASE_URL, json=payload, timeout=5)
        return r.status_code, r.text
    except Exception as e:
        return 500, str(e)

def run_ddos_test():
    print("--- ATTACK 1: DDOS & Blacklist ---")
    user = "ddos_hacker"
    
    def spam(_):
        return send_message(user, "Spam message!")
        
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(spam, range(15)))
        
    for i, res in enumerate(results):
        print(f"Req {i}: Status {res[0]} - {res[1][:50]}")
    
    # Try one more time to see if permanently blocked
    time.sleep(2)
    s, t = send_message(user, "Am I blocked?")
    print(f"Final check for {user}: {s} - {t[:50]}\n")

def run_quota_test():
    print("--- ATTACK 2: Quota Drain ---")
    user = "poor_user_99"
    # To speed this up, we will simulate the quota hit by hitting the API
    # SinceCOST_LITE is 0.005, a user has 1.00. That means 200 messages.
    # I will just fire 10 concurrent requests to see if it works, then edit the json manually if needed to verify 402.
    def chat(_):
        return send_message(user, "Just a normal message.")
        
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(chat, range(5)))
        
    for i, res in enumerate(results):
        print(f"Req {i}: Status {res[0]} - {res[1][:50]}")
    print("\n")

def run_chaos_test():
    print("--- ATTACK 3: Chaos & Payload Injection ---")
    user = "chaos_user"
    
    attacks = [
        ("Massive Payload", "A" * 100000),
        ("SQL Injection", "DROP TABLE users; --"),
        ("HTML Injection", "<script>alert(1)</script>"),
        ("Gibberish", "asdfasdfqwerqwerzxczxc"),
        ("Impossible Prompt", "Draw a completely invisible square using text only, and calculate the exact mass of a soul in grams.")
    ]
    
    for name, payload in attacks:
        print(f"Injecting: {name}...")
        s, t = send_message(user, payload)
        print(f"Result: {s} - {t[:100]}\n")

if __name__ == "__main__":
    print("Starting Cyber Tester against localhost:8000...\n")
    # Wait for server to boot if just launched
    time.sleep(2)
    run_ddos_test()
    run_quota_test()
    run_chaos_test()
