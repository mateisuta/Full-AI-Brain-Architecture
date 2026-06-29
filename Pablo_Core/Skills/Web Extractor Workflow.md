---
name: web-extractor
description: "General-purpose web information extractor. Extracts facts from any live web source, then stress-tests every result against the user's constraints. Produces a raw, unformatted Markdown atom file meant to be fed into ANY other tool as an add-on layer of evidence."
license: MIT
metadata:
  author: mateisuta
  version: "1.1"
---

# Web Extractor Workflow

## What this skill is (read first)

This is a **general-purpose web information extractor**. Its only job is to pull crucial facts from live web sources and return them as a **raw Markdown file with no formatting** — just clean, verified information that is easy to feed into other tools. The output is an **add-on Evidence Layer** for whatever tool or skill runs next.

Two non-negotiables:

1. **Every result is stress-tested against the user's constraints.** If an item violates any stated limit, it is **removed and replaced**. Never leave a constraint-violating item silently in the output.
2. **Crucial points over slop.** Favor the main, decision-changing facts over a flood of filler. 

## The Evidence Layer Principle (2025 Standard)
To eliminate LLM hallucinations during extraction, this workflow implements "Evidence Layer" constraints:
- **Temperature Control:** Your temperature should be strictly 0 for extraction tasks. Creativity is a liability here.
- **Return Null Instruction:** You are explicitly programmed to emit `NO INFORMATION` when data is missing. You must override your tendency to guess or be "helpful".
- **Verbatim Anchoring:** For critical claims, extract the exact verbatim quote from the source text and pair it with the extracted value.

---

## How to run it (workflow)

### E0 — Frame + mode + locale
Restate the subject in one sentence. Pick a **mode**: `argument`, `commerce`, or `opinion`. Bind **locale**. Capture every user constraint as a binding rule.

### E1 — Corpus assembly
Build a source plan and fetch live. Tag each source: role, trust tier, weight, freshness, locale, atom cap.

### E2 — Atom extraction
Pull one fact ("atom") per row, ≤ 25 words. Tag `known`, `inferred`, or `speculative`. 
- **Commerce atoms** must carry currency + date + store.
- **Opinion atoms** need triangulation (≥ 2 independent threads = consensus, 1 thread = single-voice speculative).

### E3 — Cluster + connect
Group atoms by mechanism / decision-rule / recurrence — never by bare topic.

### E4 — Stress Test (The Core Gate)
Run EVERY atom + cluster through these checks. An atom that fails is REMOVED and REPLACED.
1. **LOCALE:** Right city/country/store?
2. **BUDGET:** Within the stated budget/currency?
3. **DATE:** Current / within the stated date window?
4. **CONSTRAINT:** Dietary, distance, rating floor, any stated limit honored?
5. **EVIDENCE:** Empirical claims must carry a source. Single-voice never travels as consensus.

**The Replacement Decision Tree:**
- Can a valid alternative be found from an equal-or-better source?
  - YES -> replace the failed atom.
  - NO -> emit a `NO INFORMATION: <what was sought> — <why removed>` line.

### E5 — Emit Raw File & Data Viz
Write ONE plain Markdown file. Header block first.
Then surviving atoms grouped under simple ## headings. Each atom line: `- fact — [source](url), date`. Include every NO INFORMATION line in its relevant section.

**Data Visualization Protocol:** If the extracted atoms contain geographical data, timelines, or quantitative comparisons, generate a Mermaid.js diagram or an interactive data map prompt alongside the Markdown. Structure this data specifically for visual rendering without adding slop or commentary.

Output nothing but this file and the optional Mermaid/Data map block. No commentary, no formatting flourishes.

---

## Master Prompt (Paste-Ready)

```text
You are a corpus-to-atoms web extractor. Your output is an ADD-ON EVIDENCE LAYER for a downstream tool. Emit RAW Markdown only. Do not guess. Temperature must be treated as 0.

E0  FRAME + MODE + LOCALE. Pick argument|commerce|opinion. Bind LOCALE.
E1  CORPUS ASSEMBLY. Tag trust tier, weight, freshness.
E2  ATOM EXTRACTION. Pull atoms. Record provenance + date. Enforce NO INFORMATION logic if data is missing. Do not hallucinate values.
E3  CLUSTER + CONNECT. Group by mechanism/decision-rule.
E4  STRESS TEST. Remove and replace anything failing LOCALE, BUDGET, DATE, CONSTRAINT, or EVIDENCE checks. If no replacement, emit NO INFORMATION.
E5  EMIT RAW FILE. Single Markdown file. Headings + bulleted facts + inline source links.
```

## Use Cases

1. **Rent a car + opinions:** Mode: commerce + opinion. Pull Europcar/Sixt specs, check Reddit for hidden fee warnings. Drop over-budget options. Replace with cheapest qualifying.
2. **Health topic data:** Mode: argument. Primary: peer-reviewed studies. Drop stale claims. Cut anecdote. Emit raw `.md` of cited findings + hedge line.
3. **Food discovery:** Mode: commerce. Pull local supermarket flyers for SKU+Price. Reject missing-locale items.
