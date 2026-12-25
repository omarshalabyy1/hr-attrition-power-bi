"""Write one clean CSV per model table to output/, from the IBM HR attrition source (analysis/source.py).

    python analysis/pipeline.py

Every dimension gets a surrogate integer key. The script stops if a key repeats or is missing, a total differs from the source, or the
bridge disagrees with the flag count, so Power BI never loads a broken table. Row counts and control totals go to numbers.json at the repo root.
The source has no date, so there is no Date table and no Unknown member (no key is ever missing).
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import EDUCATION_ORDER, load  # noqa: E402

OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
df = load().sort_values("EmployeeNumber").reset_index(drop=True)

# bands: (label, lowest value, highest value), both ends included; the same edges are in docs and in baseline.py
AGE_BANDS = [("18-25", 18, 25), ("26-35", 26, 35), ("36-45", 36, 45), ("46-55", 46, 55), ("56+", 56, 99)]
TENURE_BANDS = [("0-2", 0, 2), ("3-5", 3, 5), ("6-10", 6, 10), ("11+", 11, 99)]
INCOME_BANDS = [("<3k", 0, 2999), ("3-6k", 3000, 5999), ("6-10k", 6000, 9999), ("10k+", 10000, 999999)]
RATING_LABELS = {1: "1 Low", 2: "2 Medium", 3: "3 High", 4: "4 Very High"}
FLAGS = [  # the six rules of the README, one row per flag
    ("Overtime", "Works overtime", lambda d: d["OverTime"] == "Yes"),
    ("Single", "Marital status is Single", lambda d: d["MaritalStatus"] == "Single"),
    ("Job level 1", "Job level is 1 (entry level)", lambda d: d["JobLevel"] == 1),
    ("No stock options", "Stock option level is 0", lambda d: d["StockOptionLevel"] == 0),
    ("Two years or less at the company", "Years at the company is 2 or less", lambda d: d["YearsAtCompany"] <= 2),
    ("Low environment satisfaction", "Environment satisfaction score is 1", lambda d: d["EnvironmentSatisfaction"] == 1),
]


def need(ok, message):
    if not ok:
        raise SystemExit("pipeline stopped: " + message)


def keyed(values, name, order=None):
    """A dimension: one row per distinct value, surrogate key 1..n in the given order (alphabetical when none)."""
    values = sorted(set(values)) if order is None else order
    return pd.DataFrame({f"{name}_key": range(1, len(values) + 1), name: values})


def banded(series, bands, name):
    """Band dimension and the band key of every value; stops if a value falls in no band or in two."""
    dim = pd.DataFrame({f"{name}_key": range(1, len(bands) + 1), name: [b[0] for b in bands],
                        "lower_bound": [b[1] for b in bands], "upper_bound": [b[2] for b in bands]})
    keys = series.map(lambda v: [i for i, (_, lo, hi) in enumerate(bands, 1) if lo <= v <= hi])
    need(keys.map(len).eq(1).all(), f"a value falls in no {name} or in two")
    return dim, keys.map(lambda k: k[0])


def lookup(dim, name, series):
    m = dict(zip(dim[name], dim[f"{name}_key"]))
    keys = series.map(m)
    need(keys.notna().all(), f"a value has no key in {name}")
    return keys.astype(int)


# ---------------------------------------------------------------- dimensions
department = keyed(df["Department"], "department")
roles = df[["Department", "JobRole"]].drop_duplicates().sort_values(["Department", "JobRole"]).reset_index(drop=True)
job_role = pd.DataFrame({"job_role_key": range(1, len(roles) + 1), "department_key": lookup(department, "department", roles["Department"]).values,
                         "job_role": roles["JobRole"].values})
education_field = keyed(df["EducationField"], "education_field")
education_level = keyed(df["Education"], "education_level", EDUCATION_ORDER)
marital_status = keyed(df["MaritalStatus"], "marital_status")
business_travel = keyed(df["BusinessTravel"], "business_travel", ["Non-Travel", "Travel Rarely", "Travel Frequently"])
gender = keyed(df["Gender"], "gender")
job_level = keyed(df["JobLevel"], "job_level")
over_time = keyed(df["OverTime"], "over_time", ["No", "Yes"])
stock_option_level = keyed(df["StockOptionLevel"], "stock_option_level")
age_band, age_band_key = banded(df["Age"], AGE_BANDS, "age_band")
tenure_band, tenure_band_key = banded(df["YearsAtCompany"], TENURE_BANDS, "tenure_band")
income_band, income_band_key = banded(df["MonthlyIncome"], INCOME_BANDS, "income_band")
rating_scale = pd.DataFrame({"rating_key": [1, 2, 3, 4], "rating": [1, 2, 3, 4], "rating_label": list(RATING_LABELS.values())})
risk_flag = pd.DataFrame({"risk_flag_key": range(1, len(FLAGS) + 1), "risk_flag": [f[0] for f in FLAGS], "risk_flag_rule": [f[1] for f in FLAGS]})
for col in ["EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance", "JobInvolvement"]:
    need(set(df[col]) <= {1, 2, 3, 4}, f"{col} is outside 1 to 4")
need(df["Education"].isin(EDUCATION_ORDER).all(), "an Education value is outside the ladder")

# a role must sit in one department once the pair is the key: it does by construction; Manager appears under three departments
manager_departments = df.loc[df["JobRole"] == "Manager", "Department"].nunique()

# ---------------------------------------------------------------- fact
role_key = job_role.set_index(["department_key", "job_role"])["job_role_key"]
dep_key = lookup(department, "department", df["Department"])
flag_matrix = pd.DataFrame({name: rule(df) for name, _, rule in FLAGS})
fact = pd.DataFrame({
    "employee_key": range(1, len(df) + 1), "employee_number": df["EmployeeNumber"],
    "job_role_key": [role_key[(d, r)] for d, r in zip(dep_key, df["JobRole"])],
    "education_field_key": lookup(education_field, "education_field", df["EducationField"]),
    "education_level_key": lookup(education_level, "education_level", df["Education"]),
    "marital_status_key": lookup(marital_status, "marital_status", df["MaritalStatus"]),
    "business_travel_key": lookup(business_travel, "business_travel", df["BusinessTravel"]),
    "gender_key": lookup(gender, "gender", df["Gender"]),
    "job_level_key": lookup(job_level, "job_level", df["JobLevel"]),
    "over_time_key": lookup(over_time, "over_time", df["OverTime"]),
    "stock_option_level_key": lookup(stock_option_level, "stock_option_level", df["StockOptionLevel"]),
    "age_band_key": age_band_key.values, "tenure_band_key": tenure_band_key.values, "income_band_key": income_band_key.values,
    "environment_satisfaction_key": df["EnvironmentSatisfaction"], "job_satisfaction_key": df["JobSatisfaction"],
    "relationship_satisfaction_key": df["RelationshipSatisfaction"], "work_life_balance_key": df["WorkLifeBalance"],
    "job_involvement_key": df["JobInvolvement"],
    "attrition_flag": (df["Attrition"] == "Yes").astype(int), "risk_flag_count": flag_matrix.sum(axis=1),
    "age": df["Age"], "monthly_income": df["MonthlyIncome"], "years_at_company": df["YearsAtCompany"],
})
bridge = pd.DataFrame([(ek, fk) for ek, row in zip(fact["employee_key"], flag_matrix.itertuples(index=False))
                       for fk, hit in enumerate(row, 1) if hit], columns=["employee_key", "risk_flag_key"])

# ---------------------------------------------------------------- checks
need(fact["employee_key"].is_unique and fact["employee_number"].is_unique, "an employee key repeats")
need(not fact.isna().any().any(), "the fact has an empty cell")
need(len(fact) == 1470 and fact["attrition_flag"].sum() == (df["Attrition"] == "Yes").sum() == 237, "headcount or leavers differ from the source")
need(fact["monthly_income"].sum() == df["MonthlyIncome"].sum(), "income total differs from the source")
need(bridge.groupby("employee_key").size().reindex(fact["employee_key"], fill_value=0).values.tolist() == fact["risk_flag_count"].tolist(),
     "the bridge disagrees with the flag count")
need(not bridge.duplicated().any(), "the bridge repeats an employee and flag pair")
for name, dim, key in [("job_role", job_role, "job_role_key"), ("education_field", education_field, "education_field_key")]:
    need(dim[key].is_unique, f"{name} key repeats")
need(job_role.duplicated(["department_key", "job_role"]).sum() == 0, "a department and role pair repeats")
need(set(job_role["department_key"]) == set(department["department_key"]), "a department has no role")

# department is a column of Job Role, not a table of its own (star schema: one hop from the fact)
dim_job_role = job_role.assign(department=roles["Department"].values)[["job_role_key", "department", "job_role"]]
tables = {"fact_employee": fact, "bridge_employee_risk_flag": bridge, "dim_risk_flag": risk_flag, "dim_job_role": dim_job_role,
          "dim_education_field": education_field, "dim_education_level": education_level, "dim_marital_status": marital_status,
          "dim_business_travel": business_travel, "dim_gender": gender, "dim_job_level": job_level, "dim_over_time": over_time,
          "dim_stock_option_level": stock_option_level, "dim_age_band": age_band, "dim_tenure_band": tenure_band, "dim_income_band": income_band,
          "dim_rating_scale": rating_scale}
(OUT / "dim_department.csv").unlink(missing_ok=True)  # folded into dim_job_role
for name, t in tables.items():
    t.to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
numbers = {"source": "IBM HR Analytics Employee Attrition, 1,470 rows, 35 columns", "table_rows": {n: len(t) for n, t in tables.items()},
           "controls": {"employees": len(fact), "leavers": int(fact["attrition_flag"].sum()), "monthly_income_total": int(fact["monthly_income"].sum()),
                        "bridge_rows": len(bridge), "sum_of_flag_counts": int(fact["risk_flag_count"].sum()),
                        "manager_role_departments": int(manager_departments), "job_role_rows": len(job_role)}}
(ROOT / "numbers.json").write_text(json.dumps(numbers, indent=2) + "\n", encoding="utf-8")
print("output/: " + ", ".join(f"{n} {len(t):,}" for n, t in tables.items()))
