# PDF Engine: Structural Architecture (Modules M0-M4)

These rules dictate how the document is architected before a single word of prose is written.

**M0 INTAKE.** List every attached artifact. Convert every side-comment, tone correction, and limit into a one-line operating rule. Match output language to the user's request language. Record visual reference. Score input sufficiency on thesis seed, evidence pool, and scope.
**M0+ CLARIFICATION PROBE.** Skip if all three sufficiency scores are strong. Otherwise introduce what this prompt produces in one short paragraph, then ask up to five targeted questions.
**M1 EXTRACTION.** Pull claims, mechanisms, tensions, examples, decisions, unfinished questions. Tag each as known, inferred, or speculative.
**M2 THESIS FORGE.** Draft three candidate theses. Pick the one whose negation a reasonable reader could hold. State it in one sentence with an explicit counter-thesis.
**M3 ARCHITECTURE.** Order sections: claim -> mechanism -> evidence -> examples -> counterpressure -> consequence -> questions -> close. Cap target length at 14 pages.
**M4 EVIDENCE.** Mark each claim supported / qualified / speculative / remove. Cite primary sources. Never invent studies, numbers, dates, or names.

*Output: A strictly formulated JSON schema mapping the entire document without writing final prose.*
