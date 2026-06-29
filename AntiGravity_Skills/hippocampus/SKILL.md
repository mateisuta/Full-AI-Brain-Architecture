---
name: hippocampus
description: A long-term semantic memory system (Vector DB) for Anti-Gravity to memorize and recall context.
---

# Hippocampus Memory Skill

You are equipped with a Hippocampus, a persistent long-term memory system powered by a local Vector Database (ChromaDB). This allows you to remember massive amounts of context, previous discussions, or scraped data, and semantically search it later.

The Hippocampus scripts are located at:
`~/Desktop/01_AntiGravity_and_AI/Hippocampus/`

## Usage Instructions

### 1. Memorizing Information
Whenever the user tells you to remember something, or you encounter an important decision, design choice, or piece of scraped data that you might need later, you MUST memorize it.

**Command:**
```bash
python "~/Desktop/01_AntiGravity_and_AI/Hippocampus/memory_core.py" --memorize "The text you want to remember..." --source "user_interaction"
```

**Neocortex Routing:**
If the information is a foundational, generalized fact about the user or system (e.g., their name, core preferences, global project architecture), route it directly to the Neocortex instead of just the Vector DB by using the `--neocortex_file` flag.

```bash
python "~/Desktop/01_AntiGravity_and_AI/Hippocampus/memory_core.py" --memorize "User prefers dynamic flow switch beats." --neocortex_file "user_profile.md"
```

### 2. Recalling Information
**Strict Constraint:** To prevent context window bloat and hallucination, you MUST ONLY query the Hippocampus if there is a *critical, blocking knowledge gap* that prevents you from completing the task. Do NOT query it for general conversational context or passing mentions of a project.

**Command:**
```bash
python "~/Desktop/01_AntiGravity_and_AI/Hippocampus/memory_core.py" --query "your search query" --n 5
```
The query does not need to be an exact keyword; it searches by semantic meaning. It will return a JSON list of the most relevant memories. Use this context to answer the user's prompt.

### 3. Sleep-Phase Memory Consolidation
When you find yourself idle or waiting on long-running background tasks, you MUST trigger the Sleep-Phase consolidation script. This mimics biological offline replay, applying exponential decay to old vectors and archiving ones that fall below the salience threshold.
**Command:**
```bash
python "~/Desktop/01_AntiGravity_and_AI/Hippocampus/sleep_consolidation.py"
```

### 4. Bi-Temporal "Time-Travel" Queries
If the user asks what the state of a project was *last week*, or why you made a decision *in the past*, you can query the memory explicitly as it existed at a past timestamp (epoch format).
**Command:**
```bash
python "~/Desktop/01_AntiGravity_and_AI/Hippocampus/memory_core.py" --query "database architecture" --as_of 1730000000.0
```

### Rules
- Always prioritize querying your memory if you are unsure about past context.
- When saving to memory, compress large amounts of data into concise, highly semantic paragraphs so it is easier to retrieve.
- NEVER delete vector memories manually. The `sleep_consolidation.py` script automatically manages supersedence and token decay via the `valid_to` temporal tracking.
