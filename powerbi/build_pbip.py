"""Write the Power BI project (hr-attrition.pbip) from output/ (analysis/pipeline.py), powerbi/measures.py and the page layout below.

Run from the repo root, after analysis/pipeline.py and analysis/baseline.py --write:  python powerbi/build_pbip.py
Writes: TMDL semantic model, PBIR report, drawn page backgrounds (Pillow, no browser), the model diagram and the build-pack documents
(01-power-query.md, 02-model.md, 03-measures.dax, 04-pages.md). Power BI Desktop is not needed and is never started.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from measures import M as MEASURES  # noqa: E402
import pbip_lib as L  # noqa: E402
import pil_render as R  # noqa: E402
from diagram import write_diagram, write_layout  # noqa: E402
from pbip_lib import chart, column, container, guid, in_filter, matrix, nav_button, slicer, textbox, write  # noqa: E402

numbers = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
base = json.loads((HERE / "baseline.json").read_text(encoding="utf-8"))
ROWS = numbers["table_rows"]
DATA = ["#2563EB", "#0E1630", "#8DB0FF", "#4A5675", "#1D4FD7", "#C7D7FE"]  # the site theme of omar-brand
colours = {"text": "#0E1630", "muted": "#4A5675", "page": "#F4F6FB", "danger": "#C2410C"}
brand = {"accent": DATA[0], "dark": DATA[1], "soft": "#E3EBFE", "text": colours["text"], "muted": colours["muted"], "page": colours["page"],
         "good": DATA[0], "bad": colours["danger"]}
st = L.Style(brand)
NAME = "hr-attrition"
REP, SEM = HERE / f"{NAME}.Report", HERE / f"{NAME}.SemanticModel"
BASE_THEME, CUSTOM_THEME = "CY26SU09", "HrAttritionTheme.json"
OUTPUT = str((ROOT / "output").resolve()) + "\\"


# ================================================================== semantic model
def col(name, dtype, source=None, hidden=False, fmt=None, m_type=None, summarize="none", **kw):
    c = {"name": name, "dtype": dtype, "hidden": hidden, "fmt": fmt, "summarize": summarize, **kw}
    if source:
        c["source"], c["m_type"] = source, m_type
    return c


def csv_table(name, file, columns, role, grain, desc):
    return {"name": name, "kind": "m", "role": role, "grain": grain, "desc": desc, "columns": columns, "m": L.m_csv(file, columns)}


TEXT, INT = "type text", "Int64.Type"


def key(name, source, desc):
    """A surrogate key: hidden, whole number, never summed."""
    return col(name, "int64", source, True, "0", INT, key=True, desc=desc)


def fk(name, source, target):
    return col(name, "int64", source, True, "0", INT, desc=f"Key of the {target} this row belongs to. Hidden: use the {target} columns instead.")


def num(name, source, desc, fmt="#,0", hidden=False, folder=None):
    return col(name, "int64", source, hidden, fmt, INT, desc=desc, folder=folder)


def dim(name, file, key_col, label_col, label_desc, grain, desc, extra=(), sort_by_key=False, dtype="string"):
    """The usual small dimension: a surrogate key and one label, and optional extra columns."""
    stem = file[len("dim_"):-len(".csv")]
    lab = col(label_col, dtype, stem, False, "0" if dtype == "int64" else None, INT if dtype == "int64" else TEXT, desc=label_desc,
              **({"sort_by": f"{name} Key"} if sort_by_key else {}))
    return csv_table(name, file, [key(f"{name} Key", f"{stem}_key", f"Surrogate key of the {label_col.lower()}.")] + [lab] + list(extra),
                     "Dimension", grain, desc)


RATING_ROLES = [("Environment Satisfaction", True), ("Job Satisfaction", False), ("Relationship Satisfaction", False), ("Work Life Balance", False),
                ("Job Involvement", False)]
BAND_NOTE = "Both ends are included; the edges are in docs and in analysis/pipeline.py."


def band_table(name, file, edges, what):
    stem = file[len("dim_"):-len(".csv")]
    return csv_table(name, file, [
        key(f"{name} Key", f"{stem}_key", f"Surrogate key of the {name.lower()}, numbered from the lowest band. Sorts the band label."),
        col(name, "string", stem, False, None, TEXT, sort_by=f"{name} Key", desc=f"The {what} band: {edges}."),
        col("Lower Bound", "int64", "lower_bound", False, "#,0", INT, desc=f"Lowest value in the band. {BAND_NOTE}"),
        col("Upper Bound", "int64", "upper_bound", False, "#,0", INT, desc=f"Highest value in the band (a large number for the open top band). {BAND_NOTE}")],
        "Dimension", f"One row per {what} band ({ROWS['dim_' + stem]}).",
        f"The {what} bands of an employee, derived in the pipeline: {edges}. A table rather than a calculated column so the edges are written down once.")


EMPLOYEE_COLUMNS = [
    key("Employee Key", "employee_key", "Surrogate key of the employee, 1 to 1,470 in the order of the employee number."),
    col("Employee Number", "int64", "employee_number", False, "0", INT, desc="The employee number as the source gives it (1 to 2,068 with gaps, never repeated). A degenerate dimension: it has no table of its own."),
    fk("Job Role Key", "job_role_key", "Job Role"), fk("Education Field Key", "education_field_key", "Education Field"),
    fk("Education Level Key", "education_level_key", "Education Level"), fk("Marital Status Key", "marital_status_key", "Marital Status"),
    fk("Business Travel Key", "business_travel_key", "Business Travel"), fk("Gender Key", "gender_key", "Gender"), fk("Job Level Key", "job_level_key", "Job Level"),
    fk("Over Time Key", "over_time_key", "Over Time"), fk("Stock Option Level Key", "stock_option_level_key", "Stock Option Level"),
    fk("Age Band Key", "age_band_key", "Age Band"), fk("Tenure Band Key", "tenure_band_key", "Tenure Band"), fk("Income Band Key", "income_band_key", "Income Band"),
] + [col(f"{n} Key", "int64", f"{n.lower().replace(' ', '_')}_key", True, "0", INT,
         desc=f"Score 1 to 4 of the employee for {n.lower()}: the key of the Rating Scale row. " + (
             "Active relationship." if active else "Inactive relationship, used by a measure with USERELATIONSHIP. Hidden: use Rating Scale."))
     for n, active in RATING_ROLES] + [
    col("Attrition Flag", "int64", "attrition_flag", True, "0", INT, desc="1 if the employee left (Attrition is Yes in the source), 0 if still here. Summed by the Leavers measure."),
    col("Risk Flag Count", "int64", "risk_flag_count", False, "0", INT, folder="Risk",
        desc="How many of the six risk flags the employee carries, 0 to 6. It equals the employee's rows in Employee Risk Flag (the pipeline stops if not)."),
    num("Age", "age", "Age in years.", "0"),
    num("Monthly Income", "monthly_income", "Monthly income. The data does not say which currency."),
    num("Years At Company", "years_at_company", "Years at the company: the tenure. Tenure Band groups it.", "0"),
]
EMPLOYEE_COLUMNS = [dict(c, hidden=c["hidden"] or False) for c in EMPLOYEE_COLUMNS]

TABLES = [
    csv_table("Employee", "fact_employee.csv", EMPLOYEE_COLUMNS, "Fact",
              "One row per employee in the one snapshot (a snapshot fact: the data has no dates).",
              "The employee fact: one row per employee with the keys of every dimension, the leaver flag, the risk flag count and the numbers (age, income, years at the company). "
              "Keys and the raw flag are hidden; use the measures."),
    csv_table("Employee Risk Flag", "bridge_employee_risk_flag.csv", [
        fk("Employee Key", "employee_key", "Employee"), fk("Risk Flag Key", "risk_flag_key", "Risk Flag")],
        "Bridge", "One row per employee and risk flag that applies to them (zero to six rows per employee).",
        "Bridge between Employee and Risk Flag. An employee carries zero to six of the six flags and a flag applies to many employees: a real many-to-many. "
        "The only table that filters in both directions."),
    dim("Risk Flag", "dim_risk_flag.csv", "risk_flag_key", "Risk Flag", "Name of the warning sign, for example Overtime or Single.", "One row per risk flag (six).",
        "The six warning signs behind the early-warning list. An employee with three or more of them is flagged.", sort_by_key=True,
        extra=[col("Risk Flag Rule", "string", "risk_flag_rule", False, None, TEXT, desc="The rule that gives the flag, in words, for example Works overtime.")]),
    dim("Department", "dim_department.csv", "department_key", "Department", "The department: Human Resources, R&D or Sales.", "One row per department (three).",
        "The three departments. A department has several job roles; Job Role points to it."),
    csv_table("Job Role", "dim_job_role.csv", [
        key("Job Role Key", "job_role_key", "Surrogate key of the department and job role pair."),
        fk("Department Key", "department_key", "Department"),
        col("Job Role", "string", "job_role", False, None, TEXT, desc="The job title, for example Sales Representative. Manager appears in all three departments, so the key is the pair, not the title: "
                                                                          "a chart by Job Role adds the three Manager rows together.")],
        "Dimension", "One row per department and job role pair (eleven: nine titles, with Manager in three departments).",
        "The job roles, each in its department (Department > Job Role). Employee points to the job role; the department follows from it."),
    dim("Education Field", "dim_education_field.csv", "education_field_key", "Education Field", "Field of study, for example Life Sciences or Medical.",
        "One row per field of study (six).", "The six fields of study."),
    dim("Education Level", "dim_education_level.csv", "education_level_key", "Education Level",
        "Highest education: 1 Below College, 2 College, 3 Bachelor, 4 Master, 5 Doctor.", "One row per education level (five).",
        "The five education levels, in order from Below College (1) to Doctor (5), as the dataset's data dictionary names them.", sort_by_key=True),
    dim("Marital Status", "dim_marital_status.csv", "marital_status_key", "Marital Status", "Divorced, Married or Single.", "One row per marital status (three).",
        "The three marital statuses. Single is one of the six risk flags."),
    dim("Business Travel", "dim_business_travel.csv", "business_travel_key", "Business Travel", "How often the employee travels for work: Non-Travel, Travel Rarely or Travel Frequently.",
        "One row per travel frequency (three).", "How often employees travel for work, from none to frequent.", sort_by_key=True),
    dim("Gender", "dim_gender.csv", "gender_key", "Gender", "Female or Male.", "One row per gender (two).", "The two genders in the data."),
    dim("Job Level", "dim_job_level.csv", "job_level_key", "Job Level", "Seniority from 1 (entry level) to 5 (most senior).", "One row per job level (five).",
        "The five job levels. Level 1 is one of the six risk flags.", dtype="int64"),
    dim("Over Time", "dim_over_time.csv", "over_time_key", "Over Time", "Yes if the employee works overtime, otherwise No.", "One row per answer (two).",
        "Overtime yes or no. Overtime is one of the six risk flags.", sort_by_key=True),
    dim("Stock Option Level", "dim_stock_option_level.csv", "stock_option_level_key", "Stock Option Level",
        "Stock option level from 0 (none) to 3.", "One row per stock option level (four).",
        "The four stock option levels. Level 0, no stock options, is one of the six risk flags.", dtype="int64", sort_by_key=True),
    band_table("Age Band", "dim_age_band.csv", "18-25, 26-35, 36-45, 46-55 and 56+", "age"),
    band_table("Tenure Band", "dim_tenure_band.csv", "0-2, 3-5, 6-10 and 11+ years at the company", "tenure"),
    band_table("Income Band", "dim_income_band.csv", "under 3k, 3-6k, 6-10k and 10k+ a month", "monthly income"),
    csv_table("Rating Scale", "dim_rating_scale.csv", [
        key("Rating Key", "rating_key", "Surrogate key of the rating, equal to the score 1 to 4."),
        col("Rating", "int64", "rating", False, "0", INT, desc="The score, 1 (lowest) to 4 (highest)."),
        col("Rating Label", "string", "rating_label", False, None, TEXT, sort_by="Rating Key",
            desc="The score with its word: 1 Low, 2 Medium, 3 High, 4 Very High. The words are the data dictionary's for the satisfaction and involvement scores; work-life balance uses the same four steps.")],
        "Dimension", "One row per score on the 1 to 4 scale (four).",
        "One shared 1 to 4 scale used five times by Employee (role-playing): environment satisfaction (active), job satisfaction, relationship satisfaction, work-life balance and job involvement (inactive)."),
    {"name": "_Measures", "kind": "m", "role": "Measures", "grain": "No rows: holds the measures only.",
     "desc": "All measures of the model, in display folders. No data.",
     "columns": [col("Column1", "string", "Column1", True, desc="Placeholder column that lets the table exist. Hidden.")],
     "m": "let\n    Source = #table ( type table [Column1 = text], {} )\nin\n    Source", "measures": MEASURES},
]
# (many table, column, one table, column[, active][, both directions])
REL = [("Employee", "Job Role Key", "Job Role", "Job Role Key"), ("Job Role", "Department Key", "Department", "Department Key"),
       ("Employee", "Education Field Key", "Education Field", "Education Field Key"), ("Employee", "Education Level Key", "Education Level", "Education Level Key"),
       ("Employee", "Marital Status Key", "Marital Status", "Marital Status Key"), ("Employee", "Business Travel Key", "Business Travel", "Business Travel Key"),
       ("Employee", "Gender Key", "Gender", "Gender Key"), ("Employee", "Job Level Key", "Job Level", "Job Level Key"),
       ("Employee", "Over Time Key", "Over Time", "Over Time Key"), ("Employee", "Stock Option Level Key", "Stock Option Level", "Stock Option Level Key"),
       ("Employee", "Age Band Key", "Age Band", "Age Band Key"), ("Employee", "Tenure Band Key", "Tenure Band", "Tenure Band Key"),
       ("Employee", "Income Band Key", "Income Band", "Income Band Key")]
REL += [("Employee", f"{n} Key", "Rating Scale", "Rating Key", active) for n, active in RATING_ROLES]
REL += [("Employee Risk Flag", "Employee Key", "Employee", "Employee Key", True, True), ("Employee Risk Flag", "Risk Flag Key", "Risk Flag", "Risk Flag Key")]

dax = ["// Every measure of the model. Written by build_pbip.py from powerbi/measures.py; edit that file, not this one.",
       "// DAX has not been run in an engine: the values to expect are in 06-checks.md.", ""]
folder = None
for m in MEASURES:
    if m["folder"] != folder:
        folder = m["folder"]
        dax += [f"// ===== Display folder: {folder}", ""]
    dax += [f"// {m['desc']}" + (f" Format: {m['fmt']}" if m.get("fmt") else ""), f"{m['name']} =", m["expr"], ""]
write(HERE / "03-measures.dax", "\n".join(dax))

# ================================================================== page layout (1280 x 720)
X0, CW, G = 216, 1048, 16
KY, KH = 88, 112
Y1, H1, Y2, H2 = 212, 232, 460, 250
NAV = [("Home", "pg00Home", "home"), ("Overview", "pg01Overview", "chart-column"), ("Where", "pg02Where", "briefcase"), ("Why", "pg03Why", "gauge"),
       ("Outliers", "pg04Outliers", "trending-up"), ("Who is next", "pg05WhoIsNext", "alert-triangle")]


def kpi_rects(n):
    w = (CW - (n - 1) * G) // n
    return [(X0 + i * (w + G), KY, w, KH) for i in range(n)]


def row_rects(widths, y, h):
    out, x = [], X0
    for w in widths:
        out.append((x, y, w, h))
        x += w + G
    return out


def at(rect, z):
    """x, y, w, h, z of a visual placed inside its drawn card with a 10 px inset."""
    return rect[0] + 10, rect[1] + 6, rect[2] - 20, rect[3] - 12, z


def frame(pid, title, sub, slicers):
    vis = [textbox(st, "brandName", "HR attrition", 66, 14, 130, 34, 400, "9pt", True, "#FFFFFF"),
           textbox(st, "brandSub", "Retention report", 66, 40, 130, 34, 401, "8pt", False, "#9FB3C2"),
           textbox(st, "footnote1", "One snapshot, no dates.", 14, 654, 172, 28, 402, "8pt", False, "#9FB3C2"),
           textbox(st, "footnote2", "Rate = leavers / headcount.", 14, 684, 172, 28, 403, "8pt", False, "#9FB3C2")]
    for i, (label, target, _) in enumerate(NAV):
        vis.append(nav_button(st, f"nav{i}{label.split()[0]}"[:50], target, 20, 110 + 46 * i, 160, 38, 450 + i, f"Open {label}", label, active=target == pid))
    placed, x = [], X0 + CW
    for sp in reversed(slicers):
        x -= sp["w"]
        placed.append((sp, x))
        x -= 8
    text_w = min(600, placed[-1][1] - X0 - 12)
    vis += [textbox(st, "headerTitle", title, X0, 8, text_w, 42, 500, "15pt", True, st.navy),
            textbox(st, "headerSubtitle", sub, X0, 48, text_w, 28, 501, "9pt", False, st.muted)]
    for j, (sp, xx) in enumerate(reversed(placed)):
        vis.append(slicer(st, sp["name"], sp["entity"], sp["prop"], sp["header"], xx, 10, sp["w"], 600 + j, single=sp.get("single", False), sync=sp.get("sync")))
    return vis


def simple_card(name, measure_name, title, rect, z, units=None, decimals=0):
    """New card with one value and a question title; the drawn card behind it gives the white face, rounding and icon tile."""
    x, y, w, h = rect
    meta = f"_Measures.{measure_name}"
    value = {"properties": {"labelPrecision": L.lit(f"{decimals}L")}, "selector": {"metadata": meta}}
    if units:
        value["properties"]["labelDisplayUnits"] = L.lit(units)
    off = lambda: [{"properties": {"show": L.lit("false")}, "selector": {"id": "default"}}]
    objects = {"outline": off(), "divider": off(), "fillCustom": [{"properties": {"show": L.lit("false")}}],
               "label": [{"properties": {"matchValueAlignment": L.lit("true"), "show": L.lit("false")}, "selector": {"id": "default"}}],
               "layout": [{"properties": {"paddingUniform": L.lit("6L")}, "selector": {"id": "default"}}],
               "padding": [{"properties": {"paddingUniform": L.lit("0L")}, "selector": {"id": "default"}}], "value": [value]}
    return container(name, x, y, w, h, z, {"visualType": "cardVisual", "query": {"queryState": {"Data": {"projections": [L.proj(L.measure(measure_name))]}}},
                                           "objects": objects, "visualContainerObjects": L.bare(title, title, st.navy, 10), "drillFilterOtherVisuals": True})


def kpis(specs):
    """specs: (measure, title, decimals). Returns the visuals and the card rectangles."""
    rects = kpi_rects(len(specs))
    vis = [simple_card(f"kpi{i}{s[0].split()[0]}"[:50].replace("%", "").replace("-", ""), s[0], s[1], (x + 10, y + 6, w - 20 - 40, h - 12), 1000 + i, None, s[2])
           for i, (s, (x, y, w, h)) in enumerate(zip(specs, rects))]
    return vis, rects


def small_images(visual):
    """Keep SVG cells at text height."""
    visual["visual"]["objects"]["grid"] = [{"properties": {"imageHeight": L.lit("13D"), "imageWidth": L.lit("112D"), "rowPadding": L.lit("1D")}}]
    for role in visual["visual"]["query"]["queryState"].values():
        for p in role["projections"]:
            if p["queryRef"].endswith("SVG"):
                wide = "122D"
                visual["visual"]["objects"].setdefault("columnWidth", []).append({"properties": {"value": L.lit(wide)}, "selector": {"metadata": p["queryRef"]}})
    return visual


def show_as(visual, names):
    for role in visual["visual"]["query"]["queryState"].values():
        for p in role["projections"]:
            if p["nativeQueryRef"] in names:
                p["displayName"] = names[p["nativeQueryRef"]]
    return visual


def heat(visual, measure_name, top, colour_hex):
    """Cell background from white to the colour at `top`."""
    fill = {"FillRule": {"Input": L.measure(measure_name), "FillRule": {"linearGradient2": {
        "min": {"color": L.lit("'#FFFFFF'")["expr"], "value": L.lit("0D")["expr"]}, "max": {"color": L.lit(f"'{colour_hex}'")["expr"], "value": L.lit(f"{top}D")["expr"]},
        "nullColoringStrategy": {"strategy": L.lit("'noColor'")["expr"]}}}}}
    visual["visual"]["objects"]["values"].append({"properties": {"backColor": {"solid": {"color": {"expr": fill}}}},
                                                 "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"_Measures.{measure_name}"}})
    return visual


def ref_line(visual, measure_name="Company Attrition Rate %", label="Company", axis="y1AxisReferenceLine"):
    """Analytics pane line whose value is a measure."""
    visual["visual"]["objects"][axis] = [{"properties": {
        "show": L.lit("true"), "value": {"expr": L.measure(measure_name)}, "lineColor": L.colour("#0E1630"), "style": L.s("dashed"),
        "transparency": L.lit("30D"), "displayName": L.s(label), "dataLabelShow": L.lit("true"), "dataLabelText": L.s("Name"),
        "dataLabelHorizontalPosition": L.s("Right"), "dataLabelDecimalPoints": L.lit("0L")},
        "selector": {"id": "1"}}]
    return visual


def label_left(visual):
    """Reference-line label on the left, where the short bars are."""
    del visual["visual"]["objects"]["y1AxisReferenceLine"][0]["properties"]["dataLabelHorizontalPosition"]
    return visual


def reshape(visual, vtype, **roles):
    """Turn a bar chart definition into another chart type, renaming its field wells."""
    visual["visual"]["visualType"] = vtype
    state = visual["visual"]["query"]["queryState"]
    for old, new in roles.items():
        state[new] = state.pop(old)
    return visual


def donut(visual):
    reshape(visual, "donutChart")
    visual["visual"]["objects"] = {"legend": [{"properties": {"show": L.lit("false")}}],
                                   "labels": [{"properties": {"show": L.lit("true"), "labelStyle": L.s("Category, percent of total")}}]}
    return visual


def treemap(visual):
    reshape(visual, "treemap", Category="Group", Y="Values")
    visual["visual"]["objects"] = {"legend": [{"properties": {"show": L.lit("false")}}],
                                   "categoryLabels": [{"properties": {"show": L.lit("true")}}], "labels": [{"properties": {"show": L.lit("true")}}]}
    return visual


def combo(visual, line_measure):
    """Columns (how many) with a line (at what rate) on a second axis."""
    reshape(visual, "lineClusteredColumnComboChart")
    visual["visual"]["query"]["queryState"]["Y2"] = {"projections": [L.proj(L.measure(line_measure))]}
    visual["visual"]["objects"]["legend"] = [{"properties": {"show": L.lit("true"), "position": L.s("Top")}}]
    visual["visual"]["objects"]["labels"] = L.data_labels(True, units="1D", decimals=0)
    visual["visual"]["objects"].pop("dataPoint", None)  # the legend must show the theme colour of the columns
    return visual


def analytics(visual):
    """Scatter: trend line and average lines on both axes."""
    visual["visual"]["objects"]["trend"] = [{"properties": {"show": L.lit("true"), "lineColor": L.colour("#DC2626"), "style": L.s("dashed"), "transparency": L.lit("0D")}}]
    ref_line(visual, "Average Monthly Income", "Average income")
    ref_line(visual, "Average Years At Company", "Average years", "xAxisReferenceLine")
    for axis in ("y1AxisReferenceLine", "xAxisReferenceLine"):
        visual["visual"]["objects"][axis][0]["properties"]["dataLabelShow"] = L.lit("false")
    return visual


def scatter(name, x, y, w, h, z, title, detail, x_measure, y_measure):
    """One dot per employee: X and Y are measures that equal the column value for a single employee."""
    q = {"Category": {"projections": [L.proj(detail)]}, "X": {"projections": [L.proj(L.measure(x_measure))]}, "Y": {"projections": [L.proj(L.measure(y_measure))]}}
    obj = {"categoryAxis": [{"properties": {"showAxisTitle": L.lit("true")}}], "valueAxis": [{"properties": {"showAxisTitle": L.lit("true")}}],
           "dataPoint": [{"properties": {"fill": L.colour(DATA[0])}}], "legend": [{"properties": {"show": L.lit("false")}}]}
    return container(name, x, y, w, h, z, {"visualType": "scatterChart", "query": {"queryState": q}, "objects": obj,
                                           "visualContainerObjects": L.bare(title, title, st.navy), "drillFilterOtherVisuals": True})


def comparison_filter(name, entity, prop, kind, literal):
    """Visual filter: column >= literal (ComparisonKind 2) or = literal (0); 1 is >, 3 is <=, 4 is <."""
    return {"name": name, "field": column(entity, prop), "type": "Advanced",
            "filter": {"Version": 2, "From": [{"Name": "x", "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"Comparison": {"ComparisonKind": kind, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "x"}}, "Property": prop}},
                                                               "Right": {"Literal": {"Value": literal}}}}}]}}


SL_DEPT = dict(name="slicerDepartment", entity="Department", prop="Department", header="Department", w=200, sync="Department")
SL_GENDER = dict(name="slicerGender", entity="Gender", prop="Gender", header="Gender", w=150, sync="Gender")
COL = lambda e, p: column(e, p)
RATE = "Attrition Rate %"
PAGES = []  # (id, display name, visuals, card rectangles, kpi icons)

# ---- Overview
k, kr = kpis([("Headcount", "Employees", 0), ("Leavers", "Leavers", 0), (RATE, "Attrition rate", 1), ("Active Employees", "Still here", 0),
              ("High-Risk Active Employees", "At risk now", 0)])
r = row_rects([338, 338, 340], Y1, H1) + row_rects([516, 516], Y2, H2)
vis = frame("pg01Overview", "How many people leave?", "Headcount, leavers and the attrition rate, and which groups lose the most", [SL_DEPT, SL_GENDER]) + k + [
    donut(chart(st, "barDepartment", "clusteredBarChart", *at(r[0], 2000), "Where do the leavers come from?", COL("Department", "Department"), ["Leavers"],
          labels=L.data_labels(True), colours=[DATA[0]])),
    ref_line(reshape(chart(st, "colTenure", "lineChart", *at(r[1], 2001), "Do people leave early?", COL("Tenure Band", "Tenure Band"), [RATE],
          sort_by=COL("Tenure Band", "Tenure Band Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]]), "areaChart")),
    combo(chart(st, "colAge", "columnChart", *at(r[2], 2002), "Age: how many, and how many leave?", COL("Age Band", "Age Band"), ["Headcount"],
          sort_by=COL("Age Band", "Age Band Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]]), RATE),
    chart(st, "barMarital", "clusteredBarChart", *at(r[3], 2003), "Who leaves, by marital status?", COL("Marital Status", "Marital Status"), ["Leavers"],
          labels=L.data_labels(True), colours=[DATA[1]]),
    ref_line(chart(st, "barGender", "clusteredBarChart", *at(r[4], 2004), "Who leaves, by gender?", COL("Gender", "Gender"), [RATE],
          labels=L.data_labels(True, decimals=1), colours=[DATA[1]]))]
PAGES.append(("pg01Overview", "Overview", vis, kr + r, ["users", "user-minus", "percent", "user-check", "alert-triangle"]))

# ---- Where
k, kr = kpis([("Headcount", "Employees", 0), ("Leavers", "Leavers", 0), (RATE, "Attrition rate", 1), ("Company Attrition Rate %", "Company rate", 1)])
r = row_rects([616, 416], Y1, H1) + row_rects([338, 694], Y2, H2)
vis = frame("pg02Where", "Where do people leave?", "Department, job role, field of study and travel: the rate beside the headcount", [SL_DEPT, SL_GENDER]) + k + [
    ref_line(chart(st, "barJobRole", "clusteredBarChart", *at(r[0], 2000), "Which job roles lose the most people?", COL("Job Role", "Job Role"), [RATE],
          labels=L.data_labels(True, decimals=1), colours=[DATA[0]])),
    treemap(chart(st, "barEducationField", "clusteredBarChart", *at(r[1], 2001), "Which fields of study do leavers have?", COL("Education Field", "Education Field"), ["Leavers"],
          labels=L.data_labels(True, decimals=1), colours=[DATA[1]])),
    label_left(ref_line(chart(st, "barTravel", "columnChart", *at(r[2], 2002), "Does travel matter?", COL("Business Travel", "Business Travel"), [RATE],
          sort_by=COL("Business Travel", "Business Travel Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[1]]))),
    small_images(show_as(matrix(st, "tbRoles", *at(r[3], 2003), "Department and job role in numbers", [COL("Department", "Department"), COL("Job Role", "Job Role")],
                   [("Headcount", "Employees"), ("Leavers", "Leavers"), (RATE, "Attrition rate"), ("Attrition Bar SVG", "Against company")], vtype="tableEx", sort_measure=RATE), {}))]
PAGES.append(("pg02Where", "Where", vis, kr + r, ["users", "user-minus", "percent", "gauge"]))

# ---- Why
k, kr = kpis([("Overtime Attrition Rate %", "Overtime rate", 1), ("No Overtime Attrition Rate %", "No-overtime rate", 1),
              ("Income Gap Stayers vs Leavers", "Monthly pay gap", 0), ("Early Tenure Leavers %", "Left in 2 years", 1), (RATE, "Attrition rate", 1)])
r = row_rects([338, 338, 340], Y1, H1) + row_rects([516, 516], Y2, H2)
vis = frame("pg03Why", "Why do people leave?", "Overtime, pay, level and stock options: what the leavers have in common", [SL_DEPT, SL_GENDER]) + k + [
    ref_line(chart(st, "colJobLevel", "lineChart", *at(r[0], 2000), "Do entry-level staff leave more?", COL("Job Level", "Job Level"), [RATE],
          sort_by=COL("Job Level", "Job Level"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]])),
    ref_line(chart(st, "colIncomeBand", "columnChart", *at(r[1], 2001), "Does pay matter?", COL("Income Band", "Income Band"), [RATE],
          sort_by=COL("Income Band", "Income Band Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]])),
    combo(chart(st, "colStock", "columnChart", *at(r[2], 2002), "Stock options: how many, and how many leave?", COL("Stock Option Level", "Stock Option Level"), ["Headcount"],
          sort_by=COL("Stock Option Level", "Stock Option Level"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]]), RATE),
    ref_line(reshape(chart(st, "colEnvironment", "lineChart", *at(r[3], 2003), "Does a poor work environment matter?", COL("Rating Scale", "Rating Label"), ["Environment Satisfaction Attrition %"],
          sort_by=COL("Rating Scale", "Rating Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[1]]), "areaChart")),
    heat(matrix(st, "mxOvertimeLevel", *at(r[4], 2004), "Overtime and entry level together: who leaves?", [COL("Job Level", "Job Level")], [(RATE, "Attrition rate")],
                columns=[COL("Over Time", "Over Time")], sort_field=COL("Job Level", "Job Level"), descending=False), RATE, 0.5, DATA[0])]
PAGES.append(("pg03Why", "Why", vis, kr + r, ["clock", "check-circle", "banknote", "calendar-days", "percent"]))

# ---- Outliers
k, kr = kpis([("Income Outlier Threshold", "Income line", 0), ("Income Outliers Count", "Above the line", 0), ("Income Outliers Attrition %", "Their attrition", 1),
              ("Tenure Outliers Count", "Long-serving", 0), ("Tenure Outliers Attrition %", "Their attrition", 1)])
r = row_rects([616, 416], Y1, H1) + row_rects([616, 416], Y2, H2)
vis = frame("pg04Outliers", "Who is unusual, and what do the scores show?", "Income and tenure outliers (1.5 x IQR), and the 1 to 4 scores", [SL_DEPT, SL_GENDER]) + k + [
    analytics(scatter("scIncomeTenure", *at(r[0], 2000), "Do pay and tenure move together?", COL("Employee", "Employee Number"), "Average Years At Company", "Average Monthly Income")),
    ref_line(chart(st, "colInvolvement", "lineChart", *at(r[1], 2001), "Does involvement in the job matter?", COL("Rating Scale", "Rating Label"), ["Job Involvement Attrition %"],
          sort_by=COL("Rating Scale", "Rating Key"), descending=False, labels=L.data_labels(True, decimals=1), colours=[DATA[0]])),
    heat(show_as(matrix(st, "mxRatings", *at(r[2], 2002), "Attrition by score: which rating separates leavers best?", [COL("Rating Scale", "Rating Label")],
                        [("Environment Satisfaction Attrition %", "Environment"), ("Job Satisfaction Attrition %", "Job"), ("Relationship Satisfaction Attrition %", "Relationship"),
                         ("Work Life Balance Attrition %", "Work-life balance"), ("Job Involvement Attrition %", "Involvement")],
                        sort_field=COL("Rating Scale", "Rating Key"), descending=False), {}), "Job Satisfaction Attrition %", 0.5, DATA[0]),
    donut(chart(st, "barEducationLevel", "clusteredBarChart", *at(r[3], 2003), "Which education levels do leavers have?", COL("Education Level", "Education Level"), ["Leavers"],
          sort_by=COL("Education Level", "Education Level Key"), descending=False, labels=L.data_labels(True), colours=[DATA[1]]))]
PAGES.append(("pg04Outliers", "Outliers", vis, kr + r, ["banknote", "users", "percent", "calendar-days", "percent"]))

# ---- Who is next
k, kr = kpis([("High-Risk Active Employees", "At risk now", 0), ("High-Risk Employees", "Carry 3 or more flags", 0), ("High-Risk Attrition %", "Of them, already left", 1),
              (RATE, "Attrition rate", 1)])
r = row_rects([516, 516], Y1, H1) + [(X0, Y2, CW, H2)]
CALL_FILTERS = [comparison_filter("fStillHere", "Employee", "Attrition Flag", 0, "0L"), comparison_filter("fThreeFlags", "Employee", "Risk Flag Count", 2, "3L")]
vis = frame("pg05WhoIsNext", "Who is likely to leave next?", "Six warning signs: more flags, more leavers, and who to talk to", [SL_DEPT, SL_GENDER]) + k + [
    combo(chart(st, "colFlagCount", "columnChart", *at(r[0], 2000), "Flags stack: how many people, and how many leave?", COL("Employee", "Risk Flag Count"), ["Headcount"],
          sort_by=COL("Employee", "Risk Flag Count"), descending=False, labels=L.data_labels(True, decimals=0), colours=[colours["danger"]]), RATE),
    small_images(show_as(matrix(st, "tbFlags", *at(r[1], 2001), "Which warning sign says the most?", [COL("Risk Flag", "Risk Flag")],
                   [("Headcount", "With it"), ("Leavers", "Left"), (RATE, "Attrition rate"), ("Attrition Bar SVG", "vs company")], vtype="tableEx", sort_measure=RATE), {})),
    small_images(show_as(matrix(st, "tbCallList", *at(r[2], 2002), "Call list: current employees with three or more flags, most flags first",
                   [COL("Employee", "Employee Number"), COL("Department", "Department"), COL("Job Role", "Job Role"), COL("Job Level", "Job Level"),
                    COL("Employee", "Monthly Income"), COL("Employee", "Years At Company"), COL("Employee", "Risk Flag Count")], [("Risk Flag Dots SVG", "Flag dots")],
                   vtype="tableEx", sort_field=COL("Employee", "Risk Flag Count"), filters=CALL_FILTERS),
            {"Employee Number": "Employee", "Monthly Income": "Monthly income", "Years At Company": "Years at company", "Risk Flag Count": "Flags"}))]
PAGES.append(("pg05WhoIsNext", "Who is next", vis, kr + r, ["alert-triangle", "users", "percent", "percent"]))


# ================================================================== drawn backgrounds (Pillow, see pil_render.py)
def draw_page(pid, rects, kpi_icons, out):
    c = R.Canvas(st.page, HERE / "icons")
    c.gradient(0, 0, 200, 720, st.dark, "#0A1020")
    c.rect(20, 18, 40, 40, st.accent, 12)
    c.icon("users", 28, 26, 24, "#FFFFFF")
    c.rect(20, 80, 160, 1, "#2A3556")
    idx = [t for _, t, _ in NAV].index(pid)
    c.rect(14, 110 + 46 * idx, 172, 38, st.accent, 10)
    for i, (_, nid, ic) in enumerate(NAV):
        c.icon(ic, 34, 110 + 46 * i + 9, 20, "#FFFFFF" if nid == pid else "#9FB3C2")
    for x, y, w, h in rects:
        c.card(x, y, w, h)
    c.cards_done(st.navy, cards=rects)
    for (x, y, w, h), ic in zip(rects[:len(kpi_icons)], kpi_icons):
        c.rect(x + w - 52, y + 14, 38, 38, st.soft, 11)
        c.icon(ic, x + w - 52 + 9, y + 14 + 9, 20, st.accent)
        c.rect(x + 18, y, 30, 3, st.accent, 1)
    return c.save(out)


# cover: dark page, the pain in words, three headline cards, five numbered tiles
HOW = ["The department and gender slicers filter every page.", "Attrition rate is leavers divided by headcount.", "Three or more risk flags puts a person on the list."]
TILE_W, TILE_H = 196, 170
TILES = [(616, 150), (826, 150), (1036, 150), (721, 344), (931, 344)]
COVER = [("Overview", "How many", "people leave?", "chart-column"), ("Where", "Where do people", "leave?", "briefcase"), ("Why", "Why do they", "leave?", "gauge"),
         ("Outliers", "Who is", "unusual?", "trending-up"), ("Who is next", "Who is likely", "to leave next?", "alert-triangle")]
HOME_KPI = [(72, 420, 164, 100), (250, 420, 164, 100), (428, 420, 164, 100)]
PAIN = [f"{base['leavers']} of {base['employees']:,} employees left: about one in six.", f"Overtime staff are {base['overtime_share_of_staff_pct']:.0f}% of employees and {base['overtime_share_of_leavers_pct']:.0f}% of leavers.",
        "This report shows where, why, and who is likely to go next."]


def draw_home(out):
    c = R.Canvas(st.dark, HERE / "icons")
    c.gradient(0, 0, 1280, 720, st.dark, "#080D1C")
    c.circle(1180, 60, 230, st.accent, 0.10)
    c.circle(1262, 150, 120, st.accent, 0.12)
    c.circle(40, 710, 180, st.accent, 0.07)
    c.rect(72, 64, 48, 48, st.accent, 14)
    c.icon("users", 83, 75, 26, "#FFFFFF")
    c.text(134, 86, "HR attrition", 14, "#FFFFFF", "bold")
    c.text(134, 106, "Retention report", 12, "#9FB3C2")
    c.text(72, 204, "One in six employees leave.", 34, "#FFFFFF", "bold")
    c.text(72, 248, "Where? Why? Who is next?", 34, "#FFFFFF", "bold")
    c.rect(72, 268, 72, 4, st.accent, 2)
    for i, line in enumerate(PAIN):
        c.text(72, 312 + i * 26, line, 14, "#C9D6E2")
    for x, y, w, h in HOME_KPI:
        c.rect(x, y, w, h, "#FFFFFF", 14)
        c.rect(x + 16, y, 30, 3, st.accent, 1)
    c.rect(72, 548, 520, 124, "#141D3B", 16, "#26335C")
    c.text(96, 580, "HOW TO READ", 12, "#8DB0FF", "bold", spacing=2)
    for i, line in enumerate(HOW):
        c.icon("check-circle", 96, 594 + i * 26, 18, st.accent)
        c.text(124, 608 + i * 26, line, 12, "#DCE6EC")
    for i, ((x, y), (name, l1, l2, ic)) in enumerate(zip(TILES, COVER), 1):
        c.rect(x, y, TILE_W, TILE_H, "#141D3B", 18, "#26335C")
        c.rect(x + 20, y + 20, 44, 44, st.accent, 13)
        c.icon(ic, x + 31, y + 31, 22, "#FFFFFF")
        c.text(x + TILE_W - 44, y + 46, f"0{i}", 15, "#4A5C8F", "bold")
        c.text(x + 20, y + 106, name, 18, "#FFFFFF", "bold")
        c.text(x + 20, y + 128, l1, 12, "#9FB3C2")
        c.text(x + 20, y + 146, l2, 12, "#9FB3C2")
        c.icon("arrow-right", x + TILE_W - 40, y + TILE_H - 40, 20, st.accent)
    return c.save(out)


# ================================================================== write everything
if (REP / "definition").is_dir():
    shutil.rmtree(REP / "definition")
write(HERE / f"{NAME}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                              "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
L.write_model(SEM, NAME, TABLES, REL, OUTPUT)
write(REP / ".platform", {"$schema": L.PLATFORM, "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": guid("report/" + NAME)}})
write(REP / "definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
                                "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
DEF, RES = REP / "definition", REP / "StaticResources" / "RegisteredResources"
RES.mkdir(parents=True, exist_ok=True)
write(DEF / "version.json", {"$schema": f"{L.S}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
backgrounds = {"pg00Home": "bg_pg00Home.png"}
draw_home(RES / "bg_pg00Home.png")
for pid, _, _, rects, icons in PAGES:
    draw_page(pid, rects, icons, RES / f"bg_{pid}.png")
    backgrounds[pid] = f"bg_{pid}.png"
base_copy = REP / f"StaticResources/SharedResources/BaseThemes/{BASE_THEME}.json"
base_copy.parent.mkdir(parents=True, exist_ok=True)
if not base_copy.exists():  # first build on a machine: the base theme is the one Power BI ships, copied from another report
    shutil.copy(Path("C:/Users/DELL/GitHub/customer-segments/powerbi/customer-segments.Report/StaticResources/SharedResources/BaseThemes") / f"{BASE_THEME}.json", base_copy)
theme = json.loads((HERE / "05-theme.json").read_text(encoding="utf-8"))
theme["textClasses"]["callout"]["fontSize"] = 22  # the KPI value must fit a card of about 140 px
write(RES / CUSTOM_THEME, theme)
items = [{"name": CUSTOM_THEME, "path": CUSTOM_THEME, "type": "CustomTheme"}] + [{"name": n, "path": n, "type": "Image"} for n in sorted(backgrounds.values())]
write(DEF / "report.json", {
    "$schema": f"{L.S}/report/1.3.0/schema.json",
    "themeCollection": {"baseTheme": {"name": BASE_THEME, "reportVersionAtImport": "5.68", "type": "SharedResources"},
                        "customTheme": {"name": CUSTOM_THEME, "reportVersionAtImport": "5.68", "type": "RegisteredResources"}},
    "layoutOptimization": "None",
    "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": BASE_THEME, "path": f"BaseThemes/{BASE_THEME}.json", "type": "BaseTheme"}]},
                         {"name": "RegisteredResources", "type": "RegisteredResources", "items": items}],
    "settings": {"useStylableVisualContainerHeader": True, "defaultFilterActionIsDataFilter": True, "defaultDrillFilterOtherVisuals": True,
                 "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})

# the cover: three real headline cards on the drawn white cards, one transparent navigation button over each tile
card = lambda name, m, title, i, d: simple_card(name, m, title, (HOME_KPI[i][0] + 8, HOME_KPI[i][1] + 8, HOME_KPI[i][2] - 16, HOME_KPI[i][3] - 16), 1000 + i, None, d)
cover = [card("kpiEmployees", "Headcount", "Employees", 0, 0), card("kpiLeavers", "Leavers", "Leavers", 1, 0), card("kpiAtRisk", "High-Risk Active Employees", "At risk now", 2, 0)]
cover += [nav_button(st, f"tile{i}{label.split()[0]}"[:50], target, x, y, TILE_W, TILE_H, 100 + i, f"Open {label}")
          for i, ((label, target, _), (x, y)) in enumerate(zip(NAV[1:], TILES))]
ALL = [("pg00Home", "Home", cover)] + [(pid, name, v) for pid, name, v, _, _ in PAGES]
write(DEF / "pages/pages.json", {"$schema": f"{L.S}/pagesMetadata/1.0.0/schema.json", "pageOrder": [p[0] for p in ALL], "activePageName": "pg00Home"})
count = 0
for pid, name, visuals in ALL:
    page = {"$schema": f"{L.S}/page/2.0.0/schema.json", "name": pid, "displayName": name, "displayOption": "FitToPage", "width": 1280, "height": 720,
            "objects": L.page_background(backgrounds[pid], st.dark if pid == "pg00Home" else "#E9EDF1")}
    write(DEF / f"pages/{pid}/page.json", page)
    for v in visuals:
        write(DEF / f"pages/{pid}/visuals/{v['name']}/visual.json", v)
        count += 1
write(HERE / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")

# ================================================================== build-pack documents, from the same specs
pq = ["# 1. Power Query", "", "Written by `build_pbip.py` from the table specs. Power BI reads the clean CSV files in `output/` (`python analysis/pipeline.py`); Power Query only connects, types",
      "and renames. All logic (keys, bands, the flag bridge) is done in the pipeline. The parameter `OutputFolder` holds the full path of the `output\\` folder,",
      "with a closing backslash. There is one query per table, so every query is a Dimension, a Fact or the Bridge; no staging query and no disabled query.", ""]
for t in TABLES:
    if t["kind"] == "m" and t["name"] != "_Measures":
        pq += [f"## {t['name']}", "", "```m", t["m"], "```", ""]
write(HERE / "01-power-query.md", "\n".join(pq))
visuals_json = [json.dumps(v) for _, _, vs in ALL for v in vs]
usage = {}
for t in TABLES:
    n_measures = sum((f"{t['name']}[" in m["expr"] or f"'{t['name']}'[" in m["expr"] or f"( {t['name']} )" in m["expr"]) for m in MEASURES)
    n_visuals = sum(f'"Entity": "{t["name"]}"' in j for j in visuals_json)
    usage[t["name"]] = (n_measures, n_visuals)
ROWS_BY_TABLE = {"Employee": ROWS["fact_employee"], "Employee Risk Flag": ROWS["bridge_employee_risk_flag"]}
for t in TABLES:
    stem = {"Rating Scale": "dim_rating_scale"}.get(t["name"], "dim_" + t["name"].lower().replace(" ", "_"))
    if t["name"] not in ROWS_BY_TABLE and stem in ROWS:
        ROWS_BY_TABLE[t["name"]] = ROWS[stem]
TITLE = "Data model: HR attrition"
KEY = ("Blue = fact, yellow = bridge, green = dimension, purple = measures. Crow's foot = many, bar = one. Dashed = inactive relationship, used in measures with USERELATIONSHIP. "
       "Thick = filters both ways (the bridge only). Italic grey = hidden column.")
write_diagram(TABLES, REL, ROWS_BY_TABLE, ROOT / "docs" / "model-view.drawio.svg", TITLE, KEY,
              notes=[(420, 1030, "Five roles of one scale: environment satisfaction (solid, active);"), (420, 1046, "job satisfaction, relationship satisfaction, work-life balance, job involvement (dashed).")])
write_layout(TABLES, SEM / "diagramLayout.json")
n_active = sum(1 for r_ in REL if len(r_) < 5 or r_[4])
n_both = sum(1 for r_ in REL if len(r_) == 6 and r_[5])
ctl = numbers["controls"]
md = ["# 2. Model", "",
      "**Process and grain (M1).** One business process: the state of each employee in one snapshot. `Employee`: one row per employee (1,470), with the leaver flag, the risk flag count and the numbers. "
      "The data has no dates, so there is no event and no second fact. `Employee Risk Flag`: one row per employee and risk flag that applies (a bridge, not a fact).", "",
      f"![Data model: Employee in the middle, dimensions on both sides, the rating scale and the risk flag bridge below; {len(REL)} relationships]"
      "(../docs/model-view.drawio.svg)", "",
      "The diagram is `docs/model-view.drawio.svg` (editable in app.diagrams.net). `diagramLayout.json` opens Model view in the same arrangement, the fact in the middle, dimensions around it.", "",
      "## Tables and grain", "", "| Table | Kind | Grain | Rows |", "|---|---|---|---|"]
md += [f"| `{t['name']}` | {t['role']} | {t['grain']} | {ROWS_BY_TABLE[t['name']]:,} |" if t["name"] in ROWS_BY_TABLE else f"| `{t['name']}` | {t['role']} | {t['grain']} | |" for t in TABLES]
md += ["", f"{len(TABLES) - 1} data tables and `_Measures` ({len(MEASURES)} measures, display folders: Headcount, Attrition, Pay, Tenure, Risk, Ratings). Row counts are the ones the pipeline wrote to `numbers.json`.", "",
       "## Relationships", "",
       f"{len(REL)} relationships: {n_active} active and {len(REL) - n_active} inactive. All many to one. All filter from the one side to the many side except one: `Employee Risk Flag` to `Employee` also filters back (both directions).", "",
       "| From (many) | To (one) | Cardinality | Direction | Active |", "|---|---|---|---|---|"]
for r_ in REL:
    active = len(r_) < 5 or r_[4]
    both = len(r_) == 6 and r_[5]
    md.append(f"| `{r_[0]}`[{r_[1]}] | `{r_[2]}`[{r_[3]}] | many to one | {'both (bridge only)' if both else 'single, one to many'} | {'yes' if active else 'no'} |")
md += ["", "Filter paths: a filter on a department reaches `Job Role` and from there `Employee`; any other dimension reaches `Employee` directly. A filter on `Risk Flag` reaches `Employee Risk Flag` and, "
       "through the both-directions relationship, the employees who carry the flag. No two tables are joined by two active paths: `Department` reaches `Employee` only through `Job Role`, "
       "and `Risk Flag` reaches it only through the bridge.", "",
       "## Hierarchy: Department > Job Role (M4)", "",
       f"Each job role sits in one department except **Manager, which is in all {ctl['manager_role_departments']} departments** (checked in the source). So `Job Role` is keyed on the department and role pair "
       f"({ctl['job_role_rows']} rows, nine titles) and points to `Department`; `Employee` points to the job role and the department follows. A chart by `Job Role` groups the three Manager rows by their text, "
       "so it still shows one Manager bar. A chain of two hops, no more.", "",
       "## The bridge: Employee Risk Flag (M6)", "",
       f"The many-to-many: an employee carries zero to six of the six risk flags (overtime, single, job level 1, no stock options, two years or less at the company, environment satisfaction 1) and a flag applies to many employees. "
       f"The bridge has {ctl['bridge_rows']:,} rows, one per employee and flag that applies, and is the only way to ask *which flag says the most*. `Risk Flag Count` on `Employee` is the count of those rows "
       f"(the pipeline stops if they disagree; the sum of the counts is {ctl['sum_of_flag_counts']:,}). "
       "The relationship `Employee Risk Flag` to `Employee` filters both ways, so choosing a flag filters the employees; this is the only both-directions relationship and it is on the bridge. "
       "Nothing else relates `Risk Flag` to `Employee`, so there is no ambiguous path.", "",
       "## Rating Scale as a role-playing dimension (M5, applied to scores)", "",
       "Five 1 to 4 scores (environment satisfaction, job satisfaction, relationship satisfaction, work-life balance, job involvement) share one `Rating Scale` table. "
       "`Employee[Environment Satisfaction Key]` is the active relationship; the other four are inactive and the measures `Job Satisfaction Attrition %`, `Relationship Satisfaction Attrition %`, "
       "`Work Life Balance Attrition %` and `Job Involvement Attrition %` switch to them with `USERELATIONSHIP`. The words (Low, Medium, High, Very High) come from the data dictionary of the dataset, not from the data; "
       "work-life balance uses the same four steps in the same order.", "",
       "## What the data supports, and what I left out", "",
       "- **Header and line (M3):** not applicable. One row per employee; there are no orders or lines.",
       "- **Second fact (M2):** none. The data has one process and no date, so no event, no periodic snapshot and no plan. The bridge is not a fact: it has no numbers.",
       "- **Date table (M5):** none. The source has no date (not even a hire date), so a Date table would be invented. Tenure is a number of years and Tenure Band groups it.",
       "- **Unknown member (M8):** not added. The pipeline stops if a key is missing, so no row has an unknown key; an Unknown row would only add an empty entry to every slicer. "
       "The source has no empty cell.",
       "- **Small repeating attributes (M7):** Education Field, Education Level, Marital Status, Business Travel, Gender, Job Level, Over Time and Stock Option Level are their own tables with surrogate integer keys, "
       "and so are the three derived bands. Job Level and Stock Option Level are whole numbers, so their label column is the number.",
       "- **Derived bands:** Age Band (18-25, 26-35, 36-45, 46-55, 56+), Tenure Band (0-2, 3-5, 6-10, 11+ years) and Income Band (under 3,000, 3,000 to 5,999, 6,000 to 9,999, 10,000+) are tables with the lowest and highest "
       "value of each band, both ends included. The edges are the ones the README's calculated columns used; the top tenure band is written 11+ because it starts at 11 years (the old report called it 10+).",
       "- **Department label:** the sheet writes HR; the model shows Human Resources, as the README does. R&D and Sales are unchanged. Education Level uses the data dictionary's labels for the scores 1 to 5: Below College, College, Bachelor, Master, Doctor.",
       "- **Dropped columns:** Employee Count, Over18 and Standard Hours (the same value on every row); Daily Rate, Hourly Rate, Monthly Rate and Performance Rating, Distance From Home, Num Companies Worked, Percent Salary Hike "
       "and Training Times Last Year, Total Working Years, Years In Current Role, Years Since Last Promotion and Years With Curr Manager (no measure or visual uses them). Bringing one back is a line in analysis/pipeline.py and one in build_pbip.py.",
       "- **Calculated columns:** none. The seven calculated columns of the old .pbix (three bands, three sort columns, Risk Flags) are now tables and a pipeline column.", "",
       "## Source and re-running", "",
       "The model is built from the IBM HR Analytics sheet named in `HR_SOURCE` or in the gitignored `data/input/source_path.txt`; the files are not in the repo. "
       "Run with another copy of the data (a Kaggle CSV, or the powerbi-kit library workbook as a fallback) by changing that one setting and running `analysis/pipeline.py`, `analysis/baseline.py --write` and `powerbi/build_pbip.py`: nothing else changes, "
       "the row counts, numbers and diagram follow the data. The library copy reproduces 39 of the 45 README claims (see `06-checks.md`).", "",
       "## Why each table stays (M10)", "", "| Table | Measures that use it | Visuals that use it |", "|---|---|---|"]
md += [f"| `{t['name']}` | {usage[t['name']][0]} | {usage[t['name']][1]} |" if t["name"] != "_Measures" else f"| `{t['name']}` | holds {len(MEASURES)} measures | used by every visual |"
       for t in TABLES]
md += ["", "A table with 0 and 0 would have to go. `Employee Risk Flag` has no measure and no visual of its own: it is kept because the `Risk Flag` table filters the employees through it "
       "(the flag matrix and the flag count both depend on the relationship), a documented relationship (M10).", "",
       "## Trade-off", "",
       f"The old model had one fact and seven dimensions. This one has {len(TABLES) - 1} tables and {len(REL)} relationships, so department and job role are two hops from the fact instead of one, "
       "and the flag question needs a bridge with a both-directions relationship. The gain is that every attribute is defined once with a description, the bands and flags are written down, "
       "and the flag question can be asked per flag. No speed claim is made: nothing was timed, and the data is small (1,470 rows).", "",
       "## Tables", ""]
for t in TABLES:
    md += [f"### {t['name']}", "", t["desc"], "", "| Column | Type | Hidden | Description |", "|---|---|---|---|"]
    md += [f"| {c_['name']} | {c_['dtype']} | {'yes' if c_.get('hidden') else ''} | {c_.get('desc', '')} |" for c_ in t["columns"]]
    md += [""]
write(HERE / "02-model.md", "\n".join(md))
pg = ["# 4. Pages", "", "Written by `build_pbip.py`. Each page is 1280 x 720 with a drawn background (sidebar, cards, KPI icon tiles); visuals sit on the cards.", ""]
for pid, name, visuals in ALL:
    pg += [f"## {name} (`{pid}`)", "", "| Visual | Type | Fields |", "|---|---|---|"]
    for v in visuals:
        vv = v["visual"]
        fields = [p["nativeQueryRef"] for role in vv.get("query", {}).get("queryState", {}).values() for p in role["projections"]]
        pg.append(f"| {v['name']} | {vv['visualType']} | {', '.join(fields)} |")
    pg.append("")
write(HERE / "04-pages.md", "\n".join(pg))
print(f"written {NAME}.pbip: {len(ALL)} pages, {count} visuals, {len(MEASURES)} measures, {len(TABLES)} tables, {len(REL)} relationships, {len(backgrounds)} backgrounds")
for name, (a, b) in usage.items():
    print(f"  {name}: {a} measures, {b} visuals")
