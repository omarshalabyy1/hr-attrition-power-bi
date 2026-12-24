"""Every measure of the model, as data. build_pbip.py writes them to TMDL and to powerbi/03-measures.dax.

Ported from dax/measures.dax (the 15 measures of HR_Attrition_Dashboard.pbix, whose names are kept) onto the new tables; the calculated
columns of that file (bands, Risk Flags) are now tables and a column written by the pipeline. DAX has not been run in an engine.
"""
M = []


def add(folder, name, expr, fmt, desc, category=None):
    M.append({"folder": folder, "name": name, "expr": expr, "fmt": fmt, "desc": desc, "category": category})


# ------------------------------------------------------------------ Headcount
F = "Headcount"
add(F, "Headcount", "COUNTROWS ( Employee )", "#,0", "Number of employees in the current filter: one row of Employee is one employee.")
add(F, "Leavers", "SUM ( Employee[Attrition Flag] )", "#,0", "Employees who left (Attrition Flag is 1).")
add(F, "Active Employees", """VAR _Headcount = [Headcount]
VAR _Leavers = [Leavers]
RETURN
    _Headcount - _Leavers""", "#,0", "Employees who are still here: headcount minus leavers.")

# ------------------------------------------------------------------ Attrition
F = "Attrition"
add(F, "Attrition Rate %", """VAR _Leavers = [Leavers]
VAR _Headcount = [Headcount]
RETURN
    DIVIDE ( _Leavers, _Headcount )""", "0.0%", "Leavers divided by headcount for whatever is selected. A rate lets groups of different sizes be compared.")
add(F, "Company Attrition Rate %", "CALCULATE ( [Attrition Rate %], REMOVEFILTERS () )", "0.0%",
    "The attrition rate of the whole company, whatever is selected. The line to compare any group with.")
add(F, "Overtime Attrition Rate %", """CALCULATE (
    [Attrition Rate %],
    'Over Time'[Over Time] = "Yes"
)""", "0.0%", "Attrition rate of employees who work overtime.")
add(F, "No Overtime Attrition Rate %", """CALCULATE (
    [Attrition Rate %],
    'Over Time'[Over Time] = "No"
)""", "0.0%", "Attrition rate of employees who do not work overtime.")
add(F, "Early Tenure Leavers %", """VAR _EarlyLeavers =
    CALCULATE ( [Leavers], Employee[Years At Company] <= 2 )
VAR _AllLeavers = [Leavers]
RETURN
    DIVIDE ( _EarlyLeavers, _AllLeavers )""", "0.0%", "Share of all leavers who had two years or less at the company: how much of the loss happens early.")

# ------------------------------------------------------------------ Pay
F = "Pay"
add(F, "Average Monthly Income", "AVERAGE ( Employee[Monthly Income] )", "#,0", "Average monthly income of the employees selected. The data does not say which currency.")
add(F, "Income Gap Stayers vs Leavers", """VAR _Stayers =
    CALCULATE ( AVERAGE ( Employee[Monthly Income] ), Employee[Attrition Flag] = 0 )
VAR _Leavers =
    CALCULATE ( AVERAGE ( Employee[Monthly Income] ), Employee[Attrition Flag] = 1 )
RETURN
    _Stayers - _Leavers""", "#,0", "How much more per month stayers earn than leavers, on average.")
add(F, "Income Outlier Threshold", """VAR _Q1 = PERCENTILE.INC ( Employee[Monthly Income], 0.25 )
VAR _Q3 = PERCENTILE.INC ( Employee[Monthly Income], 0.75 )
RETURN
    _Q3 + 1.5 * ( _Q3 - _Q1 )""", "#,0",
    "The 1.5 x IQR line for monthly income: Q3 plus 1.5 times (Q3 minus Q1). Worked out for the employees selected, so a slicer moves it.")
add(F, "Income Outliers Count", """VAR _Threshold = [Income Outlier Threshold]
RETURN
    CALCULATE ( [Headcount], Employee[Monthly Income] > _Threshold )""", "#,0", "Employees who earn more than the income outlier line.")
add(F, "Income Outliers Attrition %", """VAR _Threshold = [Income Outlier Threshold]
RETURN
    CALCULATE ( [Attrition Rate %], Employee[Monthly Income] > _Threshold )""", "0.0%", "Attrition rate of the employees above the income outlier line.")

# ------------------------------------------------------------------ Tenure
F = "Tenure"
add(F, "Average Years At Company", "AVERAGE ( Employee[Years At Company] )", "#,0.0", "Average years at the company.")
add(F, "Tenure Outlier Threshold", """VAR _Q1 = PERCENTILE.INC ( Employee[Years At Company], 0.25 )
VAR _Q3 = PERCENTILE.INC ( Employee[Years At Company], 0.75 )
RETURN
    _Q3 + 1.5 * ( _Q3 - _Q1 )""", "#,0.0", "The 1.5 x IQR line for years at the company. Worked out for the employees selected.")
add(F, "Tenure Outliers Count", """VAR _Threshold = [Tenure Outlier Threshold]
RETURN
    CALCULATE ( [Headcount], Employee[Years At Company] > _Threshold )""", "#,0", "Employees with more years at the company than the tenure outlier line.")
add(F, "Tenure Outliers Attrition %", """VAR _Threshold = [Tenure Outlier Threshold]
RETURN
    CALCULATE ( [Attrition Rate %], Employee[Years At Company] > _Threshold )""", "0.0%", "Attrition rate of the employees above the tenure outlier line.")

# ------------------------------------------------------------------ Risk
F = "Risk"
add(F, "High-Risk Active Employees", """CALCULATE (
    [Headcount],
    Employee[Attrition Flag] = 0,
    Employee[Risk Flag Count] >= 3
)""", "#,0", "Current employees who carry three or more of the six risk flags: the early-warning list.")
add(F, "High-Risk Employees", "CALCULATE ( [Headcount], Employee[Risk Flag Count] >= 3 )", "#,0",
    "Everyone, leavers included, who carries three or more of the six risk flags.")
add(F, "High-Risk Attrition %", """VAR _Left = CALCULATE ( [Leavers], Employee[Risk Flag Count] >= 3 )
VAR _All = [High-Risk Employees]
RETURN
    DIVIDE ( _Left, _All )""", "0.0%", "Of everyone with three or more flags, the share who have already left: the proof that the flags work.")

# ------------------------------------------------------------------ Ratings (one Rating Scale table, five roles)
F = "Ratings"
add(F, "Environment Satisfaction Attrition %", "[Attrition Rate %]", "0.0%",
    "Attrition rate by Rating Scale read as the environment satisfaction score. Uses the active relationship.")
for name, key, what in [("Job Satisfaction", "Job Satisfaction Key", "job satisfaction"),
                        ("Relationship Satisfaction", "Relationship Satisfaction Key", "relationship satisfaction"),
                        ("Work Life Balance", "Work Life Balance Key", "work-life balance"),
                        ("Job Involvement", "Job Involvement Key", "job involvement")]:
    add(F, f"{name} Attrition %", f"""CALCULATE (
    [Attrition Rate %],
    USERELATIONSHIP ( Employee[{key}], 'Rating Scale'[Rating Key] )
)""", "0.0%", f"Attrition rate by Rating Scale read as the {what} score. Switches to the inactive relationship with USERELATIONSHIP.")

# ------------------------------------------------------------------ SVG (drawn by DAX, shown as images in tables)
F = "SVG"
add(F, "Attrition Bar SVG", """VAR _rate = [Attrition Rate %]
VAR _company = [Company Attrition Rate %]
VAR _bar = ROUND ( MIN ( DIVIDE ( _rate, 0.45 ), 1 ) * 110, 0 )
VAR _mark = ROUND ( MIN ( DIVIDE ( _company, 0.45 ), 1 ) * 110, 0 )
VAR _fill = IF ( _rate > _company, "%23DC2626", "%232563EB" )
RETURN
    IF (
        NOT ISBLANK ( _rate ),
        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='14'><rect x='0' y='3' width='110' height='8' rx='4' fill='%23E5E7EB'/><rect x='0' y='3' width='"
            & _bar & "' height='8' rx='4' fill='" & _fill & "'/><rect x='" & _mark & "' y='0' width='2' height='14' fill='%230E1630'/></svg>"
    )""", None, "Attrition rate as a bar, red above the company rate, with a mark at the company rate.", category="ImageUrl")
add(F, "Risk Flag Dots SVG", """VAR _flags = SELECTEDVALUE ( Employee[Risk Flag Count] )
VAR _dots =
    CONCATENATEX (
        GENERATESERIES ( 1, 6 ),
        "<circle cx='" & ( [Value] * 12 - 6 ) & "' cy='7' r='5' fill='" & IF ( [Value] <= _flags, "%23DC2626", "%23E5E7EB" ) & "'/>",
        "",
        [Value]
    )
RETURN
    IF (
        NOT ISBLANK ( _flags ),
        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='74' height='14'>" & _dots & "</svg>"
    )""", None, "Six dots, one filled per risk flag the employee carries.", category="ImageUrl")
