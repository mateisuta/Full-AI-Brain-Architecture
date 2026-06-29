---
name: job-search-tracker
description: "Personalized job search workflow: user uploads a resume (and optionally cover letters or background notes), specifies a target location and field, and receives (1) a ranked Excel workbook of real open positions with cost of living, competitiveness rating, pay, company, role, location, value score, application links, and deadlines, and (2) a tailored cover letter in DOCX format for each role they want to apply to. Competitiveness is scored 1=easy to 3=hard; value score = net financial benefit divided by competitiveness. Handles any country, city, or industry. Designed for international students, EU nationals, or anyone optimizing for the best chance of acceptance AND highest net earnings relative to local cost of living."
metadata:
  version: '1.1'
  author: Perplexity Computer
---

# Job Search Tracker

A complete, repeatable workflow: parse the user's profile → search for real open positions → score and rank by value → build a professional Excel workbook → write tailored cover letters on demand.

---

## When to Use This Skill

Load this skill whenever the user:

- Uploads a resume, CV, or cover letter and asks to find jobs or internships
- Describes their background and asks where they should apply
- Wants a spreadsheet of job opportunities ranked by best chance of getting hired
- Asks for a cover letter for a specific role
- Wants to compare jobs by pay vs. cost of living vs. competitiveness

---

## Step 0 — Parse the User's Profile

Before searching, extract every useful fact from the uploaded files and any messages:

| Field | Where to find it |
|---|---|
| Name, email, phone, LinkedIn | Resume header |
| Education (school, degree, GPA, graduation year) | Resume education section |
| Work experience (companies, roles, dates, responsibilities) | Resume experience section |
| Skills (technical, language, software) | Resume skills section |
| Nationality / citizenship | Resume, cover letters, or user statement |
| Visa / work eligibility | Infer from nationality + location target |
| Target field | User message |
| Target location(s) | User message |
| Preferred duration | User message (internship = 3–12 months, full-time = permanent) |
| Preferred period | User message (e.g., May–September, May–February) |
| Any bonus context | Cover letters — tone, priorities, career goals |

Store this profile mentally. Reference it throughout every step.

**Visa logic shortcut (Updated for 2025/2026):**
- EU/EEA/Swiss citizen → works in all 27 EU + EEA + CH countries with zero cost, zero paperwork (just national ID).
- Romanian, Bulgarian, Polish, etc. → automatically EU citizen.
- US F-1 student → needs CPT/OPT for US work; needs work visa for most non-EU countries.
- Non-EU international student in an EU country → check bilateral internship agreements.
- **2025/2026 EES Compliance:** Non-EU nationals traveling or working short-term will be subject to the new digital Entry/Exit System (EES) biometric tracking starting late 2025. 
- **Financial Proof Changes:** For non-EU students (even from visa-exempt countries), countries like Ireland now strictly enforce standardized financial proof for living costs. Poland has also tightened language/document verification.

---

## Step 1 — Confirm Target Parameters

If the user has not specified all of the following, ask in a single question block before proceeding:

1. **Target location(s)** — city, country, or region (e.g., "Amsterdam", "Germany smaller cities", "anywhere cheap in EU")
2. **Target field** — e.g., finance, software engineering, marketing, consulting
3. **Role type** — internship, graduate scheme, full-time, part-time
4. **Duration preference** — e.g., 3 months, 6 months, 12 months, no preference
5. **Period preference** — e.g., May–September, May–February, immediate start, flexible
6. **Minimum pay threshold** — optional, e.g., "only paid roles", "at least €800/month"

If context is already clear from the uploaded files and messages, skip asking and proceed directly.

---

## Step 2 — Cost of Living Research

For each target city/country, look up or estimate monthly cost of living (housing + food + transit). **Note: Do not conflate CoL with savings rate.** Mid-level engineers may net similar disposable income in lower CoL hubs like Warsaw/Kraków as they do in high-salary, high-cost cities like Berlin or London.

| City tier | Estimate (€/month) | Lifestyle / Savings Note |
|---|---|---|
| Very cheap (Tbilisi, Bucharest, Sofia) | €400–700 | High savings rate if working remotely |
| Cheap EU (Warsaw, Krakow, Zagreb, Prague) | €700–950 | High tech demand relative to cost |
| Mid EU (Lisbon, Porto, Vienna, Amsterdam) | €900–1,300 | Amsterdam 30% ruling is a massive net boost |
| Expensive EU (Zurich, London, Copenhagen) | €1,500–2,500 | Brutal rent costs; highest absolute salaries |
| US major cities | $2,000–4,000 | Very high compensation ceilings |

Use web search to get current estimates if the city is unusual or the user wants precision.

---

## Step 3 — Search for Real Open Positions

**Use browser_task or search_web to find actual, currently open listings.** Do NOT invent roles.

### Recommended sources (search all that apply):
- **WeAreDevelopers** — Highly recommended for developer/tech-specific roles in Europe.
- **Wellfound (AngelList)** — Best for startup-focused roles.
- **EURES (eures.europa.eu)** — Official EU mobility portal.
- **LinkedIn Jobs** — filter by location, date posted (last 30 days), experience level
- **Glassdoor & Levels.fyi** for salary benchmarking
- **iAgora.com** — best for EU internships with English listings
- **eFinancialCareers** — For finance/fintech specific roles.
- **Indeed** (country-specific: de.indeed.com, fr.indeed.com, etc.)
- Graduate/intern-specific boards: Gradcracker, RateMyPlacement, Euraxess, AIESEC

### Search strategy:
1. Start with the user's primary field + target location
2. Run 3–5 parallel searches covering: large firms, boutiques, NGOs/public sector (if relevant), fintech/startups
3. For each hit, record: company, role title, location, duration, pay (if listed), application URL, deadline
4. Aim for **15–25 roles minimum**. More is better — the ranking will surface the best ones.
5. Exclude roles the user has already applied to (if mentioned).

---

## Step 4 — Score Each Role

For every role, calculate three values:

### Competitiveness Score (1–3)
| Score | Meaning | Indicators |
|---|---|---|
| 1 = Easy | High acceptance odds | Rolling deadline, small/boutique firm, niche city, open call, NGO, SME, few applicants |
| 2 = Medium | Selective but reachable | Brand-name employer, 2–3 interview rounds, structured but not elite process |
| 3 = Hard | Very competitive | Top-tier firm (Goldman, McKinsey, Google, JPMorgan), structured assessment centres, hundreds of applicants |

### Net Financial Benefit (€)
```
Net Benefit = (Monthly Stipend − Monthly CoL) × Duration in Months − One-Way Travel Cost
```

- If the user is local (applying in their home city), travel cost = 0
- Use 0 for unpaid roles in the stipend field; they can still rank if CoL is very low

### Value Score
```
Value Score = Net Financial Benefit ÷ Competitiveness Score
```

Higher = better. A role with high pay and low competition will always rank above a hard-to-get role with equal pay.

---

## Step 5 — Build the Excel Workbook

Use **openpyxl** (Python) to build a professional `.xlsx` file. Follow the office/xlsx skill conventions if loaded.

### Required sheets:

**Sheet 1: Ranked Roles** (pre-sorted by Value Score descending)
*Columns: Rank, Company, Role, Location, Country, Visa Status, Start Date, Duration, Stipend, CoL, Travel, Net Benefit, Competitiveness, Value Score, Deadline, Notes, URL.*

**Sheet 2: Cost of Living Reference**
*Table of all target cities with CoL range, estimated monthly figure, visa situation.*

**Sheet 3: Methodology**
*Explain Value Score formula, Competitiveness scale, data sources.*

**Sheet 4: Application Tracker**
*Same roles listed again with Status, Date Applied, Interview Date, Offer Received, Notes.*

### Formatting rules:
- Blue text on hardcoded input cells; Black text on all formula cells.
- Color scale on Value Score column (red=low, yellow=mid, green=high).
- Highlight urgent deadlines (within 14 days) in yellow/orange.

---

## Step 6 — Write Cover Letters (on demand)

When the user asks for a cover letter for a specific role:

1. Fetch the job posting URL if not already read
2. Extract: role title, department, hiring manager name (if listed), reference number, key requirements
3. Write a tailored 4–5 paragraph cover letter focused on directly connecting past projects to current requirements.
4. Output as a `.docx` file.

---

## Step 7 — Deliver

1. Share the Excel file with the user
2. Summarize the top 5 roles by value score in your response
3. Call out any urgent deadlines explicitly (within 14 days = urgent)
4. Offer to write cover letters for any roles of interest
