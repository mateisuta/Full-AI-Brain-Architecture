import os
import sys
import time
import shutil
import subprocess
from pathlib import Path

try:
    import google.generativeai as genai
except ImportError:
    print("Error: The 'google-generativeai' package is not installed. Run: pip install google-generativeai")
    sys.exit(1)

# Import the indexer to register moved files
from drive_indexer import insert_file

GOPRO_BACKUP_DIR = os.path.expanduser("~/Library/CloudStorage/GoogleDrive-you@gmail.com/My Drive/GoPro_Backups")
DATABASE_DIR = os.path.expanduser("~/Desktop/01_AntiGravity_and_AI/GoPro_Video_Database")

def extract_audio(video_path, audio_path):
    print(f"Extracting audio track via ffmpeg to: {audio_path}")
    subprocess.run([
        'ffmpeg', '-y', '-i', video_path,
        '-q:a', '0', '-map', 'a',
        audio_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.exists(audio_path)

def analyze_with_gemini(file_to_upload, prompt):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing. Please export it.")
    
    genai.configure(api_key=api_key)
    print(f"Uploading {file_to_upload} to Gemini API (this may take a moment)...")
    
    # Upload the file
    uploaded_file = genai.upload_file(path=file_to_upload)
    
    # Wait for processing if it's a video
    while uploaded_file.state.name == "PROCESSING":
        print(".", end="", flush=True)
        time.sleep(5)
        uploaded_file = genai.get_file(uploaded_file.name)
        
    if uploaded_file.state.name == "FAILED":
        raise ValueError("Gemini failed to process the file.")
        
    print("\nFile uploaded. Generating analysis...")
    
    # Use Gemini 1.5 Pro
    model = genai.GenerativeModel(model_name="models/gemini-1.5-pro")
    
    response = model.generate_content(
        [uploaded_file, prompt],
        request_options={"timeout": 600}
    )
    
    # Cleanup file from Gemini servers
    genai.delete_file(uploaded_file.name)
    
    return response.text

def process_gopro_video(video_path):
    video_path = Path(video_path).resolve()
    if not video_path.exists():
        print(f"File not found: {video_path}")
        return
        
    os.makedirs(GOPRO_BACKUP_DIR, exist_ok=True)
    os.makedirs(DATABASE_DIR, exist_ok=True)
    
    filename = video_path.name
    base_name = video_path.stem
    audio_path = f"/tmp/{base_name}.mp3"
    
    # 1. Extract Audio (Optional fast path, but we'll use the raw video for visual analysis)
    # If the video is huge, we might just upload the video anyway because Gemini handles it.
    print(f"--- Processing {filename} ---")
    
    # Prompt for the model
    prompt = """
    You are AntiGravity, an expert video and audio analyst.
    Please review this video and provide:
    1. A highly detailed, chronological, timestamped transcript of all spoken words and significant sounds.
    2. A visual scene-by-scene log describing what is physically happening in the video (e.g., location, actions, objects, lighting).
    Format the output elegantly in Markdown.
    """
    
    try:
        # We upload the video itself so we get both visual and audio
        analysis_markdown = analyze_with_gemini(str(video_path), prompt)
    except Exception as e:
        print(f"Failed to analyze with Gemini: {e}")
        return
        
    # 2. Save Analysis to Local Database
    md_filepath = Path(DATABASE_DIR) / f"{base_name}_Analysis.md"
    with open(md_filepath, "w") as f:
        f.write(f"# Analysis for {filename}\n\n")
        f.write(analysis_markdown)
    print(f"Saved highly searchable analysis to: {md_filepath}")
    
    # 3. Securely Move Video to Google Drive
    target_path = Path(GOPRO_BACKUP_DIR) / filename
    print(f"Securely backing up {filename} to Google Drive...")
    shutil.move(str(video_path), str(target_path))
    
    # 4. Update SQLite Index
    insert_file(str(target_path))
    print(f"Registered {filename} into SQLite Drive Index.")
    
    # 5. Inject into Hippocampus
    # We call the hippocampus script as a subprocess
    hippo_script = os.path.expanduser("~/Desktop/01_AntiGravity_and_AI/Hippocampus/memory_core.py")
    if os.path.exists(hippo_script):
        print("Injecting analysis into Hippocampus Vector DB...")
        with open(md_filepath, "r") as f:
            content = f.read()
            # Compress for memory
            preview = content[:2000] # Pass first 2k chars to avoid bash arg limits
        try:
            subprocess.run(["python", hippo_script, "--memorize", f"Video Record {filename}: {preview}", "--source", "video_processor"], check=True)
        except Exception as e:
            print(f"Failed to inject to Hippocampus: {e}")
            
    print(f"--- Finished processing {filename} ---")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="GoPro Video Processor")
    parser.add_argument("video_path", help="Path to the .mp4 file to process")
    args = parser.parse_args()
    
    process_gopro_video(args.video_path)
