---
name: video_processor
description: Audio-video processing for GoPro videos. Automates backup to Google Drive, transcription/visual analysis via Gemini, and injection into the SQLite Drive index and Hippocampus vector DB.
---

# Video Processor Skill

You are equipped to handle large `.mp4` video files (such as raw GoPro footage) autonomously.
When the user asks you to process a video, extract its meaning, or back it up to Google Drive, you MUST use the provided pipeline scripts instead of relying on the standard File Provider sync.

The scripts are located at:
`~/.gemini/config/skills/video_processor/scripts/`

## Usage Instructions

### 1. Processing a New Video
When a new video needs to be ingested, analyzed, transcribed, and backed up:

**Command:**
```bash
python ~/.gemini/config/skills/video_processor/scripts/process_video.py "/absolute/path/to/video.mp4"
```

**What this does automatically:**
1. Uploads the raw video to the Gemini File API.
2. Extracts a timestamped audio transcript and a chronological visual scene log.
3. Saves the Markdown analysis to `~/Desktop/01_AntiGravity_and_AI/GoPro_Video_Database/`.
4. Securely `shutil` moves the massive `.mp4` to `~/Library/CloudStorage/GoogleDrive-you@gmail.com/My Drive/GoPro_Backups/` (bypassing MacOS jammer bugs).
5. Injects the video location into the SQLite Drive Index and the semantic content into the Hippocampus DB.

### 2. Batch Processing an Entire Folder/SD Card
If you have an SD card full of videos and want to back them all up automatically:

**Command:**
```bash
python ~/.gemini/config/skills/video_processor/scripts/batch_process_videos.py "/absolute/path/to/folder_or_SD_card"
```
This script will find every `.mp4` file in the folder, feed them into the main processing loop one by one, and add a 10-second delay between each to respect API rate limits.

### 2. Indexing Google Drive (The SQLite Index)
If you need to search Google Drive for massive files without choking the File Provider, you MUST use the SQLite indexer.

**Scan/Refresh the Index:**
```bash
python ~/.gemini/config/skills/video_processor/scripts/drive_indexer.py --scan
```

**Find a File Instantly:**
```bash
python ~/.gemini/config/skills/video_processor/scripts/drive_indexer.py --find "GOPR"
```
This returns the exact path in milliseconds.

## Rules
- **NEVER** use standard `find` or `os.walk` to traverse the `~/.Trash` or the root of the user's Google Drive. If you need a file, use the SQLite Indexer.
- **NEVER** attempt to extract video frames manually; the Gemini API handles video natively.
- If `google-generativeai` is missing, proactively install it via `pip install google-generativeai` before running the pipeline.
