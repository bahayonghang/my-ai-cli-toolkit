---
status: accepted
---

# 0017. Order dashboards by purpose and keep Ledger Board opt-in

Design Atlas sends almost every dashboard request to `scene:bi`, whose fixed order (KPI, analysis, detail) suits a business review but not an on-call screen or a work queue. We let the **Dashboard Purpose** decide what the first screen leads with, in one on-demand reference, and leave `scene:bi` byte-unchanged as the visual language for business review. When a purpose needs another order, the project's **Design Contract** records it before code.

The look of [unslop-dashboard](https://github.com/yasirnoori/unslop-dashboard) (MIT) enters the catalog as `style:ledger-board`, corrected to pass the existing gates and extended with a dark mode. It is an **Opt-in Style**: a request must name it, or the user must pick it after a comparison. This takes the catalog from 206 to 207 visible entries (208 in total) and narrows the no-new-entry rule of [ADR-0006](0006-information-hierarchy-reference-and-judged-gates.md), which still holds for hierarchy guidance. Making it the dashboard default was rejected because it would change results for existing users. Adding it to automatic scoring was rejected because it would compete with `scene:bi` for the same words.

After a restyle, a read-only script compares the **Value Inventory** of the old and new page and reports differences. It does not fail the delivery. Moving a figure into a chart or replacing a sign with an arrow is legitimate, so a person or agent accounts for each difference. The script stays outside `slop_check.mjs` and its exit codes.

Accepted on 2027-01-02, for implementation after 1.0.0. The [research record](../../.trellis/research/design-atlas-dashboard/prior-art-research.md) holds the evidence and its limits.
