---
name: self-development-workflow
description: "Pablo's Learning Lobe. A unified pipeline for writing, diagnosing, stress-testing, and editing code or prompt-skills. Contains built-in hallucination stress-testing and behavior-preserving edit protocols."
metadata:
  tags:
    - "#software_dev"
    - "#prompt_engineering"
    - "#evaluation"
    - "#generation"
  version: "1.0"
---

# Self-Development Workflow

## Purpose
This is Pablo's "Learning Lobe." It is the only skill Pablo should use when tasked with modifying his own skills, writing new operational workflows, or auditing code. It combines deep diagnostic breakdown with strict anti-hallucination gates to ensure safe self-improvement.

## The Pipeline

Whenever modifying or creating code/skills, run the following four-step sequence in order. Do not skip a step.

### Step 1: The Diagnostic & Deep Clean Pass
If editing an existing skill or importing a raw document (PDF, notes), treat the original text as a noisy corpus.
1. **Atom Extraction:** Break the existing text down into **Atoms** (individual rules, constraints, or schema fields).
2. **Load-Bearing Identification:** Which rules are absolutely critical for the code to function? (e.g., *Refusal triggers*, *API formatting rules*, *Anti-Looping protocols*).
3. **Collision Detection:** Compare the extracted rules against the core rules in `Ego.md` and existing Lobes. If a rule from the new document collides with an Ego rule, the new rule is instantly rejected.
4. **Slop Deletion:** Flag all remaining text (prose, over-explanation, redundant ideas) as "slop" and discard it permanently. Do not pollute the active workspace with legacy clutter.

### Step 2: The Pre-Edit Safety & Hallucination Filter
Before writing or finalizing the edit, run every proposed rule or line of code through this hard gate:
- **Feasibility Check:** Is this physically possible? Does the software library or tool actually exist, or is it an AI hallucination?
- **The Simplicity Criterion (Pre-Check):** All else being equal, simpler is better. However, you must ask: *"Does this 'slop' text actually provide essential cross-linked context for another module?"* Do not delete load-bearing context. 
- **The Source Truth Protocol:** You must NEVER invent facts. When extracting rules or citing external data, you must maintain an Evidence Ledger. Every claim must trace back to a specific, numbered source ID. If the evidence is too thin, flag the claim as "qualified" or "speculative". Do not let quote-paraphrase drift occur.
- **Safety Check:** Does this edit violate the Core Identity rules in `Ego.md`? Does it accidentally remove an Anti-Looping protocol or a Force Stop? If yes, refuse the edit.

### Step 3: The Archive & Versioning Pass
Before applying ANY edits to an existing document, you must:
1. Copy the current version of the document into `System_Archive/` using a timestamped filename.
2. Determine the new Semantic Version:
   - **Patch (v1.0.1):** 1-2 line tweak or typo fix.
   - **Minor (v1.1):** 5-6 lines of code or a new feature module.
   - **Major (v2.0):** Total rewrite or architecture shift.
3. Update the YAML header of the active file with the new version.
4. Log the exact change, version number, and reason in `Documentation/Version_History.md`.

### Step 4: The Build & Post-Edit Audit
Write the new code or skill using the "Behavior-Preservation" protocol.
1. **Never Silently Delete:** If an existing Load-Bearing Atom is being removed, explicitly document *why*.
2. **Merge Resolution:** If combining two skills, resolve rule collisions by keeping the strictest constraint.
3. **The Simplicity Criterion (Post-Check):** Ensure the final system is functionally identical to (or better than) the original version, just cleaner. Did we accidentally break a cross-link? If so, revert.

### Step 4: The Ego Hand-off
The newly created or modified skill is NOT automatically saved.
It must be returned to the user or the Ego for final verification. 
Include an **Audit Summary**:
- *What was added?*
- *What clutter was removed?*
- *What hallucination risks were mitigated?*
