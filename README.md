# Supplier Performance & Purchasing Optimisation

## Business question

Can a distributor improve supplier reliability by changing its purchasing allocation, and is the improvement worth the additional cost?

This case study examines delivery performance, product quality, acquisition costs and supplier dependency for a fictional UK homeware distributor. The dataset contains 1,200 purchase-order lines, 1,431 receipts, eight suppliers and 24 SKUs. It covers orders promised during 2025, observed through 28 February 2026, with costs in GBP excluding VAT.

**All suppliers, transactions, capacity assumptions and scenario outcomes are synthetic. No employer data or realised commercial savings are represented.**

## Interactive dashboard

[Open the live portfolio](https://adityadeshmukh-sc.github.io/supplier-performance-portfolio/) | [Explore the dashboard](https://adityadeshmukh-sc.github.io/supplier-performance-portfolio/dashboard/index.html)

<!-- Add actual dashboard screenshot at docs/images/supplier-dashboard.png:
![Supplier performance dashboard](docs/images/supplier-dashboard.png)
-->

## Key findings

1. **Delivery reliability:** Physical OTIF (on time, in full) was 60.3%, compared with 76.9% for first-receipt-on-time. A partial delivery can arrive on time without fulfilling the full order by its promised date.

2. **Cost and supply risk:** The proposed purchasing allocation reduced modeled late-delivery risk exposure by 13%, with an additional annual cost of £20,311 (+0.80%). Expected accepted demand was preserved across SKUs within modeled supplier capacity.

3. **Supplier quality:** The unit rejection rate was 3.38%; strict quality-adjusted OTIF was 5.7% because it requires every ordered unit on a line to be accepted by its promised date, not because 94.3% of units were defective.

## Recommendation

Pilot targeted transfers to more reliable suppliers rather than adopting the full allocation immediately. Confirm supplier capacity, commercial terms and actual disruption costs before scaling. Compare eligible suppliers offering the same SKU to avoid misleading cost comparisons across product mixes.

## Methodology

SQL aggregates receipts at purchase-order-line level. Python supports data generation, analysis and scenario modelling. Excel and the interactive dashboard show supplier KPIs, purchasing scenarios and individual order records.

## Deliverables

- [Excel analysis workbook](outputs/Supplier_Performance_Portfolio.xlsx)
- [Management report](outputs/Management_Report.pdf)
- [Python analysis notebook](analysis.ipynb)
- [SQL scripts](sql/)
- [Source datasets](data/)
- [Power BI build guide and measures](powerbi/)
- [Metric definitions](docs/metric_definitions.md)
- [Data dictionary](docs/data_dictionary.md)
- [Validation documentation](docs/VALIDATION.md)
- [Project specification](docs/PROJECT_SPEC.md)

## Limitations

The model assumes historical supplier performance remains stable and uses a rule-based allocation, not a globally optimal solution. Capacity, commercial terms, minimum order quantities and disruption costs require validation before implementation. Late-risk exposure is a planning proxy, not observed late units or achieved savings.

## AI assistance

Built with AI assistance for analysis, coding and dashboard development; automated project checks are documented above, and my own independent checks have not yet been documented.
