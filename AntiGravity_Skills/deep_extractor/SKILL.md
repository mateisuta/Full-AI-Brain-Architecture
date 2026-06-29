---
name: deep_extractor
description: "General-purpose web information extractor. Extracts facts from Google Maps, Reddit, financial sites, store catalogs, review platforms, forums, and any live web source, then stress-tests every result against the user's constraints (city/locale, budget, dates, dietary, any hard limit). Produces a raw, unformatted Markdown atom file meant to be fed into ANY other tool or skill as an add-on layer of evidence \u2014 not a finished document. Use for renting cars in a city, opinions on rentals, places to book, food and ingredient discovery, health-topic data, market and financial research, building a corpus for research papers/reports/presentations, or supplying source data to an itinerary builder. Use whenever the task needs grounded, constraint-checked web evidence rather than a polished deliverable."
license: MIT
metadata:
  author: mateisuta
  version: "1.0"
---

# Deep Extractor

## What this skill is (read first)

This is a **general-purpose web information extractor**. Its only job is to pull
crucial facts from live web sources and return them as a **raw Markdown file with
no formatting** — just clean, verified information that is easy to feed into other
tools.

The goal is NOT to serve presentations or essay prompts specifically. Those are
just two of many consumers. The output is an **add-on layer of evidence** for
whatever tool or skill runs next (a presentation builder, a report writer, an
itinerary builder, a spreadsheet, a chatbot answer). It is *additional* grounded
data — not the complete content the downstream tool will use, and not a finished
deliverable.

Two non-negotiables:

1. **Every result is stress-tested against the user's constraints.** If an item is
   not in the right city, breaks the budget, is the wrong date, or violates any
   stated limit, it is **removed and replaced** — either with a correct alternative
   or with an explicit line stating *no information exists on the matter*. Never
   leave a constraint-violating item silently in the output. (See
   `references/stress-test.md`.)
2. **Crucial points over slop.** Favor the main, decision-changing facts over a
   flood of filler. Fewer-but-essential is the target — this does NOT mean *less*
   information, it means *no noise*. Output volume scales to the context given:
   if the request says "20 pages," go deep; if it lists "10 topics" with no length,
   cover all 10 and expand only on topics the request flags as important.

## When to use this skill

Load this skill when the user wants grounded web evidence rather than a polished
answer. Common triggers:

- Finding things in a place: cars to rent in a city, places to book, venues, stores.
- Opinions and reviews: Reddit threads, app reviews, Trustpilot, forum sentiment.
- Commerce / food: store catalogs, ingredients, prices, availability, substitutes.
- Health, science, or any subject: gather facts and connect them.
- Market / financial research: tickers, filings, KPIs, news (pair with the
  `finance` connector when available; never give credentialed financial advice).
- Building a corpus to feed a research paper, report, presentation, or itinerary.

If the user wants a finished document, run this skill first to build the evidence
layer, then hand the raw file to the relevant builder skill.

## How to run it (workflow)

Follow six modules in order — do not skip one. Full module contracts and the
paste-ready master prompt live in `references/master-prompt.md` (read it before
running). The stress / constraint engine lives in `references/stress-test.md`.
Worked examples for each use case live in `references/use-cases.md`.

1. **E0 — Frame + mode + locale.** Restate the subject in one sentence. Pick a
   **mode**: `argument` (a debatable idea), `commerce` (product/recipe/store/place),
   `opinion` (app/brand/service/community), or `ideation` (creative brainstorming, concept generation, or broad topic discovery). Bind **locale** (country, city,
   currency, language, store/brand/app) — required for commerce and opinion; ask
   once if missing, never infer. Capture every constraint as a binding rule.
2. **E1 — Corpus assembly.** If sources are attached, use them. Otherwise build a
   source plan and fetch live. Tag each source: role, trust tier, weight,
   freshness (date required for tier-2 and below; apply decay), locale, atom cap.
   Use `search_web`, `read_url_content`, and `read_browser_page` (for JS rendering).
   - **Internal/Google Drive Files:** When extracting from local or Drive files, you MUST create a new, temporary `.md` file in short-term memory containing the scraped data. Delete this temporary file once the extraction task is finished. **WARNING: NEVER DELETE THE ORIGINAL FILE.**
   - **Audio Files:** If an audio file is encountered, do NOT process it directly here. You must dynamically load and execute the sub-lobe: `references/audio_transcription.md`.
3. **E2 — Atom extraction.** Pull one fact ("atom") per row, ≤ 25 words, with a
   source pointer. Tag `known` / `inferred` / `speculative`. Opinion atoms need
   triangulation (≥ 2 independent threads to count as consensus). Commerce atoms
   must carry currency + date + store or they are rejected.
4. **E3 — Cluster + connect.** Group atoms by mechanism / decision-rule /
   recurrence — never by bare topic. Surface the strongest cross-source links.
5. **E4 — Stress test (the core).** Run every atom and cluster through
   `references/stress-test.md`. Drop or replace anything that fails a constraint.
   Enforce the "crucial-not-slop" density check. This is where the two
   non-negotiables above are mechanically applied.
6. **E5 — Emit raw file.** Write a single **plain Markdown** file, no styling, with
   the surviving atoms grouped under simple headings, each line carrying its source
   link and date. Add a short header block: subject, mode, locale, constraints,
   sufficiency note, and any *no-information* statements. Nothing else.
7. **E6 — CAPTCHA & Vision Bypass (Future Protocol).** If critical sources are 
   blocked by Cloudflare or CAPTCHAs, escalate to Computer Use. Use Vision models
   and PyAutoGUI to physically manipulate a headless/virtual cursor and solve
   visual challenges like a human, bypassing standard bot detection.
8. **E7 — Analyser Module (Connector).** Step 2 of the workflow. If the context requires synthesizing the raw data, invoke this connector. It applies the Slow Thinking Loop to mathematically grade and filter the output, emitting only what is highly relevant to the user's explicit goal. (See `references/analyser.md`.)

## Output contract

- One `.md` file. Raw text only — no bold-for-effect, no tables-for-looks, no
  prose padding. Headings + bulleted atoms + inline source links.
- Each atom: `fact — [source](url), date`.
- Every dropped/missing item is represented by an explicit
  `NO INFORMATION: <what was missing and why>` line, never silence.
- A one-line sufficiency verdict (`strong` / `weak`) per the rules in
  `references/stress-test.md`.

## Hard rules

- Never invent studies, prices, dates, store names, places, or reviews.
- Never run commerce/opinion mode without a bound locale.
- Never keep an item that fails a stated constraint — remove and replace or mark
  no-information.
- Keep the emitted prompt and instructions lean; the master prompt is built to stay
  **under 8000 tokens** so it composes with other tools.
- Output is an add-on evidence layer, not the full downstream content.
