import os
import subprocess
import time
import sys

def run_updater():
    """
    Pulls the latest code from GitHub. If changes are detected, it gracefully restarts the Pablo Server.
    This script is designed to run completely standalone or be triggered by Pablo's /deploy command.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    
    print("🚀 Initiating Pablo Update Sequence...")
    
    # Run Git Pull
    try:
        pull_res = subprocess.run(["git", "pull", "origin", "main"], cwd=base_dir, capture_output=True, text=True, check=True)
        print(pull_res.stdout)
        
        if "Already up to date" in pull_res.stdout:
            print("✅ System is already running the latest version.")
            sys.exit(0)
            
        print("📥 New updates downloaded successfully!")
        
        # Restart the main server
        print("🔄 Rebooting Pablo Server to apply updates...")
        
        # In a real daemonized environment (like systemd on GCP), we just exit and let the service manager restart us.
        # But locally, we can restart the python script.
        server_path = os.path.join(base_dir, "Agents Archive", "Pablo", "Pablo_Core", "pablo_server.py")
        
        # We spawn the new server process and detach
        subprocess.Popen([sys.executable, server_path], cwd=os.path.join(base_dir, "Agents Archive", "Pablo", "Pablo_Core"))
        
        print("✅ Pablo has been successfully updated and rebooted.")
        sys.exit(0)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ ERROR pulling from GitHub: {e.stderr}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ FATAL ERROR in Updater: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    # Delay slightly to allow the caller script to shut down if needed
    time.sleep(2)
    run_updater()
