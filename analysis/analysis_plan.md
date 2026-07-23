# Analysis Plan

## Decision supported

Help a reporting lead decide which client-report cycles should receive investigation first and which product views need adoption follow-up.

## EDA and quality checklist

- Validate table keys, row counts, and expected 18-week coverage.
- Inspect refresh latency distribution and late-refresh rate by report.
- Compare source reconciliation and exception count by source system.
- Segment adoption by report product and client tier.
- Rank outliers using an explainable, component-level priority score.
- Check whether a few sources or reports dominate quality exposure.

## Measures

Refresh SLA rate uses a 30-minute late threshold. Reconciliation is source rows reconciled divided by source rows. Adoption is unique viewers divided by the synthetic client-team size. The priority score is a review heuristic; it is not a predictive ML claim.
