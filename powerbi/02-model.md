# 2. Model

**Process and grain (M1).** One business process: the state of each employee in one snapshot. `Employee`: one row per employee (1,470), with the leaver flag, the risk flag count and the numbers. The data has no dates, so there is no event and no second fact. `Employee Risk Flag`: one row per employee and risk flag that applies (a bridge, not a fact).

![Data model: Employee in the middle, dimensions on both sides, the rating scale and the risk flag bridge below; 20 relationships](../docs/model-view.drawio.svg)

The diagram is `docs/model-view.drawio.svg` (editable in app.diagrams.net). `diagramLayout.json` opens Model view in the same arrangement, the fact in the middle, dimensions around it.

## Tables and grain

| Table | Kind | Grain | Rows |
|---|---|---|---|
| `Employee` | Fact | One row per employee in the one snapshot (a snapshot fact: the data has no dates). | 1,470 |
| `Employee Risk Flag` | Bridge | One row per employee and risk flag that applies to them (zero to six rows per employee). | 2,686 |
| `Risk Flag` | Dimension | One row per risk flag (six). | 6 |
| `Department` | Dimension | One row per department (three). | 3 |
| `Job Role` | Dimension | One row per department and job role pair (eleven: nine titles, with Manager in three departments). | 11 |
| `Education Field` | Dimension | One row per field of study (six). | 6 |
| `Education Level` | Dimension | One row per education level (five). | 5 |
| `Marital Status` | Dimension | One row per marital status (three). | 3 |
| `Business Travel` | Dimension | One row per travel frequency (three). | 3 |
| `Gender` | Dimension | One row per gender (two). | 2 |
| `Job Level` | Dimension | One row per job level (five). | 5 |
| `Over Time` | Dimension | One row per answer (two). | 2 |
| `Stock Option Level` | Dimension | One row per stock option level (four). | 4 |
| `Age Band` | Dimension | One row per age band (5). | 5 |
| `Tenure Band` | Dimension | One row per tenure band (4). | 4 |
| `Income Band` | Dimension | One row per monthly income band (4). | 4 |
| `Rating Scale` | Dimension | One row per score on the 1 to 4 scale (four). | 4 |
| `_Measures` | Measures | No rows: holds the measures only. | |

17 data tables and `_Measures` (27 measures, display folders: Headcount, Attrition, Pay, Tenure, Risk, Ratings). Row counts are the ones the pipeline wrote to `numbers.json`.

## Relationships

20 relationships: 16 active and 4 inactive. All many to one. All filter from the one side to the many side except one: `Employee Risk Flag` to `Employee` also filters back (both directions).

| From (many) | To (one) | Cardinality | Direction | Active |
|---|---|---|---|---|
| `Employee`[Job Role Key] | `Job Role`[Job Role Key] | many to one | single, one to many | yes |
| `Job Role`[Department Key] | `Department`[Department Key] | many to one | single, one to many | yes |
| `Employee`[Education Field Key] | `Education Field`[Education Field Key] | many to one | single, one to many | yes |
| `Employee`[Education Level Key] | `Education Level`[Education Level Key] | many to one | single, one to many | yes |
| `Employee`[Marital Status Key] | `Marital Status`[Marital Status Key] | many to one | single, one to many | yes |
| `Employee`[Business Travel Key] | `Business Travel`[Business Travel Key] | many to one | single, one to many | yes |
| `Employee`[Gender Key] | `Gender`[Gender Key] | many to one | single, one to many | yes |
| `Employee`[Job Level Key] | `Job Level`[Job Level Key] | many to one | single, one to many | yes |
| `Employee`[Over Time Key] | `Over Time`[Over Time Key] | many to one | single, one to many | yes |
| `Employee`[Stock Option Level Key] | `Stock Option Level`[Stock Option Level Key] | many to one | single, one to many | yes |
| `Employee`[Age Band Key] | `Age Band`[Age Band Key] | many to one | single, one to many | yes |
| `Employee`[Tenure Band Key] | `Tenure Band`[Tenure Band Key] | many to one | single, one to many | yes |
| `Employee`[Income Band Key] | `Income Band`[Income Band Key] | many to one | single, one to many | yes |
| `Employee`[Environment Satisfaction Key] | `Rating Scale`[Rating Key] | many to one | single, one to many | yes |
| `Employee`[Job Satisfaction Key] | `Rating Scale`[Rating Key] | many to one | single, one to many | no |
| `Employee`[Relationship Satisfaction Key] | `Rating Scale`[Rating Key] | many to one | single, one to many | no |
| `Employee`[Work Life Balance Key] | `Rating Scale`[Rating Key] | many to one | single, one to many | no |
| `Employee`[Job Involvement Key] | `Rating Scale`[Rating Key] | many to one | single, one to many | no |
| `Employee Risk Flag`[Employee Key] | `Employee`[Employee Key] | many to one | both (bridge only) | yes |
| `Employee Risk Flag`[Risk Flag Key] | `Risk Flag`[Risk Flag Key] | many to one | single, one to many | yes |

Filter paths: a filter on a department reaches `Job Role` and from there `Employee`; any other dimension reaches `Employee` directly. A filter on `Risk Flag` reaches `Employee Risk Flag` and, through the both-directions relationship, the employees who carry the flag. No two tables are joined by two active paths: `Department` reaches `Employee` only through `Job Role`, and `Risk Flag` reaches it only through the bridge.

## Hierarchy: Department > Job Role (M4)

Each job role sits in one department except **Manager, which is in all 3 departments** (checked in the source). So `Job Role` is keyed on the department and role pair (11 rows, nine titles) and points to `Department`; `Employee` points to the job role and the department follows. A chart by `Job Role` groups the three Manager rows by their text, so it still shows one Manager bar. A chain of two hops, no more.

## The bridge: Employee Risk Flag (M6)

The many-to-many: an employee carries zero to six of the six risk flags (overtime, single, job level 1, no stock options, two years or less at the company, environment satisfaction 1) and a flag applies to many employees. The bridge has 2,686 rows, one per employee and flag that applies, and is the only way to ask *which flag says the most*. `Risk Flag Count` on `Employee` is the count of those rows (the pipeline stops if they disagree; the sum of the counts is 2,686). The relationship `Employee Risk Flag` to `Employee` filters both ways, so choosing a flag filters the employees; this is the only both-directions relationship and it is on the bridge. Nothing else relates `Risk Flag` to `Employee`, so there is no ambiguous path.

## Rating Scale as a role-playing dimension (M5, applied to scores)

Five 1 to 4 scores (environment satisfaction, job satisfaction, relationship satisfaction, work-life balance, job involvement) share one `Rating Scale` table. `Employee[Environment Satisfaction Key]` is the active relationship; the other four are inactive and the measures `Job Satisfaction Attrition %`, `Relationship Satisfaction Attrition %`, `Work Life Balance Attrition %` and `Job Involvement Attrition %` switch to them with `USERELATIONSHIP`. The words (Low, Medium, High, Very High) come from the data dictionary of the dataset, not from the data; work-life balance uses the same four steps in the same order.

## What the data supports, and what I left out

- **Header and line (M3):** not applicable. One row per employee; there are no orders or lines.
- **Second fact (M2):** none. The data has one process and no date, so no event, no periodic snapshot and no plan. The bridge is not a fact: it has no numbers.
- **Date table (M5):** none. The source has no date (not even a hire date), so a Date table would be invented. Tenure is a number of years and Tenure Band groups it.
- **Unknown member (M8):** not added. The pipeline stops if a key is missing, so no row has an unknown key; an Unknown row would only add an empty entry to every slicer. The source has no empty cell.
- **Small repeating attributes (M7):** Education Field, Education Level, Marital Status, Business Travel, Gender, Job Level, Over Time and Stock Option Level are their own tables with surrogate integer keys, and so are the three derived bands. Job Level and Stock Option Level are whole numbers, so their label column is the number.
- **Derived bands:** Age Band (18-25, 26-35, 36-45, 46-55, 56+), Tenure Band (0-2, 3-5, 6-10, 11+ years) and Income Band (under 3,000, 3,000 to 5,999, 6,000 to 9,999, 10,000+) are tables with the lowest and highest value of each band, both ends included. The edges are the ones the README's calculated columns used; the top tenure band is written 11+ because it starts at 11 years (the old report called it 10+).
- **Department label:** the sheet writes HR; the model shows Human Resources, as the README does. R&D and Sales are unchanged. Education Level uses the data dictionary's labels for the scores 1 to 5: Below College, College, Bachelor, Master, Doctor.
- **Dropped columns:** Employee Count, Over18 and Standard Hours (the same value on every row); Daily Rate, Hourly Rate, Monthly Rate and Performance Rating, Distance From Home, Num Companies Worked, Percent Salary Hike and Training Times Last Year, Total Working Years, Years In Current Role, Years Since Last Promotion and Years With Curr Manager (no measure or visual uses them). Bringing one back is a line in analysis/pipeline.py and one in build_pbip.py.
- **Calculated columns:** none. The seven calculated columns of the old .pbix (three bands, three sort columns, Risk Flags) are now tables and a pipeline column.

## Source and re-running

The model is built from the IBM HR Analytics sheet named in `HR_SOURCE` or in the gitignored `data/input/source_path.txt`; the files are not in the repo. Run with another copy of the data (a Kaggle CSV, or the powerbi-kit library workbook as a fallback) by changing that one setting and running `analysis/pipeline.py`, `analysis/baseline.py --write` and `powerbi/build_pbip.py`: nothing else changes, the row counts, numbers and diagram follow the data. The library copy reproduces 39 of the 45 README claims (see `06-checks.md`).

## Why each table stays (M10)

| Table | Measures that use it | Visuals that use it |
|---|---|---|
| `Employee` | 20 | 3 |
| `Employee Risk Flag` | 0 | 0 |
| `Risk Flag` | 0 | 1 |
| `Department` | 0 | 8 |
| `Job Role` | 0 | 3 |
| `Education Field` | 0 | 1 |
| `Education Level` | 0 | 1 |
| `Marital Status` | 0 | 1 |
| `Business Travel` | 0 | 1 |
| `Gender` | 0 | 6 |
| `Job Level` | 0 | 3 |
| `Over Time` | 2 | 1 |
| `Stock Option Level` | 0 | 1 |
| `Age Band` | 0 | 1 |
| `Tenure Band` | 0 | 1 |
| `Income Band` | 0 | 1 |
| `Rating Scale` | 4 | 3 |
| `_Measures` | holds 27 measures | used by every visual |

A table with 0 and 0 would have to go. `Employee Risk Flag` has no measure and no visual of its own: it is kept because the `Risk Flag` table filters the employees through it (the flag matrix and the flag count both depend on the relationship), a documented relationship (M10).

## Trade-off

The old model had one fact and seven dimensions. This one has 17 tables and 20 relationships, so department and job role are two hops from the fact instead of one, and the flag question needs a bridge with a both-directions relationship. The gain is that every attribute is defined once with a description, the bands and flags are written down, and the flag question can be asked per flag. No speed claim is made: nothing was timed, and the data is small (1,470 rows).

## Tables

### Employee

The employee fact: one row per employee with the keys of every dimension, the leaver flag, the risk flag count and the numbers (age, income, years at the company). Keys and the raw flag are hidden; use the measures.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Employee Key | int64 | yes | Surrogate key of the employee, 1 to 1,470 in the order of the employee number. |
| Employee Number | int64 |  | The employee number as the source gives it (1 to 2,068 with gaps, never repeated). A degenerate dimension: it has no table of its own. |
| Job Role Key | int64 | yes | Key of the Job Role this row belongs to. Hidden: use the Job Role columns instead. |
| Education Field Key | int64 | yes | Key of the Education Field this row belongs to. Hidden: use the Education Field columns instead. |
| Education Level Key | int64 | yes | Key of the Education Level this row belongs to. Hidden: use the Education Level columns instead. |
| Marital Status Key | int64 | yes | Key of the Marital Status this row belongs to. Hidden: use the Marital Status columns instead. |
| Business Travel Key | int64 | yes | Key of the Business Travel this row belongs to. Hidden: use the Business Travel columns instead. |
| Gender Key | int64 | yes | Key of the Gender this row belongs to. Hidden: use the Gender columns instead. |
| Job Level Key | int64 | yes | Key of the Job Level this row belongs to. Hidden: use the Job Level columns instead. |
| Over Time Key | int64 | yes | Key of the Over Time this row belongs to. Hidden: use the Over Time columns instead. |
| Stock Option Level Key | int64 | yes | Key of the Stock Option Level this row belongs to. Hidden: use the Stock Option Level columns instead. |
| Age Band Key | int64 | yes | Key of the Age Band this row belongs to. Hidden: use the Age Band columns instead. |
| Tenure Band Key | int64 | yes | Key of the Tenure Band this row belongs to. Hidden: use the Tenure Band columns instead. |
| Income Band Key | int64 | yes | Key of the Income Band this row belongs to. Hidden: use the Income Band columns instead. |
| Environment Satisfaction Key | int64 | yes | Score 1 to 4 of the employee for environment satisfaction: the key of the Rating Scale row. Active relationship. |
| Job Satisfaction Key | int64 | yes | Score 1 to 4 of the employee for job satisfaction: the key of the Rating Scale row. Inactive relationship, used by a measure with USERELATIONSHIP. Hidden: use Rating Scale. |
| Relationship Satisfaction Key | int64 | yes | Score 1 to 4 of the employee for relationship satisfaction: the key of the Rating Scale row. Inactive relationship, used by a measure with USERELATIONSHIP. Hidden: use Rating Scale. |
| Work Life Balance Key | int64 | yes | Score 1 to 4 of the employee for work life balance: the key of the Rating Scale row. Inactive relationship, used by a measure with USERELATIONSHIP. Hidden: use Rating Scale. |
| Job Involvement Key | int64 | yes | Score 1 to 4 of the employee for job involvement: the key of the Rating Scale row. Inactive relationship, used by a measure with USERELATIONSHIP. Hidden: use Rating Scale. |
| Attrition Flag | int64 | yes | 1 if the employee left (Attrition is Yes in the source), 0 if still here. Summed by the Leavers measure. |
| Risk Flag Count | int64 |  | How many of the six risk flags the employee carries, 0 to 6. It equals the employee's rows in Employee Risk Flag (the pipeline stops if not). |
| Age | int64 |  | Age in years. |
| Monthly Income | int64 |  | Monthly income. The data does not say which currency. |
| Years At Company | int64 |  | Years at the company: the tenure. Tenure Band groups it. |

### Employee Risk Flag

Bridge between Employee and Risk Flag. An employee carries zero to six of the six flags and a flag applies to many employees: a real many-to-many. The only table that filters in both directions.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Employee Key | int64 | yes | Key of the Employee this row belongs to. Hidden: use the Employee columns instead. |
| Risk Flag Key | int64 | yes | Key of the Risk Flag this row belongs to. Hidden: use the Risk Flag columns instead. |

### Risk Flag

The six warning signs behind the early-warning list. An employee with three or more of them is flagged.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Risk Flag Key | int64 | yes | Surrogate key of the risk flag. |
| Risk Flag | string |  | Name of the warning sign, for example Overtime or Single. |
| Risk Flag Rule | string |  | The rule that gives the flag, in words, for example Works overtime. |

### Department

The three departments. A department has several job roles; Job Role points to it.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Department Key | int64 | yes | Surrogate key of the department. |
| Department | string |  | The department: Human Resources, R&D or Sales. |

### Job Role

The job roles, each in its department (Department > Job Role). Employee points to the job role; the department follows from it.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Job Role Key | int64 | yes | Surrogate key of the department and job role pair. |
| Department Key | int64 | yes | Key of the Department this row belongs to. Hidden: use the Department columns instead. |
| Job Role | string |  | The job title, for example Sales Representative. Manager appears in all three departments, so the key is the pair, not the title: a chart by Job Role adds the three Manager rows together. |

### Education Field

The six fields of study.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Education Field Key | int64 | yes | Surrogate key of the education field. |
| Education Field | string |  | Field of study, for example Life Sciences or Medical. |

### Education Level

The five education levels, in order from Below College (1) to Doctor (5), as the dataset's data dictionary names them.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Education Level Key | int64 | yes | Surrogate key of the education level. |
| Education Level | string |  | Highest education: 1 Below College, 2 College, 3 Bachelor, 4 Master, 5 Doctor. |

### Marital Status

The three marital statuses. Single is one of the six risk flags.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Marital Status Key | int64 | yes | Surrogate key of the marital status. |
| Marital Status | string |  | Divorced, Married or Single. |

### Business Travel

How often employees travel for work, from none to frequent.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Business Travel Key | int64 | yes | Surrogate key of the business travel. |
| Business Travel | string |  | How often the employee travels for work: Non-Travel, Travel Rarely or Travel Frequently. |

### Gender

The two genders in the data.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Gender Key | int64 | yes | Surrogate key of the gender. |
| Gender | string |  | Female or Male. |

### Job Level

The five job levels. Level 1 is one of the six risk flags.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Job Level Key | int64 | yes | Surrogate key of the job level. |
| Job Level | int64 |  | Seniority from 1 (entry level) to 5 (most senior). |

### Over Time

Overtime yes or no. Overtime is one of the six risk flags.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Over Time Key | int64 | yes | Surrogate key of the over time. |
| Over Time | string |  | Yes if the employee works overtime, otherwise No. |

### Stock Option Level

The four stock option levels. Level 0, no stock options, is one of the six risk flags.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Stock Option Level Key | int64 | yes | Surrogate key of the stock option level. |
| Stock Option Level | int64 |  | Stock option level from 0 (none) to 3. |

### Age Band

The age bands of an employee, derived in the pipeline: 18-25, 26-35, 36-45, 46-55 and 56+. A table rather than a calculated column so the edges are written down once.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Age Band Key | int64 | yes | Surrogate key of the age band, numbered from the lowest band. Sorts the band label. |
| Age Band | string |  | The age band: 18-25, 26-35, 36-45, 46-55 and 56+. |
| Lower Bound | int64 |  | Lowest value in the band. Both ends are included; the edges are in docs and in analysis/pipeline.py. |
| Upper Bound | int64 |  | Highest value in the band (a large number for the open top band). Both ends are included; the edges are in docs and in analysis/pipeline.py. |

### Tenure Band

The tenure bands of an employee, derived in the pipeline: 0-2, 3-5, 6-10 and 11+ years at the company. A table rather than a calculated column so the edges are written down once.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Tenure Band Key | int64 | yes | Surrogate key of the tenure band, numbered from the lowest band. Sorts the band label. |
| Tenure Band | string |  | The tenure band: 0-2, 3-5, 6-10 and 11+ years at the company. |
| Lower Bound | int64 |  | Lowest value in the band. Both ends are included; the edges are in docs and in analysis/pipeline.py. |
| Upper Bound | int64 |  | Highest value in the band (a large number for the open top band). Both ends are included; the edges are in docs and in analysis/pipeline.py. |

### Income Band

The monthly income bands of an employee, derived in the pipeline: under 3k, 3-6k, 6-10k and 10k+ a month. A table rather than a calculated column so the edges are written down once.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Income Band Key | int64 | yes | Surrogate key of the income band, numbered from the lowest band. Sorts the band label. |
| Income Band | string |  | The monthly income band: under 3k, 3-6k, 6-10k and 10k+ a month. |
| Lower Bound | int64 |  | Lowest value in the band. Both ends are included; the edges are in docs and in analysis/pipeline.py. |
| Upper Bound | int64 |  | Highest value in the band (a large number for the open top band). Both ends are included; the edges are in docs and in analysis/pipeline.py. |

### Rating Scale

One shared 1 to 4 scale used five times by Employee (role-playing): environment satisfaction (active), job satisfaction, relationship satisfaction, work-life balance and job involvement (inactive).

| Column | Type | Hidden | Description |
|---|---|---|---|
| Rating Key | int64 | yes | Surrogate key of the rating, equal to the score 1 to 4. |
| Rating | int64 |  | The score, 1 (lowest) to 4 (highest). |
| Rating Label | string |  | The score with its word: 1 Low, 2 Medium, 3 High, 4 Very High. The words are the data dictionary's for the satisfaction and involvement scores; work-life balance uses the same four steps. |

### _Measures

All measures of the model, in display folders. No data.

| Column | Type | Hidden | Description |
|---|---|---|---|
| Column1 | string | yes | Placeholder column that lets the table exist. Hidden. |
