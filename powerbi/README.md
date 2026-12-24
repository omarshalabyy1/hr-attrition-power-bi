# Power BI project: hr-attrition.pbip

Written as files by `build_pbip.py`; **never opened in Power BI Desktop**. Open `hr-attrition.pbip`, set the parameter `OutputFolder` (Transform data) to the full path of the repo's `output\` folder with a closing backslash, and press Refresh.

| File | What it is |
|---|---|
| `00-brief.md` | Business pain, questions, KPIs |
| `01-power-query.md` | The query of every table (connect, type, rename only) |
| `02-model.md` | Grain per table, relationships, bridge, what was left out, trade-off |
| `03-measures.dax` | All 27 measures with descriptions |
| `04-pages.md` | Every visual and its fields |
| `06-checks.md` | The numbers each page must show, and the README claims against the source |
| `baseline.json` | Those numbers as data (script-derived from the source, not from DAX) |

Rebuild from the repo root: `python analysis/pipeline.py`, `python analysis/baseline.py --write`, `python powerbi/build_pbip.py`. To change a measure edit `measures.py`; a table or a page, `build_pbip.py`; the data rules, `analysis/pipeline.py`. Theme: `05-theme.json`.

**Desktop must still confirm:** the model loads and refreshes; every measure returns the value in `06-checks.md`; the bridge filters both ways without an ambiguity error; Manager shows as one bar; the five rating roles switch with `USERELATIONSHIP`; every page renders (card titles fit, the scatter of 1,470 points draws, the call list shows the people in `06-checks.md`).
