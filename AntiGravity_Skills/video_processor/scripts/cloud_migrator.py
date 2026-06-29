import os
import sys
import time
import shutil
import threading
import subprocess
from pathlib import Path

# --- Configuration ---
BUFFER_DIR = Path("/tmp/gopro_buffer").expanduser().resolve()
GOPRO_BACKUP_DIR = Path("~/Library/CloudStorage/GoogleDrive-you@gmail.com/My Drive/GoPro_Backups").expanduser().resolve()
MAX_BUFFER_SIZE_BYTES = 60 * 1024 * 1024 * 1024  # 60 GB
POLL_INTERVAL = 5  # seconds

# --- Helper Functions ---
def get_dir_size(directory):
    """Calculates the total size of a directory in bytes."""
    total_size = 0
    if not directory.exists():
        return 0
    for dirpath, _, filenames in os.walk(directory):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)
    return total_size

def format_size(size_bytes):
    """Formats bytes into human-readable GB."""
    return f"{size_bytes / (1024**3):.2f} GB"

# --- Downloader Thread ---
def downloader_thread():
    print("[Downloader] Starting...")
    os.makedirs(BUFFER_DIR, exist_ok=True)
    
    # In a real scenario, this would loop over media IDs from the GoPro API.
    # Since GoPro has no official API, we wrap the open-source CLI tool 'gopro-plus'
    # Usage: gopro-plus --token <AUTH_TOKEN> download --action download
    
    token = os.environ.get("GOPRO_AUTH_TOKEN")
    if not token:
        print("[Downloader] ERROR: GOPRO_AUTH_TOKEN environment variable not set.")
        print("[Downloader] Exiting thread.")
        return

    # This is a simulation of the download loop. We run the external tool, but 
    # we must ensure it doesn't violate our buffer limit. 
    # Because 'gopro-plus' downloads everything sequentially if left alone, 
    # we could either call it for one file at a time, or let it run and just suspend its process.
    
    print("[Downloader] Authenticated. Initializing download queue...")
    
    # We use a subprocess.Popen so we can suspend/resume it based on buffer size.
    # Note: Depending on the specific tool used, it might be better to download item by item.
    try:
        # Note: 'gopro-plus' command assumes it was installed via pip or docker
        process = subprocess.Popen(
            ["gopro-plus", "--token", token, "--dir", str(BUFFER_DIR)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        while process.poll() is None:
            current_size = get_dir_size(BUFFER_DIR)
            
            if current_size >= MAX_BUFFER_SIZE_BYTES:
                print(f"\n[Downloader] PAUSED. Buffer limit reached ({format_size(current_size)} / {format_size(MAX_BUFFER_SIZE_BYTES)}). Waiting for Uploader...")
                # Suspend the process (SIGSTOP on Unix)
                os.kill(process.pid, 19) # 19 is SIGSTOP
                
                # Wait until space frees up
                while get_dir_size(BUFFER_DIR) >= MAX_BUFFER_SIZE_BYTES:
                    time.sleep(POLL_INTERVAL)
                
                print(f"\n[Downloader] RESUMED. Buffer cleared ({format_size(get_dir_size(BUFFER_DIR))}). Continuing downloads...")
                # Resume the process (SIGCONT on Unix)
                os.kill(process.pid, 18) # 18 is SIGCONT
            
            # Print output so user can see progress
            line = process.stdout.readline()
            if line:
                print(f"[GoPro API] {line.strip()}")
            time.sleep(0.1)
            
        print(f"[Downloader] Finished. GoPro API tool exited with code {process.returncode}")
        
    except FileNotFoundError:
        print("[Downloader] ERROR: 'gopro-plus' CLI tool not found. Please run: pip install gopro-plus")
    except Exception as e:
        print(f"[Downloader] Unexpected error: {e}")

# --- Uploader Thread ---
def uploader_thread(run_processing=False):
    print("[Uploader] Starting...")
    os.makedirs(GOPRO_BACKUP_DIR, exist_ok=True)
    
    script_path = os.path.expanduser("~/.gemini/config/skills/video_processor/scripts/process_video.py")
    
    while True:
        try:
            if not BUFFER_DIR.exists():
                time.sleep(POLL_INTERVAL)
                continue
                
            # Look for completed mp4 files
            # Note: We must ensure the file is completely downloaded before moving.
            # Most downloaders create a .part or .tmp file, or we can check if file size is stable.
            files = list(BUFFER_DIR.glob("*.mp4"))
            
            for file_path in files:
                # Basic stability check: wait 5 seconds to ensure file size isn't growing
                size1 = os.path.getsize(file_path)
                time.sleep(5)
                size2 = os.path.getsize(file_path)
                
                if size1 == size2 and size1 > 0:
                    print(f"\n[Uploader] Picked up fully downloaded file: {file_path.name}")
                    
                    if run_processing:
                        print(f"[Uploader] Running Gemini processing on {file_path.name}...")
                        subprocess.run(["python", script_path, str(file_path)])
                    else:
                        print(f"[Uploader] Skipping processing. Moving {file_path.name} directly to Google Drive...")
                        target_path = GOPRO_BACKUP_DIR / file_path.name
                        shutil.move(str(file_path), str(target_path))
                        
                        # Register in index
                        try:
                            from drive_indexer import insert_file
                            insert_file(str(target_path))
                        except ImportError:
                            pass
                        
                    print(f"[Uploader] Successfully cleared {file_path.name} from buffer.")
                    
            time.sleep(POLL_INTERVAL)
        except Exception as e:
            print(f"[Uploader] Error: {e}")
            time.sleep(POLL_INTERVAL)

# --- Main Entry Point ---
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="GoPro Cloud to Google Drive Async Migrator")
    parser.add_argument("--process", action="store_true", help="Run the Gemini video processor on every file instead of just moving it (Warning: Slow & API heavy)")
    args = parser.parse_args()

    print("=== GoPro Cloud Async Migrator ===")
    print(f"Buffer Directory: {BUFFER_DIR}")
    print(f"Target Directory: {GOPRO_BACKUP_DIR}")
    print(f"Buffer Limit: {format_size(MAX_BUFFER_SIZE_BYTES)}")
    print("==================================\n")

    # Start threads
    t1 = threading.Thread(target=downloader_thread, daemon=True)
    t2 = threading.Thread(target=uploader_thread, args=(args.process,), daemon=True)

    t1.start()
    t2.start()

    try:
        # Keep main thread alive
        while t1.is_alive():
            time.sleep(1)
        print("Migrator finished successfully.")
    except KeyboardInterrupt:
        print("\nStopping Migrator...")
        sys.exit(0)
