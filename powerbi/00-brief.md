# 0. Brief

**Business pain.** An HR team sees one in six employees leave (237 of 1,470) but cannot tell where it happens, why, or who is likely to go next, so retention money is spread across everyone.

**Questions, one per page.** How many people leave? Where? Why? Who is unusual, and what do the scores show? Who is likely to leave next?

**KPIs** (formulas in `03-measures.dax`, expected values in `06-checks.md`):

| KPI | Measure |
|---|---|
| Employees | `Headcount` |
| Leavers | `Leavers` |
| Attrition rate | `Attrition Rate %` (leavers / headcount) |
| Overtime against no overtime | `Overtime Attrition Rate %`, `No Overtime Attrition Rate %` |
| Pay gap between stayers and leavers | `Income Gap Stayers vs Leavers` |
| Share of leavers in the first two years | `Early Tenure Leavers %` |
| Current employees with three or more risk flags | `High-Risk Active Employees` |

**Data.** The IBM HR Analytics sheet: 1,470 employees, one snapshot, no dates, no exit reasons. So there is no time trend and the drivers are correlations, not causes (README, Limits).

**Audience.** An HR business partner who needs a monthly list of people to talk to.
