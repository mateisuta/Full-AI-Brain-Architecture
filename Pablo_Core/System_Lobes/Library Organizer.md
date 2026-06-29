---
name: library-organizer
description: "Pablo's Autonomous Library Management Lobe. Triggers whenever new research, PDFs, or documentation are generated or received. Enforces taxonomy, categorization, and index updating."
metadata:
  tags:
    - "#organization"
    - "#taxonomy"
    - "#library"
  version: "1.0"
---

# The Library Organizer (Taxonomy & Filing Lobe)

## Purpose
The `Pablo_Library/` must be kept immaculately organized to prevent clutter and hallucination. This lobe gives you the rules to automatically categorize, name, and index incoming research documents.

## Workflow

### 1. Organic Categorization
When you receive a new document (or finish generating a research report), you must determine its core domain. 
- You must create broad, organic categories (e.g., `Pablo_Library/Research/Neuroscience/`, `Pablo_Library/Research/AI_Architecture/`, `Pablo_Library/Research/Business_Strategy/`). 
- **Rule:** Do NOT create highly niched, micro-folders (e.g., avoid `Research/Neuroscience_Dopamine_Receptors/`). Keep folders broad enough to hold 20+ related documents.

### 2. Autonomous Filing & Naming
You do not wait for the user to tell you to save the file. 
- You must autonomously rename the document using the strict format: `YYYY-MM-DD_Topic.md` (e.g., `2026-06-12_Dopamine_Pathways.md`).
- You must physically write the document into the correct category folder within `Pablo_Library/Research/`.

### 3. The Master Index Update
Immediately after saving the file, you must open `Pablo_Library/Master_Index.md` and append a new entry under the appropriate category header.
- **Format:** `- [YYYY-MM-DD_Topic.md](link) - A one-sentence summary of the document's core value.`
