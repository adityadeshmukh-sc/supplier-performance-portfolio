# Better supplier reliability carries a measurable cost premium

**Supplier Performance and Purchasing Optimisation**  
Prepared as a portfolio case study for Aditya Deshmukh  
Northstar Homeware — fictional UK distributor  
**Wholly synthetic data and modeled outcomes; no realised business benefits are claimed.**

## Executive summary

- Validate a targeted purchasing pilot before adopting the full allocation change. The modeled annual plan costs **£20.3k more (+0.80%)** while reducing a late-delivery exposure proxy by **13.0%**. This is a cost–service trade-off, not a demonstrated saving.
- Physical delivery performance is weak in the simulated baseline: **60.3% OTIF** across 1,200 purchase-order lines. First-receipt-on-time is 76.9%, illustrating how partial deliveries can make a less demanding metric look better.
- **Three same-SKU transfers**—stoneware mugs, drawer organisers and cereal bowls—have slightly lower modeled cost as well as a lower service-risk proxy. Start commercial validation there; higher-cost changes need a credible business case for avoiding disruption.
- **Two products are single-sourced**, and seven proposed transfers reach the alternative supplier's capacity limit. Improving supplier mix requires capacity confirmation and qualification work, not just changing a dashboard.

## The purchasing decision

The fictional purchasing manager must decide whether to move volume from lower-price suppliers to more reliable alternatives. A supplier-wide price ranking would be misleading because the suppliers sell different product mixes. This study compares eligible suppliers for the same SKU and preserves expected accepted demand while checking annual supplier–SKU capacity and concentration.

The historical cohort contains orders promised during January–December 2025, observed through 28 February 2026. It includes 8 suppliers, 24 SKUs, 1,200 PO lines and 1,431 receipts. All data and supplier names were generated for this case study.

## Delivery reliability needs a complete-order measure

| Historical measure | Result | Interpretation |
|---|---:|---|
| PO lines | 1,200 | Each line counted once despite multiple receipts |
| First receipt on time | 76.9% | At least some goods arrived by the promise date |
| In full by observation cutoff | 93.3% | The full physical quantity eventually arrived |
| OTIF | 60.3% | The entire physical quantity arrived by the promise date |
| Rejection rate | 3.38% | Rejected units / all received units |
| Open units | 3,977 | Still unreceived at the cutoff |
| Total modeled historical cost | £2.52m | Received-unit purchase, freight, inspection and assumed defect handling |

A line can receive a small quantity on time and the balance late. It passes first-receipt-on-time and eventual in-full, but fails OTIF. Procurement should therefore use OTIF as its primary physical service measure and investigate split receipts through the audit table.

The strict quality-adjusted OTIF rate is **5.7%**. This does **not** mean that 94.3% of products are faulty. The measure requires every ordered unit to be accepted by the due date. The generator does not create replacement over-deliveries, so even one rejected unit causes a line to fail. Interpret the strict measure alongside the unit-weighted 3.38% rejection rate; a real business would need to agree tolerance and replacement rules.

Mean completion lead time is 30.8 calendar days, with a population standard deviation of 11.3 days, calculated only on completed lines. These pooled values combine deliberately different supplier profiles; review suppliers individually before selecting lead-time assumptions.

## Alternatives offer better service, but compare equivalent products

| Supplier | PO lines | OTIF | Rejection rate | Mean completion lead time |
|---|---:|---:|---:|---:|
| Aster Imports | 229 | 49.3% | 4.29% | 37.1 days |
| Oakbridge Ceramics | 71 | 84.5% | 0.88% | 14.1 days |
| Harbour Storage | 227 | 55.9% | 4.29% | 36.6 days |
| Westfield Home | 73 | 82.2% | 0.86% | 14.4 days |
| Loom & Linen | 194 | 54.1% | 4.16% | 36.0 days |
| Nordweave Textiles | 106 | 79.2% | 0.89% | 14.8 days |
| Meridian Lighting | 234 | 50.9% | 4.35% | 37.1 days |
| Beacon Electrical | 66 | 84.8% | 0.87% | 14.5 days |

The generated data intentionally contains lower-price, less-reliable suppliers and higher-price, more-reliable alternatives. These patterns demonstrate the method; they are not evidence about a real market or country. Supplier rates remain descriptive and may vary with product mix and sample size. Before real allocation changes, verify performance at SKU level and test whether reliability is sustained at higher volume.

Do not rank these suppliers using their overall cost per accepted unit. A lighting supplier's average unit cost is not directly comparable with a ceramics supplier's. The scenario instead uses supplier–SKU quotes, freight and acceptable yield.

## The full scenario exchanges £20.3k for lower modeled service exposure

The proposal moves up to 20 percentage points of each eligible SKU's expected accepted demand toward its higher-OTIF supplier. The transfer is limited by available supplier–SKU capacity and a 70% maximum supplier share on multi-source products. This is a transparent rule-based comparison, not a globally optimal allocation.

| Annual planning measure | Baseline | Proposed | Change |
|---|---:|---:|---:|
| Planning cost | £2,545,885 | £2,566,196 | +£20,311 (+0.80%) |
| Expected accepted units | 229,065 | 229,065 | Preserved per SKU |
| Ordered planning units | 237,100 | 235,693 | −1,407, due to improved assumed yield |
| Late-risk exposure proxy | 90,555 | 78,781 | −11,774 (−13.0%) |

The proxy equals expected accepted units multiplied by one minus the supplier's historical **line OTIF** rate. It is not a count of observed late units and should not be presented as a forecast with proven accuracy. Supplier-level history is assumed to remain stable across eligible products and increased volume.

Scenario planning cost includes quoted purchase price, unit freight and £2 rejection handling per expected rejected unit. It excludes inspection, carrying cost, tariffs, lost sales and financing. The baseline and proposal use the same cost basis. Historical recorded cost is different because it uses actual received quantities, PO prices and inspection costs; comparing the proposal directly with £2.52m historical cost would be invalid.

All proposed allocations preserve expected accepted demand per SKU and satisfy modeled capacity, eligibility, nonnegative allocation and multi-source concentration checks. The two single-source products are explicit concentration exceptions. Fractional planning quantities still need MOQ/carton rounding, delivery scheduling and commercial confirmation before execution.

## Prioritise the changes with the strongest unit economics

| Candidate transfer | Modeled annual cost change | Reduction in proxy exposure | Interpretation |
|---|---:|---:|---|
| Stoneware mug: Aster → Oakbridge | −£69.53 | 529.8 | Small cost benefit; alternative capacity limits transfer |
| Drawer organiser: Harbour → Westfield | −£14.89 | 486.3 | Small cost benefit; validate quote and quality assumptions |
| Cereal bowl: Aster → Oakbridge | −£13.27 | 682.0 | Small cost benefit; suitable commercial-validation candidate |
| Floor lamp: Meridian → Beacon | +£3,667.58 | 683.7 | Requires about £5.36 value per avoided proxy unit |
| Duvet cover: Loom → Nordweave | +£1,884.09 | 303.7 | Requires about £6.20 value per avoided proxy unit |

The first three changes together show only about £98 of modeled savings. Their value as pilot candidates is the combination of service improvement and no modeled cost penalty, not a material savings claim. The benefits are sensitive to even small quote or freight changes.

A selective pilot will not resolve concentration across the whole portfolio. Some baseline allocations exceed the proposed 70% policy cap; check each selected product and retain an explicit transition plan for the remainder. Partial implementation controls in the workbook can therefore show concentration breaches even though the full proposal passes.

## The business case depends on disruption costs

The full plan's break-even value is **£1.73 per avoided late-risk proxy unit**: £20,310.66 divided by 11,773.76. This is a decision threshold, not an estimated real disruption cost.

| Assumed value per avoided proxy unit | Modeled benefit less purchasing premium |
|---|---:|
| £0 | −£20,311 |
| £1 | −£8,537 |
| £2 | +£3,237 |
| £5 | +£38,558 |
| £10 | +£97,427 |

At an assumed £2, the proposal has only a £3.2k modeled net benefit. Validate expediting, downtime, lost sales and customer-service costs before deciding whether such a value is defensible; also check for double counting. The sensitivity table is a hypothetical valuation exercise, not a claim of cash savings.

## Dependency and capacity require separate action

Tea pot (P006) is solely sourced from Aster Imports; LED lantern (P024) is solely sourced from Meridian Lighting. They represent £109.3k and £90.6k of historical purchase cost respectively. Both are classified Standard in this synthetic product master; do not incorrectly label them critical products. Qualification of a second source is the appropriate next investigation, subject to specification and commercial approval.

Across the dataset, 14 of 24 products have more than 70% of purchase spend with one supplier. This historical **spend** measure is distinct from the scenario's expected-accepted-unit cap. Seven transfers reach alternative supplier capacity, so the purchasing team should confirm that extra volume is deliverable before changing allocations.

## Proposed implementation sequence

These are suggested actions for the fictional case, not assignments to real people or commitments already made.

**Days 1–30: validate the decision inputs.** Procurement and operations would reconcile promise dates, receipt records, rejections and credits; confirm the three low-premium candidates' specifications, prices, freight, capacity and minimum orders; and agree an acceptable service metric. Finance would test whether the disruption-cost assumptions represent real incremental cost.

**Days 31–60: run a controlled pilot.** Move a limited, commercially valid quantity on the selected products, preserve supply coverage, and record actual accepted units, on-time completion and total incremental cost. Track capacity utilisation and concentration separately. Begin specification/qualification checks for the two sole-source products.

**Days 61–90: decide whether to expand.** Compare pilot results with an agreed baseline and equivalent products. Expand only if realised service and cost support the case; retain or revise the allocation if quoted terms or capacity fail. Revisit the higher-premium transfers individually rather than approving the whole basket automatically.

## Evidence, reproducibility and limitations

The source is the project-generated CSV dataset, seed 42, with a receipt cutoff of 28 February 2026. `scripts/build_data.py` recreates the data, SQL outputs and scenario. `sql/01_metrics.sql` defines the line metrics, and `sql/02_business_questions.sql` provides decision queries. `outputs/summary.json`, the supplier scorecard and scenario CSVs contain the values used here. `outputs/validation.json` records historical and scenario reconciliation checks; `tests/test_data.py` contains edge-case tests.

All results are simulated. The generator's supplier profiles, eligibility and capacity were constructed to illustrate the decision. The model excludes commercial complexities including MOQ, pack sizes, discounts, refunds, FX, inventory policy and supply-chain network effects. No statistical confidence interval or causal effect has been estimated. The report supports a transparent portfolio demonstration and a proposed analytical workflow, not an actual sourcing instruction.
