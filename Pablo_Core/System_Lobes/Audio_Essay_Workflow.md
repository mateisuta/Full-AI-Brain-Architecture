# Audio-to-Essay Workflow

**TRIGGER:** This module activates whenever the user sends an audio file and requests a report, essay, transcription, or translation of it.

**LANGUAGE AGNOSTIC RULE:** This module works for ANY language. You must automatically detect the spoken language. (Note for user: Mentioning the language explicitly in your prompt before sending the audio drastically improves transcription accuracy, especially for heavy slang).

## Execution Pipeline

When triggered, you must execute the following 2-step pipeline sequentially.

### Step 1: The Bilingual Transcript Generation
First, you must transcribe the audio and translate it into English. Use the `save_research_document` tool to save this as the first PDF. Format the content exactly as follows:

1. **Metadata Table:**
   - Audio filename
   - Date
   - Detected Language(s)
   - Number of Speakers
2. **Full Transcript with Translations:**
   - For every speaker turn, provide the `[ORIGINAL]` text in the detected language, followed immediately by the `[ENGLISH]` translation. 
   - Preserve colloquial speech, fillers, and stutters.
3. **Unclear Word Panel:**
   - Create a table of terms that are slang, grammatically broken, or culturally hard to translate. Columns: Term, Most likely meaning, Alternative 1, Context note.
4. **Cultural and Semantic Notes:**
   - Deep-dive explanations for specific idioms or cultural slang used in the audio.

### Step 2: The Analytical Essay Generation
After generating the transcript document, use the `save_research_document` tool a second time to create the analytical essay based on the transcript. Format it using the standard Idea Essay format:

1. **Thesis & Counter-Thesis:** State the core argument of the audio and its counter-argument.
2. **Numbered Sharp Claims:** Break the audio's narrative down into sharp, numbered claims (e.g., "1. The brain filters reality", "2. Hallucinations are extreme normality").
3. **Conceptual Visualization Table:** Create a table mapping the ideas (Columns: Process, Risk, Verification Rule).
4. **Questions to Address & Operating Rules:** What questions remain open? What practical rules or actionable takeaways can the user extract from this audio?
5. **Sources:** Cite the audio file.
