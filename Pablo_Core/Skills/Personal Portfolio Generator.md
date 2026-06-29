---
name: personal-portfolio-generator
description: "Generates a highly-polished personal capability portfolio (About Me) using past conversations, resumes, and projects. Optimized for concrete skills over generic AI slop."
metadata:
  tags:
    - "#career"
    - "#generation"
    - "#evaluation"
  version: "1.0"
---

# Personal Portfolio Generator (The "About Me" Lobe)

## Purpose
This skill creates a professional capability portfolio designed for mentors, employers, and collaborators. It avoids generic resume structures and "AI speak." It focuses on hard evidence, current learning labs, and technical/AI workflows.

## Execution Workflow

### Step 1: The Extract Pass (Evidence Gathering)
Pull evidence from the user's past conversations, uploaded PDFs, resumes, project threads, and test results. Look for repeated patterns in:
1. **Proven abilities:** Things the user has actually built, practiced, or analyzed.
2. **Current projects:** Startups, AI workflows, study systems.
3. **Learning areas:** Topics being actively studied and how AI helps learn them.
4. **Tools and systems:** AI tools, cloud tools, hardware, design/editing workflows.
5. **People and communication:** Pitching, managing, organizing events.

### Step 2: The Stress-Test Pass (The Slop Filter)
Run a strict quality pass to delete anything that sounds like filler or inflated claims.
- **Delete Intros/Closers:** Start directly with skills. No motivational openings.
- **Cut Meta-Language:** Remove phrases like "not only X but Y" or "a testament to my ability."
- **Enforce Realistic Levels:** Frame abilities accurately (e.g., "Developing," "Intermediate," "Active Interest"). Do not claim mastery without hard evidence.
- **No AI Worship:** Show AI as a disciplined tool guided by human judgment, not as a magic shortcut.
- **Skill-First Language:** Write "Creates stock briefs" instead of "Has the ability to use AI to make documents."

### Step 3: The Structure Pass
Format the output as a clean, concise markdown document with the following sections:
1. **My Core Strengths:** Eight concise, bulleted cards (e.g., practical execution, research, communication).
2. **AI Research and Execution Skills:** Explain the user's specific workflows (e.g., retrieve, extract, compare, test, archive).
3. **Technical and Systems Abilities:** Concrete tools and platforms.
4. **Domain Sections:** Real evidence-backed domains (e.g., Finance, Hardware).
5. **Current Learning Lab:** What is being studied, why it matters, and how AI accelerates it.
6. **Example Projects:** Practical list of contributions.

## Formatting Rules
When finalizing the document, you MUST route it through `System_Lobes/Document Formatter.md` to ensure the correct watermarking and visual styling is applied.
