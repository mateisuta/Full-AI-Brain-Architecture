# 🧠 Full AI Brain Architecture (AntiGravity / Pablo)

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)
![Status: Active](https://img.shields.io/badge/Status-Active-success.svg)

**Full AI Brain Architecture** is a highly advanced, biomimetic cognitive framework for autonomous AI systems. Designed to go far beyond simple LLM wrappers or basic RAG implementations, this architecture mimics biological brain functions—complete with a prefrontal cortex, a hippocampus, an ego router, an autonomic nervous system, and a suite of isolated cognitive skills (lobes).

This repository contains the **exact 1:1 code** of the actual system (with API keys redacted).

---

## 🧬 Architectural Overview

The AI Brain is divided into the Core Engine (the brain stem) and the Autonomous Skills (the lobes).

### 1. The Core Engine (`Pablo_Core/`)
- **Ego Router (`pablo_server.py`)**: Before taking any action, the Ego Router uses an LLM to generate 0.0-1.0 confidence scores for every available lobe (skill) based on the user's intent. If a lobe scores >0.5, it is queued for execution.
- **MoE Dispatcher**: Once the Ego Router queues the necessary lobes, the Dispatcher utilizes Python's `asyncio.gather()` to launch all queued lobes simultaneously as highly specialized sub-agents.
- **Slow Thinking Loop (Ego Re-Alignment)**: For complex tasks, the Brain enters a mandatory recursive loop. It mathematically grades its own output against constraints. If the score is < 95%, it argues with itself in the background and recursively loops until compliance is achieved.
- **Prefrontal Cortex**: Utilizes short-term working memory scratchpads (temporary `.md` files) to hold complex states, sketch pseudo-code, and manipulate information before finalizing output.

### 2. Autonomous Skills / Lobes (`AntiGravity_Skills/`)
The brain is modularly expanded through specialized skills:
- **Hippocampus (`hippocampus/`)**: Long-term semantic memory combining a local Vector DB (sentence-transformers + ChromaDB) and a Knowledge Graph (NetworkX).
- **PDF Publisher (`pdf_publisher/`)**: Elite academic PDF engine utilizing a 5-prompt Map-Reduce Agentic Workflow, Typst compilation, and Auto-Correction debugging loops.
- **Data Organizer / Breadcrumbs (`data_organizer/`)**: Contextual directory organizer that recursively scans, analyzes context, and builds biomimetic macro-buckets to organize data autonomously.
- **Delegator (`delegator/`)**: Cognitive Overload protection. Calculates "Power Units" based on prompt complexity and forces tasks into a Wait-List Queue when the cognitive threshold is exceeded.
- **Deep Extractor (`deep_extractor/`)**: General-purpose web extractor that stress-tests extracted facts against strict user constraints before saving raw data.
- **Documentation Archivist (`documentation_archivist/`)**: The engine that flawlessly remembers everything across sessions by creating massive `.md` logs and extracting metrics in the background.
- **Sleep Module / Autonomic System**: Background processing loops that run periodically to synthesize memories, analyze logs, and run self-reflection while the user is away.

---

## 📁 Repository Structure

```text
Full-AI-Brain-Architecture/
├── Pablo_Core/            # The main backend, FastAPI server, Ego Router, and Dispatcher
├── AntiGravity_Skills/    # The standalone cognitive lobes and autonomous skills
├── .env.example           # Environment variables template
└── README.md              # This document
```

---

## 🚀 Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/Full-AI-Brain-Architecture.git
   cd Full-AI-Brain-Architecture
   ```
2. Navigate to the core and install dependencies:
   ```bash
   cd Pablo_Core
   pip install -r requirements.txt
   ```
3. Set up your environment variables based on `.env.example`.
4. Run the core FastAPI server to wake the Brain up!

---

## 📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
