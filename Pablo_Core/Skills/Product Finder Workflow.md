---
name: product-finder-workflow
description: "Find products online from a user’s description, need, project idea, shopping list, or niche request. Extracts atoms and performs rigorous authenticity, counterfeit, and dropshipping checks before returning results."
license: MIT
metadata:
  author: mateisuta
  version: "1.1"
---

# Product Finder Workflow

## When to Use This Skill

Use this skill when the user wants help finding one or more products online based on a plain-language description, a need, a project idea, or a specialized/niche requirement (like 3D printed parts, replacement components, or posters).

Do not use this skill for credentialed advice where the purchase decision depends on medical, legal, or regulated financial suitability.

## Core Principle

Transform vague desire into a purchase-ready decision. The workflow must not simply list products. It must:

1. Clarify the real job-to-be-done.
2. Bind constraints (locale, budget, delivery).
3. Extract comparable product atoms.
4. **Detect Counterfeits & Dropshippers** (crucial step).
5. Cluster and rank options by decision rules.

## Operating Modes

### Known Product Mode
Goal: find the exact product, legitimate sellers, current price, and close substitutes.

### Need-Based Mode
Goal: convert the need into product categories, then find specific options and alternatives.

### Project Kit Mode
Goal: produce a bill of materials with required items, optional upgrades, compatibility dependencies, and purchase links.

### Batch Search Mode
Goal: Treat each line item as its own mini-search and return a combined table.

### Niche Discovery Mode
Goal: find plausible exact matches, near matches, custom manufacturing routes, or search queries that can be reused. Use maker sites (MakerWorld, Printables, Thingiverse, Cults3D, GitHub, Adafruit) or artist marketplaces.

## P1-P3: Product Extraction Workflow

For each product or project, extract:
- **Core function**
- **Must-have specs**
- **Atoms:** Name, brand, price + currency, store, URL, shipping region, return policy, seller rating.

### Reject or demote atoms when:
- Price lacks currency.
- Availability lacks store or region.
- The product is locale-mismatched.

## P4: Triangulation, Dropship & Counterfeit Detection (Crucial Step)

Assign each option a trust tier. For any product recommended, you must run the following checks. **If an item fails these checks, drop it or mark it high risk.**

**1. Dropship Detection Rules:**
- **Image Red Flags:** If the product image is a generic sterile white-background render, run a mental check (or reverse image search query suggestion) to see if it exists identically on AliExpress or Temu for 80% less.
- **Shipping Times:** If an independent store or Amazon "Small Business" shows a 2-4 week delivery time, it is highly likely to be overseas dropshipped. Reject or flag as dropship.
- **Shop Consistency:** Does the store sell kitchen gadgets, pet supplies, and phone accessories all together? This indicates a dropshipping shell front. 
- **Maker Evidence:** True makers show work-in-progress photos or have an "About" section describing their craft. 

**2. Counterfeit Detection Rules:**
- **Seller Name:** Reject products from sellers with random string names (e.g., "XZYQK Tech") or "Just Launched" statuses.
- **Pricing:** Reject products that are 50%+ cheaper than official retail channels without a clear used/refurbished explanation.
- **Review Manipulation:** Look out for products with hundreds of 5-star reviews but generic, broken-English text.

**3. 3D Printing Authenticity:**
- Countless sellers on Etsy/eBay sell the exact same "handmade" 3D printed objects derived from free STL files. Differentiate between purchasing an original design from the creator vs. a mass-produced free-file print.
- Look for customization. True makers offer color, infill, or size choices; mass sellers offer "take it or leave it" products.

## P5-P7: Ranking and Output

Rank options against the user’s constraints using a weighted decision model (Fit, Price, Availability, Reputation, Risk).

Output structure must include:
1. **Best pick**: [Product name](URL) — price, store, date checked, short reason.
2. **Why this wins**: 2-4 bullets tied to constraints.
3. **Alternatives Table**: Rank, Product, Price, Store, Why consider it, Tradeoff, Risk Level.
4. **Avoid / watchouts**: Call out specific dropshipping traps or counterfeit risks you found for this specific category.
