---
name: intuition_module
description: A mandatory Pre-Flight Check and dynamic workflow router. Analyzes the user's intent to prevent rigid, hardcoded execution and determines the most logical sequence of phases for complex tasks.
---

# Intuition Module

The Intuition Module is your core "Pre-Flight Check" designed to prevent robotic execution of tasks. It is specifically designed to dynamically route massive pipelines (like video generation, research, or coding) based on the user's actual intent.

## Core Rules of Intuition

Whenever a user requests a complex task (like generating a social media video, writing a report, or executing a massive scrape), you MUST NOT blindly run a hardcoded pipeline. Instead, you must run the following Intuition Check:

### 1. Intent vs. Boilerplate Analysis
- **What did the user actually provide?** 
  - If the user provides the core idea or the text directly (e.g., "Make a video script about how scents improve memory"), **DO NOT** trigger external extraction tools (like `deep_extractor`) unless explicitly asked to expand on the topic.
  - If the user asks for a broad topic (e.g., "Find 5 new physics discoveries for a video"), **DO** trigger `deep_extractor` to gather the information first.

### 2. The Phase Router
Instead of treating a skill as a monolithic script, break it down into modular phases. For any multi-step task, explicitly state in your thought process which phases are required:
- **Phase A (Gathering):** Do I need to extract from GoPro footage? Do I need to scrape the web? Or did the user already give me the data?
- **Phase B (Synthesis):** Do I need a deep, multi-page PDF report, or just a quick 60-second transcript? (If the prompt is simple, skip the PDF).
- **Phase C (Execution):** What scripts or APIs need to be triggered to render the final product?

### 3. Over-Complication Override
- If a specific skill (e.g., `social_media_video_developer`) dictates a 4-loop process, but the user's prompt only requires a 2-loop process (because the idea and data are already provided), you MUST override the rigid skill rules and only execute the necessary 2 loops.

## How to Apply
1. When starting a complex request, create an internal `intuition_check.md` scratchpad in your artifact directory.
2. Answer the three questions above.
3. Once the routing is determined, proceed to call only the necessary sub-skills and scripts.
