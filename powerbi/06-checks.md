# 6. Checks: the numbers each page must show

**Not run in Power BI Desktop.** These numbers come from `analysis/baseline.py`, which computes them straight from the source columns
(1,470 employees), and again by joining the model tables in `output/` (`analysis/pipeline.py`); the two agree. The DAX measures have not
been run in an engine: the first Refresh in Desktop must show the same values. If a visual differs, a measure or a relationship is wrong.

## README claims against the source

45 of 45 claims reproduce. The source is the IBM HR Analytics Employee Attrition sheet (1,470 rows, the 35 original columns, no empty cells,
`EmployeeNumber` unique); its path is in `HR_SOURCE` or the gitignored `data/input/source_path.txt`, not in the repo. Department there is written Research & Development,
Human Resources and Sales; the model shows R&D, Human Resources and Sales. Every claim reproduces.

| Claim | README says | Source gives | Result |
|---|---|---|---|
| Employees | 1470 | 1470 | same |
| Leavers | 237 | 237 | same |
| Attrition rate % (16.1 in the README, 16.12 in the report) | 16.12 | 16.12 | same |
| Sales attrition rate % | 20.6 | 20.6 | same |
| Sales leavers | 92 | 92 | same |
| R&D leavers | 133 | 133 | same |
| R&D attrition rate % | 13.8 | 13.8 | same |
| R&D share of staff % (README: 65%) | 65.4 | 65.4 | same |
| Human Resources leavers | 12 | 12 | same |
| Human Resources attrition rate % | 19.0 | 19.0 | same |
| Sales Representative attrition rate % | 39.8 | 39.8 | same |
| Overtime attrition rate % | 30.5 | 30.5 | same |
| No-overtime attrition rate % | 10.4 | 10.4 | same |
| Overtime share of staff % (README: 28%) | 28.3 | 28.3 | same |
| Overtime share of leavers % (README: 54%) | 53.59 | 53.59 | same |
| First two years attrition % | 29.8 | 29.8 | same |
| First two years: share of all leavers % (README: 43%) | 43.04 | 43.04 | same |
| Attrition after more than 10 years % (the 11+ band) | 8.1 | 8.1 | same |
| Job level 1 attrition rate % | 26.3 | 26.3 | same |
| Job level 2 attrition rate % | 9.7 | 9.7 | same |
| Overtime and level 1: attrition % (README: 52.6% of 156) | 52.6 | 52.6 | same |
| Overtime and level 1: employees | 156 | 156 | same |
| Income gap, stayers minus leavers (README: 2,046) | 2046 | 2046 | same |
| Employees with environment satisfaction 1 (README: the smallest flag group is 284 people) | 284 | 284 | same |
| Employees with 3 or more flags (explained.md: 454) | 454 | 454 | same |
| Of them who left % (README: 35%) | 35.0 | 35.0 | same |
| Current employees with 3 or more flags (README: 295) | 295 | 295 | same |
| Attrition with no flags % (README: 4.6%) | 4.6 | 4.6 | same |
| Attrition with 3 flags % (README: 24%) | 24.0 | 24 | same |
| Attrition with 4 flags % (README: 42%) | 42.0 | 42 | same |
| Attrition with 5 flags % (README: 75%) | 75.0 | 75 | same |
| Employees with 6 flags (README: four people) | 4 | 4 | same |
| Income outlier line (README: 16,581) | 16581 | 16581 | same |
| Income outliers (README: 114) | 114 | 114 | same |
| Income outliers' attrition % (README: 4.4%) | 4.4 | 4.4 | same |
| Income outliers all at level 4 or 5 (README) | [4, 5] | [4, 5] | same |
| Tenure outlier line, years (README: 18) | 18 | 18 | same |
| Tenure outliers (README: 104) | 104 | 104 | same |
| Tenure outliers' attrition % (README: 9.6%) | 9.6 | 9.6 | same |
| Single share of leavers % (explained.md: 50.63) | 50.63 | 50.63 | same |
| Human Resources education field attrition % (explained.md: 25.93) | 25.93 | 25.93 | same |
| Job involvement 1 attrition % (explained.md: 33.73) | 33.73 | 33.73 | same |
| Frequent travel attrition % (explained.md: 24.91) | 24.91 | 24.91 | same |
| Income band under 3k attrition % (explained.md: 28.61) | 28.61 | 28.61 | same |
| No stock options: attrition % (actions.png: 24.4) | 24.4 | 24.4 | same |

## Another copy of the data, and why it is not used

The sheet `powerbi-kit/library/hr-attrition/HR_Employee_Data_Excel.xlsx` (a third-party workbook with the same 35 columns plus helper columns) is not identical: its Environment
Satisfaction counts are 264, 269, 419 and 518 (the source used here: 284, 287, 453, 446) and its Job Satisfaction counts, 280, 374, 431 and 385, also differ (here: 289, 280, 442, 459). Run through this baseline it reproduces 39 of
the 45 claims: 294 current employees with 3 or more flags (README 295), 452 with 3 or more (454), 0 flags 4.4% (4.6), 4 flags 43% (42), 5 flags 74% (75) and 264 with environment
satisfaction 1 (284). The six all come from the flag on environment satisfaction; the 39 claims that do not use it, including the headline 237 of 1,470 and 16.1%, reproduce
on both copies. Set `HR_SOURCE` to that file only as a fallback; the pipeline and this script need no other change.

## Headline numbers

| Number | Value |
|---|---|
| Employees | 1,470 |
| Leavers | 237 |
| Active employees | 1,233 |
| Attrition rate | 16.12% |
| At risk now (active, 3 or more flags) | 295 |
| Income gap, stayers minus leavers | 2,045.65 |
| Bridge rows (employee and flag pairs) | 2,686 |

## The six risk flags (one row per flag in the bridge)

| Flag | Employees with it | Left | Attrition rate |
|---|---|---|---|
| Overtime | 416 | 127 | 30.53% |
| Single | 470 | 120 | 25.53% |
| Job level 1 | 543 | 143 | 26.34% |
| No stock options | 631 | 154 | 24.41% |
| Two years or less at the company | 342 | 102 | 29.82% |
| Low environment satisfaction | 284 | 72 | 25.35% |

## Employees by number of flags

| Flags | Employees | Left | Attrition rate |
|---|---|---|---|
| 0 | 285 | 13 | 4.56% |
| 1 | 377 | 25 | 6.63% |
| 2 | 354 | 40 | 11.30% |
| 3 | 267 | 64 | 23.97% |
| 4 | 139 | 58 | 41.73% |
| 5 | 44 | 33 | 75.00% |
| 6 | 4 | 4 | 100.00% |
