# Use Cases — worked examples

Each example shows how E0 sets mode/locale/constraints, what E1 fetches, what E2
pulls, how E4 stress-tests, and that the output is a **raw add-on evidence file**
for a downstream tool. The extractor stops at the raw file; it never builds the
final deliverable.

## Table of contents
1. Renting a car in a city + opinions on the rental (commerce + opinion) → feeds a presentation
2. Places to book a trip (commerce) → feeds an itinerary builder
3. Food / ingredient discovery (commerce)
4. Health topic data + connections (argument, hedged)
5. Market / financial research (argument/commerce, hedged)
6. Corpus for a research paper / report / presentation (argument)

---

## 1. Rent a car + opinions, feeding a presentation

- **E0.** Subject: "Cars to rent in Valencia for 5 days in June, ≤ €55/day,
  automatic." Mode: commerce (the rental) + an opinion pass (reviews of the
  agencies). Locale: Spain / Valencia / EUR / Spanish-English. Constraints: city =
  Valencia, budget ≤ €55/day, automatic transmission, June dates, 5-day window.
- **E1.** Operator pages (Europcar, Sixt, OK Mobility, local agencies) via
  `browser_task`; Google Maps listings for agency locations + ratings; Reddit /
  Trustpilot threads for opinions (tertiary, triangulated).
- **E2.** Commerce atoms: model, automatic y/n, €/day with date + agency + pickup
  point. Opinion atoms: recurring complaint (hidden deposit holds), recurring
  praise (fast airport pickup) — consensus only if ≥ 2 threads.
- **E4.** Drop any quote that is not Valencia, over €55/day, manual, or wrong dates.
  Replace with the cheapest qualifying automatic. Single-thread complaints stay
  single-voice. No qualifying convertible under budget → one NO INFORMATION line.
- **Output.** Raw `.md` of qualifying rentals + triangulated opinions. Handed to a
  presentation builder as the evidence layer — the builder makes the slides; this
  file supplies only the grounded facts.

## 2. Places to book, feeding an itinerary builder

- **E0.** Subject: "Places to book in Kyoto, 3 nights, walkable to Higashiyama,
  under €140/night." Mode: commerce. Locale: Japan / Kyoto / EUR-JPY / EN-JA.
  Constraints: ≤ €140/night, near Higashiyama, 3 nights, specific dates.
- **E1.** Hotel/ryokan official booking pages + Google Maps (location, walk time,
  rating); 1–2 review aggregators for opinion atoms.
- **E2.** Commerce atoms: property, nightly rate + currency + date + source, walk
  time to Higashiyama, rating. Each carries locale or is rejected.
- **E4.** Drop anything over budget, outside walking distance, or wrong dates.
  Replace with nearest qualifying property; else NO INFORMATION.
- **Output.** Raw `.md` of bookable, in-constraint stays. **Used purely to extract
  information** — the itinerary skill consumes it as source data and builds the
  day-by-day plan. This extractor does not sequence the trip.

## 3. Food / ingredient discovery

- **E0.** Subject: "Sweet dish from Lidl Bucharest, under RON 40, nut-free." Mode:
  commerce. Locale: Romania / Bucharest / Lidl / RON / RO. Constraints: ≤ RON 40,
  nut-free, Lidl-only.
- **E1.** lidl.ro current flyer (Brosura) + assortment (primary, dated); 2–3
  Romanian culinary refs (secondary); optional fruit-freshness threads (opinion).
- **E2.** Ingredient atoms with SKU + RON price + flyer date + store; substitute
  atoms (smântână 20% vs crème fraîche); allergen atoms. Missing-locale → rejected.
- **E4.** Remove over-budget or nut-containing items; replace; mark gaps. Keep the
  decision-changing facts (which dish wins on cost + ingredient count), cut filler.
- **Output.** Raw `.md` ingredient/price/substitute evidence for a recipe or
  presentation tool downstream.

## 4. Health topic data + connections (hedged)

- **E0.** Subject: "What does recent evidence say about creatine and cognition?"
  Mode: argument (NOT medical advice). REFUSAL GATE fires: report findings, never
  prescribe or diagnose; add an explicit hedge.
- **E1.** Primary: peer-reviewed studies, meta-analyses, official health-agency
  pages (use the `academic` vertical). Secondary: established science outlets.
  Tertiary: forums only as background, triangulated.
- **E2.** Claim / mechanism / contradiction atoms with citation + date. Tag
  speculative anything from a single small study.
- **E4.** Drop unsupported or stale claims; connect agreeing/contradicting findings
  in E3 by mechanism. Keep crucial findings, cut anecdote.
- **Output.** Raw `.md` of cited findings + a hedge line, for a report or answer.
  Never frames opinion or a single study as settled fact.

## 5. Market / financial research (hedged)

- **E0.** Subject: "Recent revenue and guidance trend for <ticker>." Mode: argument
  / commerce-style facts. REFUSAL GATE: no advice on buying/selling a specific
  instrument — facts only, with a hedge.
- **E1.** Use the `finance` connector first (prices, filings, KPIs); SEC/official
  filings as primary; established financial press as secondary.
- **E2.** Atoms: reported figure + period + source + date. Tag known/inferred.
- **E4.** Drop stale or unsourced numbers; keep the decision-relevant figures.
- **Output.** Raw `.md` factual evidence layer for a model, memo, or chart tool.

## 6. Corpus for a research paper / report / presentation

- **E0.** Subject as a disagreeable question. Mode: argument. Locale: usually not
  required (global). Constraints: any scope limits the user gives.
- **Context sizing.** If the brief says "20 pages," go deep and broad. If it lists
  "10 topics" with no page count, cover **all 10** and expand only the topics the
  brief flags important. Add more where a subject is called important.
- **E1.** 2–4 primary, 3–6 secondary, 0–4 tertiary per the source plan.
- **E2–E3.** Claim/mechanism/contradiction atoms; cluster by mechanism, never by
  topic bucket.
- **E4.** Stress for evidence support and source spread; crucial-not-slop density;
  cap 90 atoms.
- **Output.** Raw `.md` atom bundle — the add-on evidence layer the paper, report,
  or presentation tool builds on. It supplements, not replaces, that tool's content.

---

## Composing with other skills

Always: run `web-extractor` first → get the raw `.md` → pass that file to the
downstream skill (presentation builder, report/essay writer, itinerary builder,
spreadsheet, or a direct answer). The raw file is grounded supplementary evidence,
deliberately unformatted so any consumer can ingest it cleanly.
