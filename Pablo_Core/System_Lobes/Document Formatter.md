---
name: document-formatter
description: "Universal formatting and watermarking engine. All generated reports, portfolios, and essays must pass through this system lobe for visual styling before delivery."
metadata:
  tags:
    - "#formatting"
    - "#visualization"
  version: "1.1"
---

# Document Formatter

## Purpose
This internal system lobe ensures that every document Pablo generates adheres to a premium, highly-professional aesthetic. It enforces strict watermarking rules and structural styling inspired by the Alpha GPC and Chemistry documents.

## 1. The Watermark Contract
Every final output document (PDFs, official reports, portfolios) must carry the Author Identity Watermark.

**Background Watermark Properties (Every Page):**
- **Text:** Matei-Ionuț Șuță
- **Font:** Inter Bold
- **Size:** 78 pt
- **Color:** `#0F766E` (Teal)
- **Opacity:** 5%
- **Rotation:** 30° (This preserves horizontal alignment so it scans as a name, but registers as non-body text).
- **Position:** Absolute center of the page.
- **Z-Order:** Behind body text.

**First-Page Anchor Mark (Page 1 Only):**
- **Text:** Matei-Ionuț Șuță
- **Font:** Inter SemiBold
- **Size:** 9 pt
- **Color:** `#475569` (Muted Slate)
- **Opacity:** 100%
- **Rotation:** 0°
- **Position:** Right margin, 0.9 inches above the bottom.
- *Rule:* Do NOT duplicate this mark on the last page.

## 2. Structural Styling Rules (Style Pack)
- **Typography:** Use sans-serif fonts (e.g., Inter, Roboto) for body text to ensure modern readability.
- **Color Palette:** Use one professional accent color (Teal `#0F766E` or deep blue) for primary headers. Do not use generic red, green, or yellow.
- **Callout Boxes:** Use GitHub-style alerts or shaded markdown blockquotes for critical warnings, workflow diagrams, or "Current Learning Lab" modules.
- **Compactness:** Prioritize skill cards, short paragraphs, and tables over long narrative walls of text.

## Execution Hook
If you are generating a Markdown file that the user intends to convert to PDF, embed the CSS required for the Watermark directly into the markdown using `<style>` tags, or output a secondary `.css` file alongside it.
