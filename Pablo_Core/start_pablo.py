import os
import subprocess
import time
import sys

def main():
    print("🚀 Initializing Pablo Autonomous Engine...")
    
    # 1. Install pyngrok if missing
    try:
        from pyngrok import ngrok
    except ImportError:
        print("📦 Installing missing dependency: pyngrok")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyngrok", "uvicorn", "fastapi"])
        from pyngrok import ngrok
        
    from dotenv import load_dotenv, set_key
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    load_dotenv(env_path)
    
    auth_token = os.getenv("NGROK_AUTHTOKEN")
    if not auth_token:
        print("\n🔐 [NGROK AUTHENTICATION REQUIRED]")
        print("You can find your token at: https://dashboard.ngrok.com/get-started/your-authtoken")
        auth_token = input("Paste your Ngrok Authtoken here: ").strip()
        
        # Save it to .env so we never have to ask again
        with open(env_path, "a") as f:
            f.write(f"\nNGROK_AUTHTOKEN={auth_token}\n")
        print("✅ Token saved to .env!\n")
        
    ngrok.set_auth_token(auth_token)
        
    # 2. Start Uvicorn in the background
    print("⚙️ Starting Neural Backend (Uvicorn)...")
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "fastapi_server:app", "--host", "0.0.0.0", "--port", "8000"]
    )
    
    time.sleep(3) # Wait for server to boot
    if server_process.poll() is not None:
        print("❌ FATAL: Uvicorn failed to start. Check your Python environment.")
        return
        
    # 3. Establish the Static Ngrok Tunnel
    print("🌐 Establishing Static Ngrok Tunnel...")
    try:
        # Use the specific static domain that the frontend expects
        static_domain = "sheet-cautious-scientist.ngrok-free.dev"
        public_url = ngrok.connect(8000, domain=static_domain).public_url
        print(f"\n✅ SYSTEM ONLINE!")
        print(f"📡 Tunnel URL: {public_url}")
        print(f"🔥 The frontend can now seamlessly communicate with the backend.")
        print("\nPress CTRL+C to shutdown.")
        
        # Keep the script alive
        server_process.wait()
    except Exception as e:
        print(f"\n❌ NGROK ERROR: {e}")
        print("If you see an Auth error, make sure you ran: ngrok config add-authtoken <YOUR_TOKEN>")
        server_process.terminate()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down Pablo Engine...")
        server_process.terminate()
        try:
            ngrok.kill()
        except:
            pass

if __name__ == "__main__":
    main()
