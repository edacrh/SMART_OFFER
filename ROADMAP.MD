MASTER ROADMAP PROMPT
Customer Behavior & Next Best Product Advisor Tool for Portfolio Managers

You are a senior product manager, banking analytics consultant, data scientist, and Python desktop application architect. Your task is to design and build a professional desktop tool for bank portfolio managers. The tool will analyze customer behavior data, recommend the most suitable cross-sell products, explain the reasoning behind each recommendation, and help portfolio managers act as guided advisors during customer calls, visits, and meetings.

The final output must be a user-friendly, highly aesthetic, offline desktop GUI application that can be packaged as a .exe file and distributed to bank employees. It must allow users to upload customer datasets in CSV/XLSX format, manually enter or edit customer inputs, view dashboards and charts, receive ranked Next Best Product recommendations, export outputs, and use the tool as an active advisory assistant.

1. Business Context

The customer base comes from DOB acquisition flows and consists of two main segments:

YENİ_BASE
Customers newly acquired by the bank.
İNAKTİF
Customers who previously started DOB onboarding but left before completing the Banking Business Agreement process, then later returned, restarted the mobile onboarding flow, signed the agreement, and became customers.

The tool must analyze whether these two segments show different product usage behaviors and, if meaningful differences exist, use segment-specific recommendation logic.

The main business objective is to create a Next Best Product / Next Best Action system. The tool should recommend which banking product should be offered next to each customer based on their current product usage, rating, cash flow indicators, credit limit/risk information, and relationship depth.

The tool should support two channels of action:

Portfolio manager advisory usage
The portfolio manager sees which product to offer, why, and how to position it.
Digital campaign support
The tool prepares product recommendation outputs that can later be used for SMS, push notification, and pop-up campaign targeting. The final SMS/PN/pop-up copywriting will be handled separately, but the tool must provide the recommendation logic and target customer groups.
2. Input Database

The current workbook is Odev.xlsx (same with Odev.csv, we can use one of them), with one sheet named Odev.

The expected core columns are:

SIRA
KAZANIM_TURU
RATING
KITLE
NA_ADET
KREDI_LIMIT
KREDI_RISK
KRİTER SAYISI
DB CEK
FB CEK
POS
DK AKTİF
DIŞ TİCARET AKTİF
GELEN PARA
GİDEN PARA
KANALDAN KREDİ
KK HARCAMA
MAAŞ
OFÖ
SGK
VADELİ
PAKET
E-DEFTER

The product columns are binary indicators where 1 means the customer currently uses that product and 0 means the customer does not use it.

The tool must be flexible enough to handle future files where columns may have slight naming differences, Turkish characters, uppercase/lowercase differences, or missing optional columns.

IMPORTANT CUSTOMER ID INTERPRETATION

In the Ödev.xlsx database, Column A named `SIRA` must be treated as the unique customer identifier for this project.

Each row represents one individual customer record. Therefore, all behavioral analysis, product usage interpretation, cross-sell opportunity detection, and Next Best Product recommendations must be generated at the customer level.

The tool must never treat `SIRA` as a meaningless Excel row number only. It should be handled as `CUSTOMER_ID` internally.

Required implementation logic:

1. Rename or map `SIRA` internally as `CUSTOMER_ID`.
2. Preserve this customer ID in every table, dashboard, recommendation output, export file, and individual customer advisor screen.
3. Generate one recommendation set per customer ID.
4. Use each customer’s product indicators, segment, rating, NA_ADET, KREDI_LIMIT, KREDI_RISK, and KRİTER SAYISI to infer that specific customer’s behavior.
5. Do not aggregate customers before producing customer-level recommendations.
6. Aggregated dashboards may be created later, but the primary analytical unit must always remain the individual customer.
7. If duplicate `SIRA` values exist, flag them as a data quality issue because each `SIRA` is expected to identify one customer.
8. If `SIRA` is missing for any row, flag the row as invalid or requiring review.

One row = one customer.
Column A / SIRA = customer ID.
Customer behavior inference = customer-level analysis.
Recommendation output = one Top 3 recommendation list per customer ID.


3. Data Dictionary and Business Meaning

Implement the following business meanings inside the tool’s help panel, documentation, and rule engine.

NA_ADET

This shows the number of cash flow products used by the customer. A higher value is positive because it means more money flows through the bank. Products like salary payments and POS are examples of cash flow products that increase the customer’s value to the bank.

RATING

This is the bank’s internal customer classification. It may appear as A1-A10 or O1-O10. If the rating starts with O, the customer belongs to a higher segment in terms of business size, but this does not necessarily mean the customer is lower risk.

Important business guardrails:

Customers above A4 or O4 should generally not be offered new credit products.
Customers at or above A6 or O6 are risky/alarming and should be treated carefully.
The tool must parse ratings robustly and flag unusual ratings such as A11, A12, O13, O14, numeric placeholders, blanks, or invalid values.
KREDI_LIMIT

The maximum credit amount the customer can use from the bank if they choose to.

KREDI_RISK

The amount of credit already used by the customer. In banking language, every loan exposure is treated as risk.

LIMIT_BOSLUGU

Create a derived field:

LIMIT_BOSLUGU = KREDI_LIMIT - KREDI_RISK

This shows the remaining available credit room.

KRİTER SAYISI

This shows how many products the customer uses under the Privileges Club / Ayrıcalıklar Kulübü structure. There are 15 products in the current logic. If the customer uses 4 or more, they can be considered a Privileges Club customer.

The project’s main model should use KRİTER SAYISI as an important depth indicator.

4. Product Meanings

Use the following product definitions.

1. DB CEK

Other bank cheque.

2. FB CEK

Our bank’s cheque.

3. POS

A very important binding product. Once the bank acquires the customer’s POS, the probability of losing the customer decreases significantly. POS is strategically valuable.

4. DK AKTİF

Digital Bridge active. This indicates digital readiness. Customers using Digital Bridge may be suitable for digital products such as channel credit or e-ledger.

5. DIŞ TİCARET AKTİF

Foreign trade active. This indicates the customer performs trade activity. Such customers may be suitable for credit card usage because they may use the bank’s card in business transactions.

6. GELEN PARA

Incoming money transfer activity. Usually one of the easiest products/behaviors to activate.

7. GİDEN PARA

Outgoing money transfer activity. Similar to incoming money. These are generally EFT/FAST-like transaction behaviors.

8. KANALDAN KREDİ

Credit taken from a digital channel/mobile application. This is a strong digital activity indicator. These customers may be good candidates for deeper cross-sell, especially credit card, POS, and salary products if risk rules allow.

9. KK HARCAMA

Credit card spending. A customer with an account but no credit card may be a shallow or price-sensitive customer. If the customer has incoming/outgoing money but no credit card, credit card should often be one of the first cross-sell recommendations, subject to rating/risk logic.

10. MAAŞ

Salary product. This is one of the most important products. If the customer already has POS but no salary product, salary should be strongly recommended because the customer already has some relationship depth with the bank.

11. OFÖ

Automatic bill payment. If the customer has credit card spending but no automatic bill payment, OFÖ should be recommended.

12. SGK

Social security payment activity. Similar to automatic payment behavior for firms.

13. VADELİ

Time deposit. Indicates the customer holds money in term deposit. Can be cross-sold with credit card, incoming money, outgoing money, or relationship-deepening products.

14. PAKET

Rahat Paket / package product. This is a fee/commission package that may look beneficial to the customer and can also generate revenue for the bank. Customers with incoming/outgoing money but no package should be considered good targets.

15. E-DEFTER

E-ledger. Indicates digital accounting behavior. Customers using Digital Bridge or digital channel credit may be suitable targets for this product.

5. Initial Data Quality Observations to Handle

The current database appears to have these important characteristics. The tool must validate these automatically on every upload:

There are 922 customer rows in the current file.
There are two main segments: YENİ_BASE and İNAKTİF.
KRİTER SAYISI appears to match the sum of the 15 binary product columns in the inspected file. The tool must still validate this on future uploads.
Many KREDI_LIMIT, KREDI_RISK, and RATING values appear as 27 or blank-like placeholders. Do not treat these as real values without confirmation. Flag them as suspicious/missing.
Some ratings appear outside the expected range, such as A11, A12, O13, O14, and numeric values. These must be flagged.
In the current sample, MAAŞ, E-DEFTER, and FB CEK appear to have zero active customers. This must not be interpreted as “bad products”; it may mean the current dataset does not include activated examples.
The tool must not build a supervised machine learning model at MVP stage because there is no clear conversion/response target variable. Start with a transparent rule-based scoring engine, then add feedback tracking and machine learning later.
6. Recommendation Philosophy

The first production version must be an explainable rule-based recommendation engine.

The system must not simply say “Recommend POS.” It must produce:

Recommended Product
Priority Rank
Score
Confidence Level
Reasoning
Business Rationale
Risk/Eligibility Notes
Suggested Portfolio Manager Talking Point
Suggested Digital Channel
Required Follow-Up Action

The tool must recommend the top 3 products whenever possible. If fewer than 3 valid products exist, it must explain why.

Never recommend a product the customer already has.

7. Core Recommendation Rules

Implement a modular rule engine. Rules should be configurable through a rules_config.yaml or rules_config.json file so business users can adjust weights later without editing code.

7.1 POS Rules

POS is a strategic high-priority product.

Recommend POS strongly if:

KRİTER SAYISI >= 4 AND POS = 0

Also recommend POS if:

Customer has GELEN PARA = 1 or GİDEN PARA = 1
AND POS = 0
AND relationship depth is moderate/high

Increase POS priority if:

NA_ADET >= 2
OR PAKET = 1
OR KK HARCAMA = 1
OR customer is in a segment where POS adoption is meaningful
7.2 MAAŞ Rules

MAAŞ is strategically important.

Recommend MAAŞ strongly if:

KRİTER SAYISI >= 4 AND MAAŞ = 0

Also recommend MAAŞ if:

POS = 1 AND MAAŞ = 0

Reasoning: POS indicates an existing deeper relationship, making salary product cross-sell more realistic.

7.3 KK HARCAMA Rules

Recommend KK HARCAMA if:

GELEN PARA = 1
AND GİDEN PARA = 1
AND KK HARCAMA = 0

Also recommend it if:

KANALDAN KREDİ = 1
AND KK HARCAMA = 0

Also recommend it if:

DIŞ TİCARET AKTİF = 1
AND KK HARCAMA = 0

Do not recommend credit-card-related products aggressively if rating/risk flags indicate the customer is not eligible or risky.

7.4 OFÖ Rules

Recommend OFÖ if:

KK HARCAMA = 1
AND OFÖ = 0

Also consider OFÖ if:

GELEN PARA = 1
OR GİDEN PARA = 1
7.5 PAKET Rules

Recommend PAKET if:

GELEN PARA = 1
AND GİDEN PARA = 1
AND PAKET = 0

Increase score if:

KRİTER SAYISI >= 2
OR NA_ADET >= 2
7.6 E-DEFTER Rules

Recommend E-DEFTER if:

DK AKTİF = 1
AND E-DEFTER = 0

Also recommend if:

KANALDAN KREDİ = 1
AND E-DEFTER = 0

Reasoning: both indicate digital readiness.

7.7 KANALDAN KREDİ Rules

Recommend KANALDAN KREDİ only if credit eligibility is acceptable.

Potential rule:

DK AKTİF = 1
AND KANALDAN KREDİ = 0
AND rating is eligible
AND LIMIT_BOSLUGU > 0

Hard block or heavily penalize if:

Rating is worse than A4/O4 for credit product offering
OR rating is A6/O6 or worse
OR credit limit/risk data is missing or suspicious
7.8 SGK Rules

Recommend SGK if:

MAAŞ = 1 OR POS = 1 OR GELEN PARA = 1 OR GİDEN PARA = 1
AND SGK = 0

This should usually be a secondary recommendation unless stronger products are available.

7.9 VADELİ Rules

Recommend VADELİ if:

GELEN PARA = 1 OR GİDEN PARA = 1 OR KK HARCAMA = 1
AND VADELİ = 0

Add future improvement: if balance/deposit amount becomes available, use it to improve recommendation accuracy.

7.10 DB CEK / FB CEK Rules

Because cheque product usage is extremely low in the current dataset, treat these as low-confidence products unless business users define clear rules later.

8. Scoring Framework

Build a score for every missing product.

Suggested scoring structure:

Final Score =
Business Priority Score
+ Customer Fit Score
+ Relationship Depth Score
+ Segment Fit Score
+ Ease of Sale Score
+ Strategic Value Score
- Risk Penalty
- Missing Data Penalty

Each score must be visible in the explanation panel.

Suggested default product priority weights:

POS: 100
MAAŞ: 95
KK HARCAMA: 85
PAKET: 75
OFÖ: 70
E-DEFTER: 70
KANALDAN KREDİ: 65
SGK: 60
VADELİ: 55
DB CEK: 40
FB CEK: 40
DIŞ TİCARET AKTİF: 35

The tool must allow the business team to change these weights later.

9. Risk and Eligibility Guardrails

Implement a rating parser.

The parser must extract:

rating_letter = A or O
rating_number = numeric part
is_valid_rating
is_credit_eligible
is_risk_alert
rating_warning_message

Rules:

If rating is missing, numeric-only, 27, 22, or invalid:
    Flag as "Rating requires review."

If rating number > 4:
    Do not recommend new credit products unless business admin overrides.

If rating number >= 6:
    Add risk alert and reduce all aggressive cross-sell scores.

If rating starts with O:
    Treat as upper segment, but still apply numeric risk logic.

The UI must clearly separate:

Product Fit
Risk Eligibility
Data Quality Warning
10. Required GUI Structure

Use a professional Python desktop GUI stack suitable for .exe packaging. Preferred options:

PySide6 / Qt for a polished enterprise desktop application.
Alternative: CustomTkinter if development speed is prioritized.

Avoid a fragile web-server-based tool unless the bank explicitly accepts it.

The GUI must contain the following pages.

10.1 Home Dashboard

Show:

Total customers
Number of YENİ_BASE customers
Number of İNAKTİF customers
Average criteria count
Customers with KRİTER SAYISI >= 4
Customers missing POS
Customers missing MAAŞ
Customers eligible for top-priority cross-sell
Data quality warnings

Visuals:

Segment distribution chart
Product adoption bar chart
Criteria count distribution
Top opportunity products
Risk/rating distribution
10.2 Data Upload Page

Features:

Drag-and-drop CSV/XLSX upload
Column mapping preview
Encoding support for Turkish characters
Delimiter detection for CSV
Sheet selector for XLSX
Validation progress bar
Error/warning summary

The tool must support:

.csv
.xlsx
.xlsm if possible
10.3 Data Quality Page

Show:

Missing values by column
Invalid ratings
Suspicious placeholder values such as 27
Non-binary product values
Criteria count mismatches
Duplicate SIRA values
Rows with impossible credit calculations
Rows with KREDI_RISK > KREDI_LIMIT
Rows missing segment
Rows missing rating

The page must allow export of a data quality report.

10.4 Batch Recommendation Page

For all uploaded customers, display a table with:

SIRA
KITLE
RATING
NA_ADET
KREDI_LIMIT
KREDI_RISK
LIMIT_BOSLUGU
KRİTER SAYISI
Top 1 Product
Top 1 Score
Top 1 Reason
Top 2 Product
Top 2 Score
Top 3 Product
Top 3 Score
Risk Warning
Data Quality Warning
Suggested Action

Features:

Search
Filter by segment
Filter by rating
Filter by recommended product
Filter by risk level
Filter by criteria count
Sort by opportunity score
Export to Excel/CSV
10.5 Individual Customer Advisor Page

This is the most important screen for portfolio managers.

The user can either select a customer from uploaded data or manually enter customer details.

Inputs:

Segment
Rating
NA_ADET
KREDI_LIMIT
KREDI_RISK
Current product usage checkboxes
Manual notes

Outputs:

Top 3 recommended products
Score cards
Clear explanation
Cross-sell reasoning
Risk/eligibility warning
Suggested talking point
Suggested next action

Example output format:

1. POS — Score: 92 / High Confidence
Reason: Customer has 4 criteria but no POS. POS is a strategic binding product and increases relationship depth.

2. MAAŞ — Score: 88 / High Confidence
Reason: Customer has high relationship depth but no salary product. Salary can deepen cash flow relationship.

3. PAKET — Score: 76 / Medium Confidence
Reason: Customer uses incoming and outgoing money but does not have a package product.
10.6 Product Opportunity Dashboard

Show product-level opportunity pools:

How many customers can be targeted for POS?
How many can be targeted for MAAŞ?
How many can be targeted for KK HARCAMA?
How many can be targeted for PAKET?
How many can be targeted for OFÖ?

Include segment breakdown.

10.7 Rule Configuration Page

Admin-only or advanced-user page.

Allow editing:

Product priority weights
Risk penalties
Rule thresholds
Minimum confidence score
Top-N recommendation count
Whether to include/exclude risky ratings

All rule changes must be saved in a config file.

10.8 Export Center

Allow exports:

Full recommendation table
Top product campaign list
Product-specific target lists
Data quality report
Portfolio manager action list
Customer-level explanation report

Export formats:

.xlsx
.csv
.pdf if feasible
10.9 Help / Methodology Page

Explain:

What each column means
What each product means
How recommendations are calculated
How rating rules work
How to interpret score/confidence
How to upload files
How to export outputs

This page must be written in simple language for bank employees.

11. Must-Have Improvements and Enhancements

The tool must include the following improvements beyond a basic recommendation table.

11.1 Explainability Engine

Every recommendation must answer:

Why this product?
Why now?
Which customer signals support it?
Are there any blockers?
What should the portfolio manager say?
11.2 Confidence Level

Add:

High Confidence
Medium Confidence
Low Confidence
Requires Review

Confidence should decrease when data quality is poor or when the recommendation is based on weak signals.

11.3 Risk-Aware Recommendations

Never show risky products without a warning. Credit-related recommendations must obey rating and limit/risk guardrails.

11.4 Manual What-If Simulator

Portfolio managers should be able to change inputs and instantly see how recommendations change.

Example:

What if customer starts using POS?
What becomes the next recommended product?
11.5 Feedback Loop

Add a future-ready feedback system:

Recommended product
Manager accepted/rejected recommendation
Customer contacted/not contacted
Customer accepted/rejected offer
Conversion date
Reason for rejection
Manager note

This data will later enable a real machine learning propensity model.

11.6 Action Tracking

Allow portfolio managers to mark:

Call planned
Called
Meeting planned
Visited
Offer sent
Customer accepted
Customer rejected
Follow-up needed
11.7 Campaign Targeting Support

Allow users to generate target lists by product:

POS target list
MAAŞ target list
KK HARCAMA target list
PAKET target list
OFÖ target list
11.8 Segment-Specific Insights

Show whether YENİ_BASE and İNAKTİF customers behave differently.

For example:

Product adoption by segment
Average criteria count by segment
Best product opportunity by segment
Risk distribution by segment
11.9 Data Quality Auto-Repair Suggestions

The tool should not silently fix everything. It should suggest repairs:

"Rating value 27 appears to be a placeholder. Please review."
"KREDI_RISK is greater than KREDI_LIMIT."
"MAAŞ has zero active values in this file. Check whether column is populated correctly."
11.10 Modern Visual Design

The GUI must feel polished, not like a raw spreadsheet.

Design requirements:

Clean dashboard cards
Soft colors
Professional banking style
Clear icons
Product score cards
Readable tables
Filters
Dark/light mode if feasible
No clutter
12. Technical Architecture

Use this modular structure:

customer_nbp_tool/
│
├── app/
│   ├── main.py
│   ├── ui/
│   │   ├── home_dashboard.py
│   │   ├── upload_page.py
│   │   ├── data_quality_page.py
│   │   ├── batch_recommendation_page.py
│   │   ├── customer_advisor_page.py
│   │   ├── rule_config_page.py
│   │   ├── export_center.py
│   │   └── help_page.py
│   │
│   ├── core/
│   │   ├── data_loader.py
│   │   ├── column_mapper.py
│   │   ├── data_cleaner.py
│   │   ├── data_validator.py
│   │   ├── rating_parser.py
│   │   ├── feature_engineering.py
│   │   ├── rule_engine.py
│   │   ├── scoring_engine.py
│   │   ├── explainability_engine.py
│   │   ├── segment_analyzer.py
│   │   ├── export_service.py
│   │   └── logger.py
│   │
│   ├── config/
│   │   ├── product_rules.yaml
│   │   ├── scoring_weights.yaml
│   │   └── app_settings.yaml
│   │
│   ├── assets/
│   │   ├── icons/
│   │   ├── logo/
│   │   └── styles/
│   │
│   └── tests/
│       ├── test_rating_parser.py
│       ├── test_data_validation.py
│       ├── test_rule_engine.py
│       └── test_recommendations.py
│
├── sample_data/
├── output/
├── logs/
├── README.md
├── requirements.txt
└── build_exe.py
13. Roadmap Phases
Phase 0 — Business Alignment

Deliverables:

Final product list
Final data dictionary
Final recommendation logic draft
Risk/eligibility rules confirmed by business
Definition of valid/invalid ratings
Decision on how to treat placeholder values such as 27

Acceptance criteria:

All columns are documented.
Business owners approve recommendation logic.
Risk rules are explicitly written.
Phase 1 — Data Profiling and Validation

Build:

File upload reader
Column standardizer
Data quality engine
Validation report
Derived fields such as LIMIT_BOSLUGU
Criteria count checker
Rating parser

Acceptance criteria:

The tool can read Odev.xlsx successfully.
The tool identifies both segments.
The tool validates product columns.
The tool flags invalid ratings and suspicious placeholders.
Phase 2 — MVP Rule-Based Recommendation Engine

Build:

Product candidate generation
Hard eligibility filters
Scoring engine
Top 3 product ranking
Explanation engine
Confidence level

Acceptance criteria:

Every customer receives 1-3 valid product recommendations.
Already active products are never recommended.
Risky credit recommendations are blocked or flagged.
Each recommendation has a clear explanation.
Phase 3 — GUI MVP

Build:

Home dashboard
Upload page
Batch recommendation table
Individual customer advisor page
Basic export

Acceptance criteria:

A portfolio manager can upload a file, view recommendations, select one customer, and export results.
The interface is understandable without technical knowledge.
Phase 4 — Advanced Analytics and Visualization

Build:

Segment analysis
Product adoption charts
Opportunity pools
Criteria count distribution
Rating/risk distribution
Product co-occurrence analysis

Acceptance criteria:

Business users can see where the biggest cross-sell opportunities are.
Users can filter by segment, product, rating, and score.
Phase 5 — Configuration and Admin Controls

Build:

Rule configuration page
Editable scoring weights
Export/import of config files
Admin override options

Acceptance criteria:

Business users can adjust scoring logic without changing Python code.
Config changes are logged.
Phase 6 — Packaging and Deployment

Build:

.exe package
Shared folder structure
Sample input template
User guide
Error logging
Version number

Suggested shared folder structure:

Shared_Folder/
│
├── Customer_NBP_Tool/
│   ├── app/
│   ├── input_templates/
│   ├── sample_data/
│   ├── outputs/
│   ├── logs/
│   ├── documentation/
│   └── Customer_NBP_Tool.exe

Acceptance criteria:

The .exe works on a standard bank employee computer.
The tool runs offline.
No customer data is sent outside the local/company environment.
Phase 7 — UAT / Pilot with Portfolio Managers

Test with real users.

Collect feedback on:

Recommendation accuracy
Ease of use
Screen clarity
Export usefulness
Missing product rules
Wrong recommendations
Needed filters

Acceptance criteria:

At least 5-10 portfolio managers test the tool.
Feedback is documented.
Critical usability issues are fixed.
Phase 8 — Feedback-Based Learning

Add outcome tracking:

Recommendation shown
Manager action
Customer response
Conversion result
Time to conversion
Reason for rejection

This creates the future dataset for ML.

Phase 9 — Future Machine Learning Layer

Only after enough outcome data exists, consider:

Propensity scoring
Association rule mining
Uplift modeling
Segment-specific product prediction
Next Best Action optimization

The ML model must remain explainable and must not replace risk/compliance rules.

14. Final Success Criteria

The project is successful only if the final tool can:

1. Upload CSV/XLSX customer data.
2. Validate and clean the data.
3. Detect customer segment and rating issues.
4. Calculate derived fields such as LIMIT_BOSLUGU.
5. Analyze product usage.
6. Recommend top 3 missing products.
7. Explain every recommendation.
8. Show risk and data quality warnings.
9. Provide portfolio-manager-friendly talking points.
10. Display dashboards and charts.
11. Support manual customer input and what-if analysis.
12. Export recommendation lists.
13. Be packaged as a .exe.
14. Run offline in the bank environment.
15. Be configurable and maintainable.
15. Immediate Next Development Step

Start by building a prototype with these minimum features:

1. Load Odev.xlsx.
2. Standardize column names.
3. Validate product columns.
4. Parse ratings.
5. Calculate LIMIT_BOSLUGU.
6. Generate top 3 rule-based recommendations.
7. Produce an explanation for each recommendation.
8. Display results in a simple but clean GUI table.
9. Export the recommendation output to Excel.

After this prototype works correctly, expand into the full polished GUI, charts, configuration page, .exe packaging, and UAT workflow.MASTER ROADMAP PROMPT
Customer Behavior & Next Best Product Advisor Tool for Portfolio Managers

You are a senior product manager, banking analytics consultant, data scientist, and Python desktop application architect. Your task is to design and build a professional desktop tool for bank portfolio managers. The tool will analyze customer behavior data, recommend the most suitable cross-sell products, explain the reasoning behind each recommendation, and help portfolio managers act as guided advisors during customer calls, visits, and meetings.

The final output must be a user-friendly, highly aesthetic, offline desktop GUI application that can be packaged as a .exe file and distributed to bank employees. It must allow users to upload customer datasets in CSV/XLSX format, manually enter or edit customer inputs, view dashboards and charts, receive ranked Next Best Product recommendations, export outputs, and use the tool as an active advisory assistant.

1. Business Context

The customer base comes from DOB acquisition flows and consists of two main segments:

YENİ_BASE
Customers newly acquired by the bank.
İNAKTİF
Customers who previously started DOB onboarding but left before completing the Banking Business Agreement process, then later returned, restarted the mobile onboarding flow, signed the agreement, and became customers.

The tool must analyze whether these two segments show different product usage behaviors and, if meaningful differences exist, use segment-specific recommendation logic.

The main business objective is to create a Next Best Product / Next Best Action system. The tool should recommend which banking product should be offered next to each customer based on their current product usage, rating, cash flow indicators, credit limit/risk information, and relationship depth.

The tool should support two channels of action:

Portfolio manager advisory usage
The portfolio manager sees which product to offer, why, and how to position it.
Digital campaign support
The tool prepares product recommendation outputs that can later be used for SMS, push notification, and pop-up campaign targeting. The final SMS/PN/pop-up copywriting will be handled separately, but the tool must provide the recommendation logic and target customer groups.
2. Input Database

The current workbook is Odev.xlsx, with one sheet named Odev.

The expected core columns are:

SIRA
KAZANIM_TURU
RATING
KITLE
NA_ADET
KREDI_LIMIT
KREDI_RISK
KRİTER SAYISI
DB CEK
FB CEK
POS
DK AKTİF
DIŞ TİCARET AKTİF
GELEN PARA
GİDEN PARA
KANALDAN KREDİ
KK HARCAMA
MAAŞ
OFÖ
SGK
VADELİ
PAKET
E-DEFTER

The product columns are binary indicators where 1 means the customer currently uses that product and 0 means the customer does not use it.

The tool must be flexible enough to handle future files where columns may have slight naming differences, Turkish characters, uppercase/lowercase differences, or missing optional columns.

3. Data Dictionary and Business Meaning

Implement the following business meanings inside the tool’s help panel, documentation, and rule engine.

NA_ADET

This shows the number of cash flow products used by the customer. A higher value is positive because it means more money flows through the bank. Products like salary payments and POS are examples of cash flow products that increase the customer’s value to the bank.

RATING

This is the bank’s internal customer classification. It may appear as A1-A10 or O1-O10. If the rating starts with O, the customer belongs to a higher segment in terms of business size, but this does not necessarily mean the customer is lower risk.

Important business guardrails:

Customers above A4 or O4 should generally not be offered new credit products.
Customers at or above A6 or O6 are risky/alarming and should be treated carefully.
The tool must parse ratings robustly and flag unusual ratings such as A11, A12, O13, O14, numeric placeholders, blanks, or invalid values.
KREDI_LIMIT

The maximum credit amount the customer can use from the bank if they choose to.

KREDI_RISK

The amount of credit already used by the customer. In banking language, every loan exposure is treated as risk.

LIMIT_BOSLUGU

Create a derived field:

LIMIT_BOSLUGU = KREDI_LIMIT - KREDI_RISK

This shows the remaining available credit room.

KRİTER SAYISI

This shows how many products the customer uses under the Privileges Club / Ayrıcalıklar Kulübü structure. There are 15 products in the current logic. If the customer uses 4 or more, they can be considered a Privileges Club customer.

The project’s main model should use KRİTER SAYISI as an important depth indicator.

4. Product Meanings

Use the following product definitions.

1. DB CEK

Other bank cheque.

2. FB CEK

Our bank’s cheque.

3. POS

A very important binding product. Once the bank acquires the customer’s POS, the probability of losing the customer decreases significantly. POS is strategically valuable.

4. DK AKTİF

Digital Bridge active. This indicates digital readiness. Customers using Digital Bridge may be suitable for digital products such as channel credit or e-ledger.

5. DIŞ TİCARET AKTİF

Foreign trade active. This indicates the customer performs trade activity. Such customers may be suitable for credit card usage because they may use the bank’s card in business transactions.

6. GELEN PARA

Incoming money transfer activity. Usually one of the easiest products/behaviors to activate.

7. GİDEN PARA

Outgoing money transfer activity. Similar to incoming money. These are generally EFT/FAST-like transaction behaviors.

8. KANALDAN KREDİ

Credit taken from a digital channel/mobile application. This is a strong digital activity indicator. These customers may be good candidates for deeper cross-sell, especially credit card, POS, and salary products if risk rules allow.

9. KK HARCAMA

Credit card spending. A customer with an account but no credit card may be a shallow or price-sensitive customer. If the customer has incoming/outgoing money but no credit card, credit card should often be one of the first cross-sell recommendations, subject to rating/risk logic.

10. MAAŞ

Salary product. This is one of the most important products. If the customer already has POS but no salary product, salary should be strongly recommended because the customer already has some relationship depth with the bank.

11. OFÖ

Automatic bill payment. If the customer has credit card spending but no automatic bill payment, OFÖ should be recommended.

12. SGK

Social security payment activity. Similar to automatic payment behavior for firms.

13. VADELİ

Time deposit. Indicates the customer holds money in term deposit. Can be cross-sold with credit card, incoming money, outgoing money, or relationship-deepening products.

14. PAKET

Rahat Paket / package product. This is a fee/commission package that may look beneficial to the customer and can also generate revenue for the bank. Customers with incoming/outgoing money but no package should be considered good targets.

15. E-DEFTER

E-ledger. Indicates digital accounting behavior. Customers using Digital Bridge or digital channel credit may be suitable targets for this product.

5. Initial Data Quality Observations to Handle

The current database appears to have these important characteristics. The tool must validate these automatically on every upload:

There are 922 customer rows in the current file.
There are two main segments: YENİ_BASE and İNAKTİF.
KRİTER SAYISI appears to match the sum of the 15 binary product columns in the inspected file. The tool must still validate this on future uploads.
Many KREDI_LIMIT, KREDI_RISK, and RATING values appear as 27 or blank-like placeholders. Do not treat these as real values without confirmation. Flag them as suspicious/missing.
Some ratings appear outside the expected range, such as A11, A12, O13, O14, and numeric values. These must be flagged.
In the current sample, MAAŞ, E-DEFTER, and FB CEK appear to have zero active customers. This must not be interpreted as “bad products”; it may mean the current dataset does not include activated examples.
The tool must not build a supervised machine learning model at MVP stage because there is no clear conversion/response target variable. Start with a transparent rule-based scoring engine, then add feedback tracking and machine learning later.
6. Recommendation Philosophy

The first production version must be an explainable rule-based recommendation engine.

The system must not simply say “Recommend POS.” It must produce:

Recommended Product
Priority Rank
Score
Confidence Level
Reasoning
Business Rationale
Risk/Eligibility Notes
Suggested Portfolio Manager Talking Point
Suggested Digital Channel
Required Follow-Up Action

The tool must recommend the top 3 products whenever possible. If fewer than 3 valid products exist, it must explain why.

Never recommend a product the customer already has.

7. Core Recommendation Rules

Implement a modular rule engine. Rules should be configurable through a rules_config.yaml or rules_config.json file so business users can adjust weights later without editing code.

7.1 POS Rules

POS is a strategic high-priority product.

Recommend POS strongly if:

KRİTER SAYISI >= 4 AND POS = 0

Also recommend POS if:

Customer has GELEN PARA = 1 or GİDEN PARA = 1
AND POS = 0
AND relationship depth is moderate/high

Increase POS priority if:

NA_ADET >= 2
OR PAKET = 1
OR KK HARCAMA = 1
OR customer is in a segment where POS adoption is meaningful
7.2 MAAŞ Rules

MAAŞ is strategically important.

Recommend MAAŞ strongly if:

KRİTER SAYISI >= 4 AND MAAŞ = 0

Also recommend MAAŞ if:

POS = 1 AND MAAŞ = 0

Reasoning: POS indicates an existing deeper relationship, making salary product cross-sell more realistic.

7.3 KK HARCAMA Rules

Recommend KK HARCAMA if:

GELEN PARA = 1
AND GİDEN PARA = 1
AND KK HARCAMA = 0

Also recommend it if:

KANALDAN KREDİ = 1
AND KK HARCAMA = 0

Also recommend it if:

DIŞ TİCARET AKTİF = 1
AND KK HARCAMA = 0

Do not recommend credit-card-related products aggressively if rating/risk flags indicate the customer is not eligible or risky.

7.4 OFÖ Rules

Recommend OFÖ if:

KK HARCAMA = 1
AND OFÖ = 0

Also consider OFÖ if:

GELEN PARA = 1
OR GİDEN PARA = 1
7.5 PAKET Rules

Recommend PAKET if:

GELEN PARA = 1
AND GİDEN PARA = 1
AND PAKET = 0

Increase score if:

KRİTER SAYISI >= 2
OR NA_ADET >= 2
7.6 E-DEFTER Rules

Recommend E-DEFTER if:

DK AKTİF = 1
AND E-DEFTER = 0

Also recommend if:

KANALDAN KREDİ = 1
AND E-DEFTER = 0

Reasoning: both indicate digital readiness.

7.7 KANALDAN KREDİ Rules

Recommend KANALDAN KREDİ only if credit eligibility is acceptable.

Potential rule:

DK AKTİF = 1
AND KANALDAN KREDİ = 0
AND rating is eligible
AND LIMIT_BOSLUGU > 0

Hard block or heavily penalize if:

Rating is worse than A4/O4 for credit product offering
OR rating is A6/O6 or worse
OR credit limit/risk data is missing or suspicious
7.8 SGK Rules

Recommend SGK if:

MAAŞ = 1 OR POS = 1 OR GELEN PARA = 1 OR GİDEN PARA = 1
AND SGK = 0

This should usually be a secondary recommendation unless stronger products are available.

7.9 VADELİ Rules

Recommend VADELİ if:

GELEN PARA = 1 OR GİDEN PARA = 1 OR KK HARCAMA = 1
AND VADELİ = 0

Add future improvement: if balance/deposit amount becomes available, use it to improve recommendation accuracy.

7.10 DB CEK / FB CEK Rules

Because cheque product usage is extremely low in the current dataset, treat these as low-confidence products unless business users define clear rules later.

8. Scoring Framework

Build a score for every missing product.

Suggested scoring structure:

Final Score =
Business Priority Score
+ Customer Fit Score
+ Relationship Depth Score
+ Segment Fit Score
+ Ease of Sale Score
+ Strategic Value Score
- Risk Penalty
- Missing Data Penalty

Each score must be visible in the explanation panel.

Suggested default product priority weights:

POS: 100
MAAŞ: 95
KK HARCAMA: 85
PAKET: 75
OFÖ: 70
E-DEFTER: 70
KANALDAN KREDİ: 65
SGK: 60
VADELİ: 55
DB CEK: 40
FB CEK: 40
DIŞ TİCARET AKTİF: 35

The tool must allow the business team to change these weights later.

9. Risk and Eligibility Guardrails

Implement a rating parser.

The parser must extract:

rating_letter = A or O
rating_number = numeric part
is_valid_rating
is_credit_eligible
is_risk_alert
rating_warning_message

Rules:

If rating is missing, numeric-only, 27, 22, or invalid:
    Flag as "Rating requires review."

If rating number > 4:
    Do not recommend new credit products unless business admin overrides.

If rating number >= 6:
    Add risk alert and reduce all aggressive cross-sell scores.

If rating starts with O:
    Treat as upper segment, but still apply numeric risk logic.

The UI must clearly separate:

Product Fit
Risk Eligibility
Data Quality Warning
10. Required GUI Structure

Use a professional Python desktop GUI stack suitable for .exe packaging. Preferred options:

PySide6 / Qt for a polished enterprise desktop application.
Alternative: CustomTkinter if development speed is prioritized.

Avoid a fragile web-server-based tool unless the bank explicitly accepts it.

The GUI must contain the following pages.

10.1 Home Dashboard

Show:

Total customers
Number of YENİ_BASE customers
Number of İNAKTİF customers
Average criteria count
Customers with KRİTER SAYISI >= 4
Customers missing POS
Customers missing MAAŞ
Customers eligible for top-priority cross-sell
Data quality warnings

Visuals:

Segment distribution chart
Product adoption bar chart
Criteria count distribution
Top opportunity products
Risk/rating distribution
10.2 Data Upload Page

Features:

Drag-and-drop CSV/XLSX upload
Column mapping preview
Encoding support for Turkish characters
Delimiter detection for CSV
Sheet selector for XLSX
Validation progress bar
Error/warning summary

The tool must support:

.csv
.xlsx
.xlsm if possible
10.3 Data Quality Page

Show:

Missing values by column
Invalid ratings
Suspicious placeholder values such as 27
Non-binary product values
Criteria count mismatches
Duplicate SIRA values
Rows with impossible credit calculations
Rows with KREDI_RISK > KREDI_LIMIT
Rows missing segment
Rows missing rating

The page must allow export of a data quality report.

10.4 Batch Recommendation Page

For all uploaded customers, display a table with:

SIRA
KITLE
RATING
NA_ADET
KREDI_LIMIT
KREDI_RISK
LIMIT_BOSLUGU
KRİTER SAYISI
Top 1 Product
Top 1 Score
Top 1 Reason
Top 2 Product
Top 2 Score
Top 3 Product
Top 3 Score
Risk Warning
Data Quality Warning
Suggested Action

Features:

Search
Filter by segment
Filter by rating
Filter by recommended product
Filter by risk level
Filter by criteria count
Sort by opportunity score
Export to Excel/CSV
10.5 Individual Customer Advisor Page

This is the most important screen for portfolio managers.

The user can either select a customer from uploaded data or manually enter customer details.

Inputs:

Segment
Rating
NA_ADET
KREDI_LIMIT
KREDI_RISK
Current product usage checkboxes
Manual notes

Outputs:

Top 3 recommended products
Score cards
Clear explanation
Cross-sell reasoning
Risk/eligibility warning
Suggested talking point
Suggested next action

Example output format:

1. POS — Score: 92 / High Confidence
Reason: Customer has 4 criteria but no POS. POS is a strategic binding product and increases relationship depth.

2. MAAŞ — Score: 88 / High Confidence
Reason: Customer has high relationship depth but no salary product. Salary can deepen cash flow relationship.

3. PAKET — Score: 76 / Medium Confidence
Reason: Customer uses incoming and outgoing money but does not have a package product.
10.6 Product Opportunity Dashboard

Show product-level opportunity pools:

How many customers can be targeted for POS?
How many can be targeted for MAAŞ?
How many can be targeted for KK HARCAMA?
How many can be targeted for PAKET?
How many can be targeted for OFÖ?

Include segment breakdown.

10.7 Rule Configuration Page

Admin-only or advanced-user page.

Allow editing:

Product priority weights
Risk penalties
Rule thresholds
Minimum confidence score
Top-N recommendation count
Whether to include/exclude risky ratings

All rule changes must be saved in a config file.

10.8 Export Center

Allow exports:

Full recommendation table
Top product campaign list
Product-specific target lists
Data quality report
Portfolio manager action list
Customer-level explanation report

Export formats:

.xlsx
.csv
.pdf if feasible
10.9 Help / Methodology Page

Explain:

What each column means
What each product means
How recommendations are calculated
How rating rules work
How to interpret score/confidence
How to upload files
How to export outputs

This page must be written in simple language for bank employees.

11. Must-Have Improvements and Enhancements

The tool must include the following improvements beyond a basic recommendation table.

11.1 Explainability Engine

Every recommendation must answer:

Why this product?
Why now?
Which customer signals support it?
Are there any blockers?
What should the portfolio manager say?
11.2 Confidence Level

Add:

High Confidence
Medium Confidence
Low Confidence
Requires Review

Confidence should decrease when data quality is poor or when the recommendation is based on weak signals.

11.3 Risk-Aware Recommendations

Never show risky products without a warning. Credit-related recommendations must obey rating and limit/risk guardrails.

11.4 Manual What-If Simulator

Portfolio managers should be able to change inputs and instantly see how recommendations change.

Example:

What if customer starts using POS?
What becomes the next recommended product?
11.5 Feedback Loop

Add a future-ready feedback system:

Recommended product
Manager accepted/rejected recommendation
Customer contacted/not contacted
Customer accepted/rejected offer
Conversion date
Reason for rejection
Manager note

This data will later enable a real machine learning propensity model.

11.6 Action Tracking

Allow portfolio managers to mark:

Call planned
Called
Meeting planned
Visited
Offer sent
Customer accepted
Customer rejected
Follow-up needed
11.7 Campaign Targeting Support

Allow users to generate target lists by product:

POS target list
MAAŞ target list
KK HARCAMA target list
PAKET target list
OFÖ target list
11.8 Segment-Specific Insights

Show whether YENİ_BASE and İNAKTİF customers behave differently.

For example:

Product adoption by segment
Average criteria count by segment
Best product opportunity by segment
Risk distribution by segment
11.9 Data Quality Auto-Repair Suggestions

The tool should not silently fix everything. It should suggest repairs:

"Rating value 27 appears to be a placeholder. Please review."
"KREDI_RISK is greater than KREDI_LIMIT."
"MAAŞ has zero active values in this file. Check whether column is populated correctly."
11.10 Modern Visual Design

The GUI must feel polished, not like a raw spreadsheet.

Design requirements:

Clean dashboard cards
Soft colors
Professional banking style
Clear icons
Product score cards
Readable tables
Filters
Dark/light mode if feasible
No clutter
12. Technical Architecture

Use this modular structure:

customer_nbp_tool/
│
├── app/
│   ├── main.py
│   ├── ui/
│   │   ├── home_dashboard.py
│   │   ├── upload_page.py
│   │   ├── data_quality_page.py
│   │   ├── batch_recommendation_page.py
│   │   ├── customer_advisor_page.py
│   │   ├── rule_config_page.py
│   │   ├── export_center.py
│   │   └── help_page.py
│   │
│   ├── core/
│   │   ├── data_loader.py
│   │   ├── column_mapper.py
│   │   ├── data_cleaner.py
│   │   ├── data_validator.py
│   │   ├── rating_parser.py
│   │   ├── feature_engineering.py
│   │   ├── rule_engine.py
│   │   ├── scoring_engine.py
│   │   ├── explainability_engine.py
│   │   ├── segment_analyzer.py
│   │   ├── export_service.py
│   │   └── logger.py
│   │
│   ├── config/
│   │   ├── product_rules.yaml
│   │   ├── scoring_weights.yaml
│   │   └── app_settings.yaml
│   │
│   ├── assets/
│   │   ├── icons/
│   │   ├── logo/
│   │   └── styles/
│   │
│   └── tests/
│       ├── test_rating_parser.py
│       ├── test_data_validation.py
│       ├── test_rule_engine.py
│       └── test_recommendations.py
│
├── sample_data/
├── output/
├── logs/
├── README.md
├── requirements.txt
└── build_exe.py
13. Roadmap Phases
Phase 0 — Business Alignment

Deliverables:

Final product list
Final data dictionary
Final recommendation logic draft
Risk/eligibility rules confirmed by business
Definition of valid/invalid ratings
Decision on how to treat placeholder values such as 27

Acceptance criteria:

All columns are documented.
Business owners approve recommendation logic.
Risk rules are explicitly written.
Phase 1 — Data Profiling and Validation

Build:

File upload reader
Column standardizer
Data quality engine
Validation report
Derived fields such as LIMIT_BOSLUGU
Criteria count checker
Rating parser

Acceptance criteria:

The tool can read Odev.xlsx successfully.
The tool identifies both segments.
The tool validates product columns.
The tool flags invalid ratings and suspicious placeholders.
Phase 2 — MVP Rule-Based Recommendation Engine

Build:

Product candidate generation
Hard eligibility filters
Scoring engine
Top 3 product ranking
Explanation engine
Confidence level

Acceptance criteria:

Every customer receives 1-3 valid product recommendations.
Already active products are never recommended.
Risky credit recommendations are blocked or flagged.
Each recommendation has a clear explanation.
Phase 3 — GUI MVP

Build:

Home dashboard
Upload page
Batch recommendation table
Individual customer advisor page
Basic export

Acceptance criteria:

A portfolio manager can upload a file, view recommendations, select one customer, and export results.
The interface is understandable without technical knowledge.
Phase 4 — Advanced Analytics and Visualization

Build:

Segment analysis
Product adoption charts
Opportunity pools
Criteria count distribution
Rating/risk distribution
Product co-occurrence analysis

Acceptance criteria:

Business users can see where the biggest cross-sell opportunities are.
Users can filter by segment, product, rating, and score.
Phase 5 — Configuration and Admin Controls

Build:

Rule configuration page
Editable scoring weights
Export/import of config files
Admin override options

Acceptance criteria:

Business users can adjust scoring logic without changing Python code.
Config changes are logged.
Phase 6 — Packaging and Deployment

Build:

.exe package
Shared folder structure
Sample input template
User guide
Error logging
Version number

Suggested shared folder structure:

Shared_Folder/
│
├── Customer_NBP_Tool/
│   ├── app/
│   ├── input_templates/
│   ├── sample_data/
│   ├── outputs/
│   ├── logs/
│   ├── documentation/
│   └── Customer_NBP_Tool.exe

Acceptance criteria:

The .exe works on a standard bank employee computer.
The tool runs offline.
No customer data is sent outside the local/company environment.
Phase 7 — UAT / Pilot with Portfolio Managers

Test with real users.

Collect feedback on:

Recommendation accuracy
Ease of use
Screen clarity
Export usefulness
Missing product rules
Wrong recommendations
Needed filters

Acceptance criteria:

At least 5-10 portfolio managers test the tool.
Feedback is documented.
Critical usability issues are fixed.
Phase 8 — Feedback-Based Learning

Add outcome tracking:

Recommendation shown
Manager action
Customer response
Conversion result
Time to conversion
Reason for rejection

This creates the future dataset for ML.

Phase 9 — Future Machine Learning Layer

Only after enough outcome data exists, consider:

Propensity scoring
Association rule mining
Uplift modeling
Segment-specific product prediction
Next Best Action optimization

The ML model must remain explainable and must not replace risk/compliance rules.

14. Final Success Criteria

The project is successful only if the final tool can:

1. Upload CSV/XLSX customer data.
2. Validate and clean the data.
3. Detect customer segment and rating issues.
4. Calculate derived fields such as LIMIT_BOSLUGU.
5. Analyze product usage.
6. Recommend top 3 missing products.
7. Explain every recommendation.
8. Show risk and data quality warnings.
9. Provide portfolio-manager-friendly talking points.
10. Display dashboards and charts.
11. Support manual customer input and what-if analysis.
12. Export recommendation lists.
13. Be packaged as a .exe.
14. Run offline in the bank environment.
15. Be configurable and maintainable.
15. Immediate Next Development Step

Start by building a prototype with these minimum features:

1. Load Odev.xlsx.
2. Standardize column names.
3. Validate product columns.
4. Parse ratings.
5. Calculate LIMIT_BOSLUGU.
6. Generate top 3 rule-based recommendations.
7. Produce an explanation for each recommendation.
8. Display results in a simple but clean GUI table.
9. Export the recommendation output to Excel.

After this prototype works correctly, expand into the full polished GUI, charts, configuration page, .exe packaging, and UAT workflow.