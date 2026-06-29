# PDF Engine: Visual Design & Formatting Specification

This document contains the exact layout mathematics required to perfectly replicate the high-quality reference documents.

## 1. Page Geometry & Document Structure
- **Paper Size:** A4, **Margins:** `2.5cm` globally.
- **Alignment:** Fully justified paragraphs (`justify: true`).

## 2. Global Typography
- **Primary Font Stack:** `"Inter"`, fallback to `"Helvetica"`, then `"Arial"`.
- **Body Text:** Size `12pt`, Color (Fill) `#0F172A`, Weight Regular, Leading `0.8em`.

## 3. Heading Hierarchy
All headings are colored Teal (`#0F766E`). Block spacing: top margin `1.5em`, bottom margin `0.5em`.
- **H1:** Size `26pt`, Weight: `"bold"`
- **H2:** Size `18pt`, Weight: `"bold"`
- **H3 & Below:** Size `14pt`, Weight: `"bold"`

## 4. Header, Footer & Watermark Logic
- **Headers:** Active on `page_num > 1`. Left Column: Essay Title in `9pt`, `#475569`, `"italic"`. Right Column: Page Counter (e.g., `p. 2`) in `9pt`, `#475569`, Regular.
- **Background Watermark:** Active on `page_num > 1`. Text: `"Matei-Ionuț Șuță"`. Styling: `140pt`, `"bold"`. Color: `rgb(15, 118, 110, 4%)`. Rotation: `-45deg`.

## 5. Cover Page Specifications
- **Main Title:** Size `26pt`, Weight `"bold"`, Fill `#0F766E`.
- **Subtitle:** Size `16pt`, Fill `#475569`, placed `v(0.5cm)` below the title.
- **Author/Date Block:** Text: `"Prepared by: [Authors]"`, Size: `12pt`, Color: `#475569`.

## 6. Callout Box System
Width `100%`, inset padding `15pt`, border radius `4pt`. (These must be rendered natively, do not leak raw `#box_do` tags into markdown if unrendered).
- **"Do" Box:** Fill `#ECFDF5`, Stroke `2pt` solid `#A7F3D0`, Header Text `14pt` bold `#065F46`.
- **"Be Careful" Box:** Fill `#FEFCE8`, Stroke `2pt` solid `#FDE047`, Header Text `14pt` bold `#854D0E`.
- **"Avoid" Box:** Fill `#FEF2F2`, Stroke `2pt` solid `#FECACA`, Header Text `14pt` bold `#991B1B`.
