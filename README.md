# Smart Offer

Smart Offer is a desktop decision-support tool for commercial banking teams. It analyzes customer portfolio data, validates data quality, scores product opportunities, and surfaces the next best product for each customer through an offline bilingual interface.

The product is designed for relationship managers, portfolio teams, sales strategy teams, and campaign operations. Its main purpose is to turn a raw customer workbook into clear, explainable recommendations such as:

- Which product should be offered next to a customer
- Which customers belong in a product-specific campaign list
- Which recommendations are strong, weak, or blocked by risk / data-quality issues
- Which portfolio segments contain the biggest reachable opportunity pools

## Core Purpose

The central business objective of the tool is **Next Best Product**.

That means Smart Offer does not only list product gaps. It prioritizes the *most suitable next action* by combining:

- Current product ownership
- Segment and relationship context
- Product-specific business rules
- Risk and rating constraints
- Data-quality signals
- Recommendation confidence

The result is a ranked recommendation set for each customer:

- `Top 1`
- `Top 2`
- `Top 3`

These outputs are available both at portfolio level and at individual-customer level.

## Main Capabilities

### 1. Data Intake

The tool loads customer data from:

- `.xlsx`
- `.xlsm`
- `.csv`

When a file is loaded, the pipeline:

1. Reads the source workbook or CSV.
2. Preserves source-level warnings.
3. Maps incoming columns into the internal Smart Offer schema.
4. Validates required fields and business consistency.
5. Engineers derived features.
6. Scores recommendation candidates.
7. Populates all downstream pages.

### 2. Data Quality Review

Smart Offer includes a dedicated Data Quality page that highlights:

- Errors
- Warnings
- Informational findings
- Impacted row counts
- Sample affected customer IDs

This is important because recommendation quality depends directly on data readiness. The tool is intentionally transparent: it does not hide quality issues behind a score.

### 3. Portfolio-Level Recommendation Review

The Batch Recommendations page lets users:

- Search by customer ID or rating
- Filter by segment
- Filter by risk level
- Filter by recommended product
- Review scored portfolio rows
- Drill down directly into a selected customer
- Export the filtered recommendation table

This makes it possible to move from strategy view to execution view quickly.

### 4. Customer Advisor View

The Customer Advisor page is built for one-to-one interpretation.

It allows users to:

- Select a customer from the dataset
- Review customer profile fields
- Inspect current product ownership
- Run manual what-if analysis
- See explainable Top 1 / Top 2 / Top 3 recommendations
- Review talking points and suggested actions
- Export a customer explanation sheet

This page is meant to support relationship-manager conversations, sales planning, and recommendation explainability.

### 5. Opportunity Pool Analysis

The Opportunity Pool page shows which products have the broadest reachable audience.

It helps answer questions such as:

- Which product has the largest campaign potential right now?
- Which segment dominates a given product opportunity?
- How many customers can be targeted for a selected product?
- How much of that pool is flagged by risk or review conditions?

### 6. Export Center

The Export Center packages all operational outputs in one place.

Supported exports:

- Full recommendation table
- Data quality report
- Product target list
- Customer explanation sheet

All exports are timestamped and saved into the local `outputs` folder.

## Product Target List Logic

The **Product Target List** export is important and often misunderstood.

If a user selects a product such as `POS Device`, the export does **not** only pull customers whose `Top 1` is POS. It includes every customer where the selected product appears in:

- `TOP_1_PRODUCT`
- `TOP_2_PRODUCT`
- `TOP_3_PRODUCT`

The export also includes a `MATCHED_RANKS` column. This explicitly shows whether the selected product matched:

- `TOP_1`
- `TOP_2`
- `TOP_3`
- or multiple ranks

This makes the export useful for both:

- high-priority campaign targeting
- broader opportunity-pool review

## Risk and Rating Guardrails

Smart Offer now includes hardened risk / rating guardrails.

These guardrails are especially important for credit-linked product recommendations.

### What is checked

- Missing ratings
- Placeholder ratings
- Invalid rating formats
- Out-of-policy business ratings
- Credit eligibility gaps
- Rating-based manual review requirements

### Current guardrail behavior

- Ratings such as placeholders or malformed values are marked for manual review.
- Out-of-policy ratings such as `A11`, `A12`, `O13`, and `O14` are treated as business outliers for automated recommendation use.
- Credit-related products are blocked when risk / eligibility rules are not satisfied.
- Rating warnings are surfaced in user-facing recommendation outputs.
- Manual-review cases receive penalties and confidence adjustments.

### Why this matters

Without these controls, the tool could recommend credit-sensitive products to profiles that should be paused for manual review. The guardrails make the recommendation engine safer, more defensible, and more aligned with banking practice.

## Bilingual User Experience

The tool supports:

- English
- Turkish

Default language is **English**.

Users can switch language from the top-right language selector. When Turkish is selected, visible interface labels are presented in Turkish business terminology.

## User Interface Pages

### Executive Dashboard

Provides a high-level portfolio view:

- customer volume
- average criteria count
- action-ready population
- high-confidence volume
- high-risk / review volume
- segment mix
- risk distribution
- recommendation concentration
- executive insights

### Data Intake

Used to:

- load the default workbook
- browse for a custom file
- monitor pipeline progress
- review load summary
- review loader warnings

### Data Quality

Used to:

- inspect validation issues
- understand impact severity
- review detailed issue descriptions
- export remediation reports

### Batch Recommendations

Used to:

- scan the scored portfolio
- filter campaign slices
- compare confidence and risk
- jump into customer-level review

### Customer Advisor

Used to:

- inspect one customer in detail
- simulate a profile manually
- understand why a product is recommended
- prepare a relationship-manager conversation

### Opportunity Pool

Used to:

- identify largest product opportunity areas
- review product reach by segment
- export product-specific target lists

### Export Center

Used to:

- collect all downstream outputs in one place
- export operational files without navigating each page

### Help and Methodology

Used to:

- explain the operating model
- explain scoring logic
- explain guardrails
- explain export behavior

## Recommendation Engine Overview

At a high level, recommendation logic follows this structure:

1. Determine missing products for the customer.
2. Start from configurable base scores.
3. Apply product-specific business-rule boosts.
4. Apply risk penalties.
5. Apply data-quality penalties.
6. Remove or block ineligible products.
7. Rank remaining products.
8. Produce Top 1 / Top 2 / Top 3 with confidence and rationale.

## Explainability Model

Smart Offer is intentionally explainable. Recommendation cards are not just numerical outputs. They also include:

- a reason for recommendation
- a talking point
- a suggested next action
- risk notes when applicable

This is important for adoption inside commercial banking teams. Users need to understand *why* a recommendation exists before they trust or act on it.

## Expected Input Themes

The current project is built around a commercial portfolio dataset that includes fields such as:

- customer identifier
- segment / portfolio cluster
- rating
- missing-value count
- credit limit
- credit risk
- criteria count
- current product ownership flags

From these inputs, the system infers both:

- product gap structure
- next best product priority

## What the Bank Can Gain

Used correctly, Smart Offer can help the bank:

- prioritize the highest-fit next product per customer
- improve campaign targeting precision
- reduce generic outbound activity
- make portfolio reviews more consistent
- identify underpenetrated products
- recognize segments with strong cross-sell potential
- separate sales opportunity from risk / data-quality noise
- support relationship managers with explainable recommendations

## Behaviors the Tool Can Help Interpret

Depending on the available data, the tool can help interpret behaviors such as:

- low product depth despite active relationship signals
- transfer-heavy customers without adjacent product penetration
- customers with simple transaction behavior but strong expansion potential
- customers whose rating / credit profile supports or blocks product growth
- inactive or low-engagement segments that may need different offer logic
- differences between segment types in product-fit patterns

## Local Run

Run the desktop app from the project root:

```powershell
python .\main.py
```

## Project Structure

High-level structure:

```text
main.py
app/
  config/
  core/
  ui/
  i18n.py
Database/
outputs/
logs/
logo/
```

### Key modules

- `main.py`: application shell, navigation, language switcher, lifecycle
- `app/core/`: pipeline, scoring, rules, validation, explainability, export helpers
- `app/ui/`: dashboard and workflow pages
- `app/i18n.py`: lightweight EN/TR translation helpers
- `app/config/`: scoring and application configuration

## Operational Notes

- The app runs offline.
- Outputs are written locally.
- The app is designed around a desktop workflow.
- Close-button behavior is expected to terminate the running UI session.
- The Customer Advisor selector intentionally starts blank by default.

## Current Design Principles

The current UI is built around the Smart Offer visual system:

- consistent page headers
- shared KPI cards
- shared insight panels
- shared export language
- consistent white logo zone
- non-white page-header strip for visual separation

## Suggested Next Steps

A practical implementation roadmap is:

1. Extend bilingual coverage to every remaining dynamic message.
2. Add deeper segmentation and campaign slicing.
3. Add stronger manual-review workflow for guarded recommendations.
4. Add product-level eligibility dashboards.
5. Add more scenario simulation in Customer Advisor.
6. Add business-user documentation for data-preparation rules.

## Summary

Smart Offer is a local banking recommendation studio focused on one outcome: helping teams identify the next best product in a way that is explainable, exportable, and operationally usable.

It connects data loading, quality review, product ranking, individual-customer explanation, and campaign export into one workflow.

