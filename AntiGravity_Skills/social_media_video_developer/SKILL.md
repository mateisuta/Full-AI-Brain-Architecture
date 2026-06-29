---
name: social_media_video_developer
description: A modular pipeline for creating high-retention social media videos (TikTok/Reels/Shorts). Integrates GoPro knowledge, web extraction, script distillation, voice cloning, and video rendering. Driven dynamically by the Intuition Module.
---

# Social Media Video Developer

This skill is a modular framework to autonomously build short-form videos from raw ideas, GoPro footage, or web research.

## Core Mandate: The Intuition Pre-Flight
**CRITICAL:** Do NOT blindly run all phases. Before executing, you MUST run the `intuition_module` to determine which phases are necessary.

### Phase 1: Knowledge Gathering
Based on the Intuition Module's routing:
- **Direct Prompt:** If the user provided the idea directly, skip gathering and move to Phase 2.
- **GoPro Extraction:** Use `video_processor` to extract transcripts from raw GoPro `.mp4` footage.
- **Web Discovery:** Use `deep_extractor` (in `ideation` mode) to pull verified facts/concepts from the web.

### Phase 2: Script Synthesis
- **The Deep Dive (Optional):** If the topic is extremely complex, run a quick PDF-style structured extraction to organize the facts (acting as a scratchpad).
- **The Hook & Transcript:** Write a punchy, high-retention transcript tailored for short-form media. 
  - **Rules:** Start with a strong hook (first 3 seconds). Use fast pacing. Limit total words for 60 seconds (~150 words). Format the output as raw, speakable text.

### Phase 3: Voice & Video Assembly
*(Note: This phase leverages external Python scripts to handle the heavy lifting.)*

1. **Voice Cloning (ElevenLabs):**
   - Execute `python ~/.gemini/config/skills/social_media_video_developer/scripts/generate_voice.py "transcript.txt" "output_audio.mp3"`
   - This script calls the voice cloning API (e.g., ElevenLabs) using your perfectly cloned voice model.
2. **Video Editing Engine (Final Render):**
   - Execute `python ~/.gemini/config/skills/social_media_video_developer/scripts/synthesize_video.py "gameplay.mp4" "output_audio.mp3" "final_video.mp4"`
   - This script uses `moviepy` and `ffmpeg` to loop the gameplay, overlay the cloned audio, and burn in dynamic captions.

## Developer Note: Execution
When asked to create a video, generate an internal scratchpad. Walk through the Intuition Check, synthesize the script, get user approval on the script, and only then proceed to Phase 3 (generating audio and assembling the video).
