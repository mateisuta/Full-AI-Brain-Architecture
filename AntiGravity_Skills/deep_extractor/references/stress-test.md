# Stress Test — step-by-step constraint & verification module

This is the core gate (module E4). It runs on every atom and every cluster after
extraction. Its job: **remove anything that violates a constraint and replace it**,
either with a correct alternative or with an explicit *no-information* statement.
Nothing that fails is ever left silently in the output.

## Table of contents
1. The five hard checks (run in order)
2. The crucial-not-slop density check
3. The replacement decision tree
4. The no-information statement format
5. Sufficiency verdict
6. Worked micro-examples

---

## 1. The five hard checks

Run each atom through all five. First failure -> send the atom to the replacement
decision tree (section 3). Record which check it failed.

1. **LOCALE.** Is the atom from / about the bound city, country, store, brand, or
   operator? A US-Lidl price for a Bucharest query fails. An English review of a
   locale-specific product is mismatched until proven otherwise. Fail -> remove.
2. **BUDGET.** Does the price/total sit within the stated budget and currency? Over
   budget fails. If no budget was stated, this check is skipped (note it).
3. **DATE / FRESHNESS.** Is the atom current, inside the stated date window, and —
   for opinion mode — dated after the release under review? A 2019 review of a 2024
   product fails. A car listing for last month's dates fails a this-month query.
4. **CONSTRAINT.** Is every other stated limit honored — dietary, allergen, minimum
   rating, max distance, party size, pickup location, room count, deadline, etc.?
   Any single violation fails the atom.
5. **EVIDENCE / TRIANGULATION.** Empirical claims must carry a source. Unsupported
   claims are deleted, not softened. Opinion atoms must be triangulated across ≥ 2
   independent threads before they may travel as consensus; a single thread stays
   tagged single-voice and never appears as fact.

A cluster fails if, after pruning, it has no surviving atoms — drop the cluster and
emit a no-information line for what it was meant to cover.

---

## 2. The crucial-not-slop density check

Apply after the five checks. The aim is signal, not volume.

- Keep atoms that **change a decision** (the winner, the binding constraint, the
  deal-breaker, the price gap, the recurring complaint that survives triangulation).
- Cut atoms that merely **restate, decorate, or pad** (generic praise, marketing
  copy, near-duplicate facts, tangents).
- **Fewer-but-essential is the target. This does NOT mean less information** — it
  means no noise. If two atoms say the same thing, keep the better-sourced one.
- **Scale output depth to the context the request gives:**
  - "N pages of information" -> go deep; aim for breadth and supporting detail
    proportional to N.
  - "M topics" with no length -> cover **all M** topics; expand a topic only if the
    request flags it important.
  - A subject the request calls important -> find more on it; add depth there.
  - No size signal at all -> default to the crucial main points, breadth over depth.
- Hard ceiling: 90 atoms total. Above 90, compress again — drop the weakest by the
  decision-change test, never by chopping a whole required topic.

---

## 3. The replacement decision tree

When an atom fails a check:

```
fail
 ├─ Can a same-locale / in-budget / in-date / constraint-honoring
 │  alternative be found from an equal-or-better source?
 │     YES -> replace the failed atom with the alternative (re-run the 5 checks
 │            on the replacement before keeping it).
 │     NO  -> emit a NO INFORMATION line (section 4) and remove the atom.
 └─ Never: keep the failing atom, soften it, or hide the failure.
```

Replacement must be a *real* fetched fact, never an invented one. If discovery
turns up nothing valid, the honest output is the no-information line — that is a
successful result, not a gap to paper over.

---

## 4. The no-information statement format

One line, placed in the section where the missing item belongs:

```
NO INFORMATION: <what was sought> — <why removed: locale | budget | date |
constraint | no source | not triangulated>.
```

Examples:

```
NO INFORMATION: a 7-seat rental under €60/day in Cluj for those dates — every
available 7-seater exceeded budget.
NO INFORMATION: gluten-free version of this dish from Lidl Bucharest — no
gluten-free flour SKU in the current flyer.
NO INFORMATION: independent confirmation of the "battery drain" complaint — found
in one thread only, stays single-voice.
```

The phrasing must make clear **there is no information on the matter**, not that the
extractor failed to look.

---

## 5. Sufficiency verdict

Score one word, `strong` or `weak`, and put it in the header.

- **strong** when the surviving, constraint-passing atoms actually answer the E0
  question, drawn from ≥ 1 primary or locale-of-record source, with no required
  topic reduced to only no-information lines.
- **weak** when a required tier or locale is missing, or one source dominates, or
  the answer survives only on speculative/single-voice atoms. Add a one-line note
  on exactly what is missing so the downstream tool can hedge.

If the verdict is weak on the central question, say so plainly rather than
inflating confidence because the corpus looked large.

---

## 6. Worked micro-examples

**Car rental, wrong city.** Query: rent an SUV in Porto, ≤ €50/day, this weekend.
Atom "Compact SUV €38/day, Lisbon, Avis" fails LOCALE. Replacement search finds
"Compact SUV €45/day, Porto airport, Europcar, picked weekend dates" — passes all
five, kept. No Porto 7-seater under budget existed -> one NO INFORMATION line.

**Food, dietary constraint.** Query: dessert from Lidl Bucharest, under RON 40,
nut-free. Atom "hazelnut tart base, RON 22" fails CONSTRAINT (allergen).
Replacement "apple-cinnamon tart, 4 ingredients, RON 31, current flyer" passes.
Kept with currency + date + store.

**Opinion, single-voice.** Query: is the new app version worse? One Reddit thread
says "sync broke." It fails TRIANGULATION (one thread). It stays single-voice and
is reported as such; if a second independent platform confirms, it is promoted to a
consensus atom.
