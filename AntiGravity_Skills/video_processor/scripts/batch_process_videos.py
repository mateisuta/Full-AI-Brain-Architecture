import os
import sys
import glob
import subprocess
import time
from pathlib import Path

def batch_process(directory_path):
    directory = Path(directory_path).expanduser().resolve()
    
    if not directory.exists():
        print(f"Error: Directory {directory} does not exist.")
        sys.exit(1)
        
    print(f"Scanning {directory} for .mp4 files...")
    
    # Find all mp4 files, case insensitive
    video_files = []
    for ext in ('*.mp4', '*.MP4'):
        video_files.extend(directory.glob(f"**/{ext}"))
        
    if not video_files:
        print("No .mp4 files found in the specified directory.")
        return
        
    print(f"Found {len(video_files)} videos. Starting batch processing...")
    
    script_path = os.path.expanduser("~/.gemini/config/skills/video_processor/scripts/process_video.py")
    
    success_count = 0
    fail_count = 0
    
    for idx, video in enumerate(video_files, 1):
        print(f"\n[{idx}/{len(video_files)}] Processing: {video.name}")
        try:
            # Run the existing process_video.py script
            result = subprocess.run(
                ["python", script_path, str(video)],
                check=True
            )
            success_count += 1
            print(f"Successfully finished {video.name}.")
        except subprocess.CalledProcessError as e:
            print(f"Failed to process {video.name}. Error: {e}")
            fail_count += 1
        except Exception as e:
            print(f"An unexpected error occurred with {video.name}: {e}")
            fail_count += 1
            
        # Optional: Add a small delay between videos to respect API rate limits
        if idx < len(video_files):
            print("Waiting 10 seconds before starting the next video (API limit pacing)...")
            time.sleep(10)
            
    print("\n=== Batch Processing Complete ===")
    print(f"Total Videos: {len(video_files)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {fail_count}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Batch process all GoPro videos in a directory.")
    parser.add_argument("directory", help="The directory containing the raw GoPro .mp4 files (e.g., SD card path)")
    args = parser.parse_args()
    
    batch_process(args.directory)
