# 🧠 Full AI Brain Architecture

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)
![Status: Active](https://img.shields.io/badge/Status-Active-success.svg)

**Full AI Brain Architecture** is a highly advanced, biomimetic cognitive framework for autonomous AI systems. Designed to go far beyond simple LLM wrappers or basic RAG implementations (surpassing frameworks like `cognee`), this architecture mimics biological brain functions—complete with a prefrontal cortex, a hippocampus, an ego router, and an autonomic nervous system.

This repository serves as a clean, open-source showcase of the core engines powering the system.

---

## 🧬 Architectural Overview

The AI Brain is divided into distinct "lobes," each responsible for specific cognitive functions:

### 1. Ego Router (The Decision Engine)
Before taking any action, the Ego Router uses an LLM to generate 0.0-1.0 confidence scores for every available lobe (skill) based on the user's intent. If a lobe scores >0.5, it is queued for execution. This prevents rigid, hardcoded execution paths and builds "intuition."

### 2. MoE Dispatcher (Mixture of Experts)
Once the Ego Router queues the necessary lobes, the MoE Dispatcher utilizes Python's `asyncio.gather()` to launch all queued lobes simultaneously as highly specialized sub-agents in the background.

### 3. Slow Thinking Loop (Ego Re-Alignment)
For complex reasoning or large generative tasks, the Brain enters a mandatory recursive loop. Speed is sacrificed for quality. The system autonomously mathematically grades its own output against constraints. If the score is < 95%, it argues with itself in the background and recursively loops until it proves total compliance.

### 4. Memory & Hippocampus (Vector DB & Knowledge Graph)
- **Vector DB (RAG):** Uses local `sentence-transformers` and `ChromaDB` to compare prompt meaning against thousands of chunks of long-term memory.
- **Knowledge Graph:** Uses `NetworkX` to map extracted `(Subject, Relation, Object)` triples, allowing the AI to understand relationships between disparate concepts.

### 5. Subagent Sandbox (Branch & Auditor)
When dispatching subagents for massive scraping or risky tasks, the Brain invokes them using a `branch` workspace. Subagents have write access to create temporary files, but only inside their isolated branch. An Auditor/Overseer agent reviews their output and pulls only the approved deliverables to the main system, discarding the branch.

---

## 📁 Repository Structure

```text
Full-AI-Brain-Architecture/
├── docs/                      # Architectural deep-dives and Mermaid diagrams
├── lobes/
│   ├── ego_router/            # Intent mapping and confidence scoring
│   ├── moe_dispatcher/        # Async multi-agent orchestration
│   ├── slow_thinking/         # Recursive auto-correction and grading loops
│   ├── memory_hippocampus/    # ChromaDB RAG and NetworkX graphs
│   └── subagent_sandbox/      # Workspace isolation and Auditor logic
├── .env.example               # Environment variables template
├── requirements.txt           # Python dependencies
└── README.md                  # This document
```

---

## 🚀 Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/Full-AI-Brain-Architecture.git
   cd Full-AI-Brain-Architecture
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your environment variables:
   ```bash
   cp .env.example .env
   ```
4. Add your API keys to the `.env` file and explore the individual lobes!

---

## 📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
