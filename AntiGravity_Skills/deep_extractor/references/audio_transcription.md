# Deep Extractor: Audio Transcription Sub-Lobe

**Purpose:** This modular sub-lobe is specifically invoked when the Deep Extractor encounters an audio file. By keeping this logic separate from the main `SKILL.md`, we prevent context window overload and hallucination.

## Workflow Execution
When processing an audio file, you MUST strictly execute the following steps:

1. **Find File & Identify Language**: Locate the specified audio file and automatically determine the spoken language based on its contents.
2. **Transcribe**: Generate a complete and accurate text transcription of the audio.
3. **Speaker Diarization**: You MUST ALWAYS categorize the speakers. Use explicit labels such as:
   - `SPEAKER A`, `SPEAKER B`, `SPEAKER C`
   - `SPEAKER 1`, `SPEAKER 2`, `SPEAKER 3`
   - Or, if you can infer their names from the context, categorize them explicitly by name.
4. **Handling Ambiguity**: Whenever a word, phrase, or sentence is hard to understand (due to audio quality, overlapping speech, or accent), do NOT hallucinate a definitive answer. Instead:
   - Provide your best guess.
   - Immediately follow it with a small callout window labeled `*context hard to understand*`.
   - Inside this window, provide logical suggestions for what other words could have been said based on the surrounding context.
5. **Save State & Scratchpad Cleanup**: To prevent memory leaks, the resulting transcription MUST be saved directly to the `synthesized_extraction/` folder in your workspace. You must NOT leave massive transcription files in the short-term memory directory.
