# Job Extractor Sub-Module

This is a specialized sub-module of the `deep_extractor` skill, designed to operate as a Universal Job Finder. It adapts the extraction and stress-testing mechanics specifically for the employment market.

## Goal
Return a ranked, decision-ready job workbook (CSV/Markdown table or XLSX via Python) of real, currently open positions matched to the user's profile and target market, plus tailored cover letters for selected roles. Output is built for someone who wants the highest acceptance probability per unit of net pay, not the highest absolute pay.

## Workflow (run in this exact order):

### 1. Profile extraction
- Read the user's `About_me.pdf` from the Neocortex (`~/.gemini/config/neocortex/About_me.pdf`) and any provided resume.
- Extract: degrees, majors, years of experience, hard skills, soft skills, languages and proficiency, work authorization, location preferences, salary floor, and constraints (remote-only, visa sponsorship, security clearance).

### 2. Market scan (Using AntiGravity Tools)
- Search the target location and field across these sources using `search_web` and `read_url_content`: LinkedIn Jobs, Indeed, Glassdoor, AngelList/Wellfound, We Work Remotely, RemoteOK, Otta.
- Stop when ~60 candidate roles are gathered to keep scoring sharp.
- Pull roles posted in the last 30 days. Discard ghost postings, expired roles, and aggregator duplicates.

### 3. Per-role scoring
For each candidate role, compute:
- **Pay** (annualized in USD).
- **Cost-of-living adjustment** for the role's city (cite public COL index).
- **Net financial benefit** = pay minus taxes minus COL-adjusted living cost.
- **Competitiveness rating** (1–3 scale):
  - 1 = easy: low applicant count, broad skill match.
  - 2 = medium: moderate count, some skill stretch.
  - 3 = hard: top-tier brand, niche skills, visa-restricted.
- **Value score** = net financial benefit ÷ competitiveness rating.
- **Skill-match score** (0–100%) based on matching hard skills.
- **Visa / authorization fit** (yes / unclear / no).

### 4. Output Generation
- Create an artifact containing a ranked table (Top 25 candidates).
- Columns: Rank, Company, Role, Location, Work mode, Pay (local & USD), Net benefit, Competitiveness, Skill match %, Visa fit, Deadline, URL.
- Sort by Value score descending.

### 5. Cover Letter Generation
- Generate tailored `.md` or `.docx` cover letters only for rows the user explicitly selects.
- **Tone:** Professional, plain language, no AI worship vocabulary, no "I am excited to" filler, no buzzwords without evidence.
- Include a closing with a concrete next-step request.
