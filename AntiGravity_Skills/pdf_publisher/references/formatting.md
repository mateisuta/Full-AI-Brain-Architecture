# PDF Engine: Visual Design & Formatting Specification

This document contains the exact layout mathematics required to perfectly replicate the high-quality reference documents.

## 1. Page Geometry & Document Structure
- **Paper Size:** A4 or US Letter.
- **HARD RULE - Margins:** Always respect exactly 0.75 inches (1.9cm) hard margins (left, right, top, bottom) ONLY for text and formatting. 
- **Exemptions:** Background colors (e.g., full-page fills or bleed elements) are exempt and may extend beyond these 0.75-inch margins if required for visual design.
- **Alignment:** Fully justified paragraphs (`justify: true`).

## 2. Global Typography
- **Contextual Primary Font Stack (Intuition Engine):** 
  - *Finance / Data-Heavy / Academic Reports:* Use `"Times New Roman"`, `"Linux Libertine"`, or `"Georgia"` to project density and authority.
  - *Recipes / Modern / General Overviews:* Use `"Helvetica"` or `"Arial"` for a clean, premium sans-serif layout.
- **Body Text:** Size `12pt`, Color (Fill) `#0F172A`, Weight Regular, Leading `0.8em`.
- **The Kicker Font Style:** Fully capitalized, tiny font, with massive letter-spacing (e.g., `#text(size: 10pt, tracking: 0.2em, weight: "bold")[T E X T]`). Use this style for overlines, kickers, and section headers to add premium editorial texture.
- **HARD RULE - Anti-Hyphenation & Single-Row Priority:** Titles MUST fit onto a single row whenever possible. You must aggressively shrink heading font sizes (e.g., from 27pt down to 22pt or 18pt) to ensure they fit cleanly on one line without wrapping. Completely ban hyphenation (dashes separating words). Extra-long titles should be shortened or down-sized; only stack them if absolutely unavoidable.

## 3. Heading Hierarchy & Numbering Logic
All headings are colored Teal (`#0F766E`). 
- **HARD RULE - Spacing**: Block spacing MUST leave one full space after all titles. (e.g., `above: 1.5em, below: 1.2em`).
- **H1:** Size `27pt`, Weight: `"bold"`
- **H2:** Size `17pt`, Weight: `"bold"`
- **H3 & Below:** Size `14pt`, Weight: `"bold"`

**CRITICAL NUMBERING RULE:** 
- **Long Documents (e.g., 5+ sections or complex structures):** You MUST maintain strict hierarchical numbering for sections. Use clean, zero-padded numbers (e.g., `01`, `02`, `03.1`, `04.2`). For massive reports, you may use an overline style above the main heading (e.g., smaller text saying "SECTION 02"). Formatting must remain rigorously constant throughout.
- **Short Documents (e.g., 1-3 pages, simple overviews):** Do NOT use numbers. Use small, descriptive titles to represent main points without numerical indexing.

## 4. Header, Footer & Contents Taxonomy
- **Headers:** NO HEADERS. Do not use top headers.
- **Footers:** Active on `page_num > 1`. Must contain a 100% width horizontal line on top. Left Column is Document Title (`9pt`, `#475569`). Right Column is Page Counter (`9pt`, `#475569`).
- **Contents Taxonomy (Intuition Engine selects based on length):**
  1. **Standard Contents (6-16 Pages):** A clean `#outline()` immediately following the cover page, accompanied by a brief "What this report covers" introduction.
  2. **Heavy Contents (17+ Pages):** A comprehensive outline that MUST include a "How to Read" guide (explaining data trials, evidence grades, etc.), alongside a deeper introduction exploring the methodology, thesis, and counter-theses.
- **Background Watermark:** Active on `page_num > 1`. Text: `"Matei-Ionuț Șuță"`. Styling: `140pt`, `"bold"`. Color: `rgb(15, 118, 110, 4%)`. Rotation: `-45deg`.

## 5. Cover Page Taxonomy & Specifications
- **Alignment:** All cover pages are strictly left-aligned (`align(left)`).
- **Title Scaling Restraint:** The main title is baselined at `26pt` (Weight: `"bold"`, Fill: Primary Color). It can be increased contextually by the Intuition Engine for shorter titles, but **NEVER exceeds 33pt**.
- **Kicker Text:** Optional tracked-out, all-caps text above the main title to add visual texture.
- **The Signature Anchor:** Every cover page MUST end with the text `Authored by Matei-Ionuț Șuță using Antigravity 2.0`, locked to the absolute bottom of the page using dynamic spacing (`#v(1fr)`).
- **Landing Page Archetypes (Fully Interchangeable with any Color Palette):**
  1. **The Simple Cover:** No accent line. Must include a **Short Description** block beneath the title, which is strictly colored using the **Primary Theme Color** (e.g., Deep Cyan) to distinctively brand the layout.
  2. **The Abstract Cover:** No accent line. Includes an "Abstract / Brief" block. **Color Sync Rule**: The header "Abstract / Brief" and the body of the abstract MUST exactly match the color of the Subtitle (`#475569` Slate Grey), ensuring seamless harmony.
  3. **The Heavy Academic Cover:** Uses a thick (6pt) vertical accent line anchoring the title block. **Layout Rule**: The Core Thesis and Counter-Argument MUST be deployed in a dual-column grid (`grid(columns: (1fr, 1fr))`), physically pitting them side-by-side on the same page.

## 6. Callout Box System
Width `100%`, inset padding `10pt` (tighter text-to-box ratio), border radius `4pt`. Keep vertical spacing between text and boxes extremely tight (e.g., `v(0.5em)` or less).
- **"Do" Box (`#box_do`):** Fill `#ECFDF5`, Stroke `1.5pt` solid `#D1FAE5`, Header Text `12pt` bold `#065F46`.
- **"Be Careful" Box (`#box_careful`):** Fill `#FEFCE8`, Stroke `1.5pt` solid `#FEF08A`, Header Text `12pt` bold `#854D0E`.
- **"Avoid" Box (`#box_avoid`):** Fill `#FEF2F2`, Stroke `1.5pt` solid `#FEE2E2`, Header Text `12pt` bold `#991B1B`.
- **"Honest Framing" Box (`#box_honest`):** Fill `#F8FAFC`, Left Stroke `2.5pt` solid `#0F766E`, Inline Bold Teal Header. Use this for framing, quotes, or highlighting critical contextual nuance.
- **"Framework" Box (`#box_framework`):** Left Stroke `3pt` solid `#10B981` (dark green), Fill `#ECFDF5` (light mint). NO borders on top, right, or bottom. Used for protocols or rapid facts. **Inside this box ONLY**, aggressively bold main information keys (e.g., **Temperature:**, **Duration:**) to enable rapid scanning.

## 7. Table Integrity
- **HARD RULE - Unbreakable:** Tables MUST be wrapped in an unbreakable block (`#block(breakable: false)`) to force them onto a single page whenever physically possible. If a table is truly massive and must break, it must automatically duplicate the header row on the next page. 
- **Table Aesthetics:** Table headers must **NEVER be bolded**. Use clean, regular text. Rely on the Aesthetic Intuition Engine to determine table colors dynamically based on the document's context. If a table contains repeating categories (e.g., push/pull workout days), apply subtle alternating or categorical background colors to visually group the rows intuitively.

## 8. Contextual Image Integration (Beta)
- **HARD RULE - Authenticity & Sourcing:** Always fetch real, highly-relatable internet images (via curl/download) before compiling. Use vibrant images for casual/food topics, and strictly professional images (machinery, diagrams) for technical reports.
- **CRITICAL BAN - NO AI FOR ORGANICS:** You are strictly forbidden from generating AI images (e.g., via `generate_image`) for food, people, or natural beauty. 
- **AI Exemption:** AI generation is only authorized for highly niche graphs, abstract charts, or technical diagrams where real photography is impossible to find.
- **Skip Protocol:** If you cannot successfully download a real image from the internet, DO NOT generate a substitute. Simply skip the image and compile the document without it.
- **HARD RULE - Layout:** Images MUST be placed next to or close to the relatable content using a dual-column grid (`grid(columns: (1fr, 1fr), gutter: 1em, text_content, image("img.jpg", width: 100%))`). 
- **Width Restriction:** The image column should take up roughly 40% to 50% of the page width. Never let a single image dominate the entire page width unless absolutely necessary for a massive diagram.

## 9. Premium Color Palettes
- **Authorized Pool:** The default color scheme is no longer restricted strictly to Dark Teal/Mint. The Aesthetic Intuition Engine is authorized to select from the following premium color pairings to maintain high aesthetic value:
  1. **Dark Teal & Mint** (The standard aesthetic core)
  2. **Deep Cyans** (For clinical, tech, or hyper-modern layouts)
  3. **Muted Sapphires** (For financial or highly authoritative academic documents)
  4. **Rich Burgundies** (For exotic, culinary, or culturally heavy documents)
