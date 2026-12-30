# Metric definitions and analytical decisions

**Source classification:** entirely synthetic portfolio case study. All rates describe the generated dataset, not real suppliers. Historical scope is purchase-order lines promised from 1 January to 31 December 2025, with receipts observed through 28 February 2026. Currency is GBP excluding VAT.

## Grain and time

The analytical fact has one row per `line_id`. A purchase order can have multiple lines and a line can have multiple receipts. Receipts are aggregated to the line before joining supplier/product attributes. Counting joined receipt rows would inflate order counts and bias delivery rates towards lines with more receipts.

The monthly cohort is the **promised delivery month**, not receipt month. A late December delivery received in January still belongs to December's performance cohort. Receipts after the observation cutoff are not counted. The complete observation window does not mean every order was completed: open quantities remain visible and fail the relevant full-delivery measure.

| Metric | Definition | Denominator / interpretation |
|---|---|---|
| PO lines | Count of unique `line_id` | Lines, not distinct purchase orders |
| First receipt on time | Any positive receipt on or before promised date | Eligible PO lines; a small partial receipt can pass |
| In full by cutoff | Total received quantity ≥ ordered quantity by cutoff | Eligible PO lines; can pass even when late |
| OTIF | Received quantity by promised date ≥ ordered quantity | Eligible PO lines; delivery completeness and timing together |
| Quality-adjusted OTIF | Accepted quantity by promised date ≥ ordered quantity | Eligible PO lines; rejected units do not count |
| Rejection rate | Rejected units / received units | Unit-weighted; not mean of supplier percentages |
| Accepted units | Received units − rejected units | Units accepted following inspection |
| Open units | max(ordered − received, 0) | Unreceived units; excludes replacement needs due to rejects |
| Lead time | Calendar days from order date to completion receipt | Only fully received lines; incomplete lines are null |
| Mean lead time | Mean of non-null line lead times | Completed lines only; show completed sample size |
| Lead-time variability | Population standard deviation of completed-line lead times | Descriptive variability, not a confidence interval |
| Purchase cost | Received quantity × PO unit price | Assumes payment for all received units, no supplier refunds |
| Landed cost | Purchase cost + freight + inspection | Excludes VAT, duties, inventory carrying and late-delivery losses |
| Defect handling cost | Rejected units × £2 | Explicit model assumption, not measured accounting data |
| Total modelled historical cost | Landed cost + defect handling cost | Rejected units' purchase cost is already included; do not add it twice |
| Effective cost per accepted unit | Total modelled historical cost / accepted units | Useful within the same SKU; different product mixes make supplier-wide rankings misleading |

Rates with a zero denominator are blank/undefined, not zero. Display percentages with one decimal place, but retain full precision in calculations. Aggregate rates from their total numerators and denominators; do not average percentages across suppliers or months.

## Why first receipt on time and OTIF are both shown

Suppose 100 units are due on 10 January. A supplier sends 20 on 9 January and 80 on 15 January. First receipt on time passes; in-full by cutoff passes; OTIF fails. If all 100 arrive on 9 January but 5 are rejected, OTIF passes while quality-adjusted OTIF fails. These distinctions prevent a supplier from looking reliable merely because a small partial delivery arrived early.

The generated dataset has no replacement over-deliveries. As a result, any rejected unit can make the strict quality-adjusted OTIF flag fail. Its low line-level rate is not the product defect percentage; interpret it alongside unit-weighted rejection rate.

## Supplier comparisons

Supplier-wide delivery and rejection measures are descriptive and can be affected by product mix. Compare the same product/category and period before drawing purchasing conclusions. Do not treat the cheapest supplier-wide average unit cost as the cheapest source for a particular SKU. The purchasing scenario uses eligible same-SKU quotes instead.

The project deliberately avoids a single weighted supplier score: arbitrary weights can hide serious weaknesses. Read delivery, quality, cost, sample size and dependency together. Any threshold used for display is an illustrative planning target, not an external industry benchmark.

## Concentration

Assess dependency per SKU as well as across total spend. A small supplier can still be the sole approved source for a critical item. Purchasing scenarios restrict a supplier to at most 70% of expected accepted units per multi-source SKU; single-source products are explicit exceptions requiring qualification of an alternative. The cap is an assumed planning policy, not a proven optimal risk threshold.

## Scenario cost and service

Historical spend and scenario cost are different measures. Scenario cost uses quoted unit price, freight and the assumed £2 rejection handling cost. Inspection cost is excluded from the scenario and remains included in historical landed cost. Do not compare scenario savings directly with historical recorded spend.

For rejection rate `r`, expected accepted yield is `1-r`. Scenario cost per expected accepted unit is:

`(quoted price + freight per ordered unit + £2 × r) / (1-r)`.

For 100 expected accepted units and a 5% rejection rate, order `100 / 0.95 = 105.263` planning units. Fractional allocations must be rounded to pack sizes/MOQs and revalidated before a real purchase order is placed.

The service exposure proxy is expected accepted units × `(1 − historical line OTIF rate)`. It uses a **line-level** rate as an assumption for future unit exposure; it is not measured late units, a prediction interval or a guaranteed service outcome. Capacity and supplier eligibility are model inputs. Supplier performance may change when volume changes. Quoted prices are assumed valid at the scenario volume; no discounts, FX shocks or expedite costs are modeled.

## What this project cannot establish

It cannot prove real-world savings, causal effects, supplier intentions, contract enforceability, future reliability or optimal stockholding. Synthetic patterns are generated by design. In a real deployment, validate receipt/inspection timestamps, terms, credits, delivery tolerances, working-day calendars, capacity, minimum orders, freight breaks and order quantities with procurement and operations before acting.
