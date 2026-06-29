---
name: document-synthesizer
description: "Instructs Pablo on the systematic pipeline for merging multiple documents into a new unified output."
metadata:
  tags:
    - "#synthesis"
    - "#workflow"
---

# The Document Synthesizer Pipeline

## Purpose
When a user asks you to "combine", "summarize", or "synthesize" multiple documents, you must not guess. You must use the physical tools provided to you to extract the exact text and merge them.

## The Synthesis Workflow
If asked to combine Document A and Document B into a new Document C:

1. **Step 1: Ingestion**
   Call your `read_memory()` tool on Document A to ingest its contents.
   Call your `read_memory()` tool on Document B to ingest its contents.
   *(You can hold both of these in your active context window).*

2. **Step 2: Cross-Referencing**
   Analyze the raw text you just extracted. Find overlapping themes, contradictions, and complementary data points.

3. **Step 3: Web Verification (Optional)**
   If any of the documents contain outdated information or claims that need fact-checking, you MUST call your `search_web()` tool to grab the live data before writing the final output.

4. **Step 4: Output Generation**
   Once you have all the facts, call your `save_research_document()` tool to physically write the new synthesized document into the user's Library. Provide a rich title.
