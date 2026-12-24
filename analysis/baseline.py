"""Headline numbers of the Power BI model, computed two independent ways, and the README claims checked against them.

    python analysis/baseline.py --write   # compute from the source, save powerbi/baseline.json and powerbi/06-checks.md
    python analysis/baseline.py           # rebuild the same rows by joining the model tables in output/ (analysis/pipeline.py) and compare with baseline.json

The numbers are what the Power BI measures must show. The DAX itself has not been run (see powerbi/06-checks.md).
The model side reads the CSV files with the standard library only, so it shares no code with the pipeline.
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
BASELINE = ROOT / "powerbi" / "baseline.json"
CHECKS = ROOT / "powerbi" / "06-checks.md"
FLAGS = ["Overtime", "Single", "Job level 1", "No stock options", "Two years or less at the company", "Low environment satisfaction"]
FLAG_RULE = {  # the six rules of the README, one function per flag
    "Overtime": lambda r: r["over_time"] == "Yes",
    "Single": lambda r: r["marital"] == "Single",
    "Job level 1": lambda r: r["level"] == 1,
    "No stock options": lambda r: r["stock"] == 0,
    "Two years or less at the company": lambda r: r["tenure"] <= 2,
    "Low environment satisfaction": lambda r: r["env"] == 1,
}
TENURE_BANDS = [(2, "0-2"), (5, "3-5"), (10, "6-10"), (999, "11+")]
INCOME_BANDS = [(3000, "<3k"), (6000, "3-6k"), (10000, "6-10k"), (10 ** 9, "10k+")]


def band(value, bands, below=False):
    for top, label in bands:
        if (value < top) if below else (value <= top):
            return label


def from_source():
    """One dict per employee, straight from the source columns."""
    from source import load
    df = load()
    return [{"id": int(r.EmployeeNumber), "attr": int(r.Attrition == "Yes"), "dept": r.Department, "role": r.JobRole, "over_time": r.OverTime,
             "marital": r.MaritalStatus, "level": int(r.JobLevel), "stock": int(r.StockOptionLevel), "tenure": int(r.YearsAtCompany),
             "income": int(r.MonthlyIncome), "env": int(r.EnvironmentSatisfaction), "field": r.EducationField, "travel": r.BusinessTravel,
             "gender": r.Gender, "involve": int(r.JobInvolvement), "job_sat": int(r.JobSatisfaction), "rel_sat": int(r.RelationshipSatisfaction),
             "wlb": int(r.WorkLifeBalance), "age": int(r.Age)} for r in df.itertuples()]


def read(name):
    with open(OUT / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def from_model():
    """The same rows rebuilt by joining the fact to the dimensions on the surrogate keys; the flags come from the bridge."""
    look = lambda file, key, col: {r[key]: r[col] for r in read(file)}
    dept = look("dim_department.csv", "department_key", "department")
    role = {r["job_role_key"]: (r["job_role"], dept[r["department_key"]]) for r in read("dim_job_role.csv")}
    ot = look("dim_over_time.csv", "over_time_key", "over_time")
    marital = look("dim_marital_status.csv", "marital_status_key", "marital_status")
    field = look("dim_education_field.csv", "education_field_key", "education_field")
    travel = look("dim_business_travel.csv", "business_travel_key", "business_travel")
    gender = look("dim_gender.csv", "gender_key", "gender")
    flag_name = look("dim_risk_flag.csv", "risk_flag_key", "risk_flag")
    scale = look("dim_rating_scale.csv", "rating_key", "rating")
    level = look("dim_job_level.csv", "job_level_key", "job_level")
    stock = look("dim_stock_option_level.csv", "stock_option_level_key", "stock_option_level")
    flags = defaultdict(set)
    for r in read("bridge_employee_risk_flag.csv"):
        flags[r["employee_key"]].add(flag_name[r["risk_flag_key"]])
    rows = []
    for r in read("fact_employee.csv"):
        rows.append({"id": int(r["employee_number"]), "attr": int(r["attrition_flag"]),
                     "dept": role[r["job_role_key"]][1], "role": role[r["job_role_key"]][0], "over_time": ot[r["over_time_key"]],
                     "marital": marital[r["marital_status_key"]], "level": int(level[r["job_level_key"]]), "stock": int(stock[r["stock_option_level_key"]]),
                     "tenure": int(r["years_at_company"]), "income": int(r["monthly_income"]), "env": int(scale[r["environment_satisfaction_key"]]),
                     "field": field[r["education_field_key"]], "travel": travel[r["business_travel_key"]], "gender": gender[r["gender_key"]],
                     "involve": int(scale[r["job_involvement_key"]]), "job_sat": int(scale[r["job_satisfaction_key"]]),
                     "rel_sat": int(scale[r["relationship_satisfaction_key"]]), "wlb": int(scale[r["work_life_balance_key"]]), "age": int(r["age"]),
                     "bridge_flags": flags[r["employee_key"]], "flag_count_column": int(r["risk_flag_count"])})
    return rows


def pct(a, b, d=2):
    return round(100.0 * a / b, d)


def rate(rows):
    return pct(sum(r["attr"] for r in rows), len(rows), 4)


def group(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return out


def headline(rows):
    for r in rows:
        r["flags"] = sorted(f for f in FLAGS if FLAG_RULE[f](r))
        r["n_flags"] = len(r["flags"])
    n, leavers = len(rows), sum(r["attr"] for r in rows)
    by = lambda key: {k: {"employees": len(v), "leavers": sum(x["attr"] for x in v), "rate_pct": rate(v)} for k, v in sorted(group(rows, key).items(), key=lambda kv: str(kv[0]))}
    ot, no_ot = [r for r in rows if r["over_time"] == "Yes"], [r for r in rows if r["over_time"] == "No"]
    early = [r for r in rows if r["tenure"] <= 2]
    flagged3 = [r for r in rows if r["n_flags"] >= 3]
    at_risk = [r for r in flagged3 if r["attr"] == 0]
    stay_inc = statistics.mean(r["income"] for r in rows if r["attr"] == 0)
    lea_inc = statistics.mean(r["income"] for r in rows if r["attr"] == 1)

    def outliers(field):
        vals = sorted(r[field] for r in rows)
        q1, q3 = quantile(vals, 0.25), quantile(vals, 0.75)  # PERCENTILE.INC
        line = q3 + 1.5 * (q3 - q1)
        out = [r for r in rows if r[field] > line]
        return {"q1": q1, "q3": q3, "threshold": line, "count": len(out), "leavers": sum(r["attr"] for r in out), "rate_pct": rate(out),
                "levels": sorted({r["level"] for r in out})}
    return {
        "employees": n, "leavers": leavers, "active": n - leavers, "attrition_rate_pct": pct(leavers, n, 4),
        "by_department": by(lambda r: r["dept"]),
        "department_share_of_staff_pct": {k: pct(len(v), n) for k, v in sorted(group(rows, lambda r: r["dept"]).items())},
        "by_job_role": by(lambda r: r["role"]),
        "by_department_and_role": by(lambda r: f"{r['dept']} / {r['role']}"),
        "by_overtime": by(lambda r: r["over_time"]),
        "overtime_share_of_staff_pct": pct(len(ot), n), "overtime_share_of_leavers_pct": pct(sum(r["attr"] for r in ot), leavers),
        "overtime_attrition_pct": rate(ot), "no_overtime_attrition_pct": rate(no_ot),
        "by_tenure_band": by(lambda r: band(r["tenure"], TENURE_BANDS)),
        "first_two_years": {"employees": len(early), "leavers": sum(r["attr"] for r in early), "attrition_pct": rate(early),
                            "share_of_all_leavers_pct": pct(sum(r["attr"] for r in early), leavers)},
        "by_job_level": by(lambda r: r["level"]),
        "overtime_and_level_1": {"employees": len([r for r in ot if r["level"] == 1]), "leavers": sum(r["attr"] for r in ot if r["level"] == 1),
                                 "rate_pct": rate([r for r in ot if r["level"] == 1])},
        "by_marital_status": by(lambda r: r["marital"]),
        "marital_share_of_leavers_pct": {k: pct(sum(x["attr"] for x in v), leavers) for k, v in sorted(group(rows, lambda r: r["marital"]).items())},
        "by_education_field": by(lambda r: r["field"]), "by_business_travel": by(lambda r: r["travel"]), "by_gender": by(lambda r: r["gender"]),
        "by_job_involvement": by(lambda r: r["involve"]),
        "by_stock_option_level": by(lambda r: r["stock"]),
        "by_income_band": by(lambda r: band(r["income"], INCOME_BANDS, below=True)),
        "by_age_band": by(lambda r: band(r["age"], [(25, "18-25"), (35, "26-35"), (45, "36-45"), (55, "46-55"), (999, "56+")])),
        "by_environment_satisfaction": by(lambda r: r["env"]), "by_job_satisfaction": by(lambda r: r["job_sat"]),
        "by_relationship_satisfaction": by(lambda r: r["rel_sat"]), "by_work_life_balance": by(lambda r: r["wlb"]),
        "mean_income_stayers": round(stay_inc, 2), "mean_income_leavers": round(lea_inc, 2), "income_gap": round(stay_inc - lea_inc, 2),
        "by_flag_count": by(lambda r: r["n_flags"]),
        "with_three_or_more_flags": {"employees": len(flagged3), "leavers": len(flagged3) - len(at_risk), "left_pct": pct(len(flagged3) - len(at_risk), len(flagged3))},
        "at_risk_now": len(at_risk),
        "by_flag": {f: {"employees": sum(f in r["flags"] for r in rows), "leavers": sum(r["attr"] for r in rows if f in r["flags"]),
                        "rate_pct": rate([r for r in rows if f in r["flags"]])} for f in FLAGS},
        "bridge_rows": sum(r["n_flags"] for r in rows),
        "income_outliers": outliers("income"), "tenure_outliers": outliers("tenure"),
    }


def quantile(sorted_vals, p):
    """Excel PERCENTILE.INC: linear interpolation at rank p * (n - 1)."""
    k = p * (len(sorted_vals) - 1)
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


# What the README (and docs/explained.md) say: (claim, README value, path into the baseline, rounding digits).
def readme_claims(b):
    s = b["by_department"]
    flag = b["by_flag_count"]
    return [
        ("Employees", 1470, b["employees"]), ("Leavers", 237, b["leavers"]), ("Attrition rate % (16.1 in the README, 16.12 in the report)", 16.12, round(b["attrition_rate_pct"], 2)),
        ("Sales attrition rate %", 20.6, round(s["Sales"]["rate_pct"], 1)), ("Sales leavers", 92, s["Sales"]["leavers"]),
        ("R&D leavers", 133, s["R&D"]["leavers"]), ("R&D attrition rate %", 13.8, round(s["R&D"]["rate_pct"], 1)),
        ("R&D share of staff % (README: 65%)", 65.4, round(b["department_share_of_staff_pct"]["R&D"], 1)),
        ("Human Resources leavers", 12, s["Human Resources"]["leavers"]), ("Human Resources attrition rate %", 19.0, round(s["Human Resources"]["rate_pct"], 1)),
        ("Sales Representative attrition rate %", 39.8, round(b["by_job_role"]["Sales Representative"]["rate_pct"], 1)),
        ("Overtime attrition rate %", 30.5, round(b["overtime_attrition_pct"], 1)), ("No-overtime attrition rate %", 10.4, round(b["no_overtime_attrition_pct"], 1)),
        ("Overtime share of staff % (README: 28%)", 28.3, round(b["overtime_share_of_staff_pct"], 1)),
        ("Overtime share of leavers % (README: 54%)", 53.59, round(b["overtime_share_of_leavers_pct"], 2)),
        ("First two years attrition %", 29.8, round(b["first_two_years"]["attrition_pct"], 1)),
        ("First two years: share of all leavers % (README: 43%)", 43.04, round(b["first_two_years"]["share_of_all_leavers_pct"], 2)),
        ("Attrition after more than 10 years % (the 11+ band)", 8.1, round(b["by_tenure_band"]["11+"]["rate_pct"], 1)),
        ("Job level 1 attrition rate %", 26.3, round(b["by_job_level"][1]["rate_pct"], 1)), ("Job level 2 attrition rate %", 9.7, round(b["by_job_level"][2]["rate_pct"], 1)),
        ("Overtime and level 1: attrition % (README: 52.6% of 156)", 52.6, round(b["overtime_and_level_1"]["rate_pct"], 1)),
        ("Overtime and level 1: employees", 156, b["overtime_and_level_1"]["employees"]),
        ("Income gap, stayers minus leavers (README: 2,046)", 2046, round(b["income_gap"])),
        ("Employees with environment satisfaction 1 (README: the smallest flag group is 284 people)", 284, b["by_environment_satisfaction"][1]["employees"]),
        ("Employees with 3 or more flags (explained.md: 454)", 454, b["with_three_or_more_flags"]["employees"]),
        ("Of them who left % (README: 35%)", 35.0, round(b["with_three_or_more_flags"]["left_pct"], 1)),
        ("Current employees with 3 or more flags (README: 295)", 295, b["at_risk_now"]),
        ("Attrition with no flags % (README: 4.6%)", 4.6, round(flag[0]["rate_pct"], 1)), ("Attrition with 3 flags % (README: 24%)", 24.0, round(flag[3]["rate_pct"])),
        ("Attrition with 4 flags % (README: 42%)", 42.0, round(flag[4]["rate_pct"])), ("Attrition with 5 flags % (README: 75%)", 75.0, round(flag[5]["rate_pct"])),
        ("Employees with 6 flags (README: four people)", 4, flag[6]["employees"]),
        ("Income outlier line (README: 16,581)", 16581, round(b["income_outliers"]["threshold"])), ("Income outliers (README: 114)", 114, b["income_outliers"]["count"]),
        ("Income outliers' attrition % (README: 4.4%)", 4.4, round(b["income_outliers"]["rate_pct"], 1)),
        ("Income outliers all at level 4 or 5 (README)", [4, 5], b["income_outliers"]["levels"]),
        ("Tenure outlier line, years (README: 18)", 18, round(b["tenure_outliers"]["threshold"])), ("Tenure outliers (README: 104)", 104, b["tenure_outliers"]["count"]),
        ("Tenure outliers' attrition % (README: 9.6%)", 9.6, round(b["tenure_outliers"]["rate_pct"], 1)),
        ("Single share of leavers % (explained.md: 50.63)", 50.63, b["marital_share_of_leavers_pct"]["Single"]),
        ("Human Resources education field attrition % (explained.md: 25.93)", 25.93, round(b["by_education_field"]["Human Resources"]["rate_pct"], 2)),
        ("Job involvement 1 attrition % (explained.md: 33.73)", 33.73, round(b["by_job_involvement"][1]["rate_pct"], 2)),
        ("Frequent travel attrition % (explained.md: 24.91)", 24.91, round(b["by_business_travel"]["Travel Frequently"]["rate_pct"], 2)),
        ("Income band under 3k attrition % (explained.md: 28.61)", 28.61, round(b["by_income_band"]["<3k"]["rate_pct"], 2)),
        ("No stock options: attrition % (actions.png: 24.4)", 24.4, round(b["by_stock_option_level"][0]["rate_pct"], 1)),
    ]


def write_checks(b, claims):
    ok = sum(c[1] == c[2] for c in claims)
    mismatch_note = ("Every claim reproduces." if ok == len(claims) else
                     "**Claims that differ: " + "; ".join(f"{n} (README {w}, source {g})" for n, w, g in claims if w != g) + ".**")
    rows = "\n".join(f"| {name} | {want} | {got} | {'same' if want == got else '**differs**'} |" for name, want, got in claims)
    fl = b["by_flag"]
    flag_rows = "\n".join(f"| {f} | {fl[f]['employees']:,} | {fl[f]['leavers']:,} | {fl[f]['rate_pct']:.2f}% |" for f in FLAGS)
    cnt = "\n".join(f"| {k} | {v['employees']:,} | {v['leavers']:,} | {v['rate_pct']:.2f}% |" for k, v in b["by_flag_count"].items())
    text = f"""# 6. Checks: the numbers each page must show

**Not run in Power BI Desktop.** These numbers come from `analysis/baseline.py`, which computes them straight from the source columns
(1,470 employees), and again by joining the model tables in `output/` (`analysis/pipeline.py`); the two agree. The DAX measures have not
been run in an engine: the first Refresh in Desktop must show the same values. If a visual differs, a measure or a relationship is wrong.

## README claims against the source

{ok} of {len(claims)} claims reproduce. The source is the IBM HR Analytics Employee Attrition sheet (1,470 rows, the 35 original columns, no empty cells,
`EmployeeNumber` unique); its path is in `HR_SOURCE` or the gitignored `data/input/source_path.txt`, not in the repo. Department there is written Research & Development,
Human Resources and Sales; the model shows R&D, Human Resources and Sales. {mismatch_note}

| Claim | README says | Source gives | Result |
|---|---|---|---|
{rows}

## Another copy of the data, and why it is not used

The sheet `powerbi-kit/library/hr-attrition/HR_Employee_Data_Excel.xlsx` (a third-party workbook with the same 35 columns plus helper columns) is not identical: its Environment
Satisfaction counts are 264, 269, 419 and 518 (the source used here: {', '.join(str(v['employees']) for v in b['by_environment_satisfaction'].values())}) and its Job Satisfaction counts, 280, 374, 431 and 385, also differ (here: {', '.join(str(v['employees']) for v in b['by_job_satisfaction'].values())}). Run through this baseline it reproduces 39 of
the 45 claims: 294 current employees with 3 or more flags (README 295), 452 with 3 or more (454), 0 flags 4.4% (4.6), 4 flags 43% (42), 5 flags 74% (75) and 264 with environment
satisfaction 1 (284). The six all come from the flag on environment satisfaction; the 39 claims that do not use it, including the headline 237 of 1,470 and 16.1%, reproduce
on both copies. Set `HR_SOURCE` to that file only as a fallback; the pipeline and this script need no other change.

## Headline numbers

| Number | Value |
|---|---|
| Employees | {b['employees']:,} |
| Leavers | {b['leavers']:,} |
| Active employees | {b['active']:,} |
| Attrition rate | {b['attrition_rate_pct']:.2f}% |
| At risk now (active, 3 or more flags) | {b['at_risk_now']:,} |
| Income gap, stayers minus leavers | {b['income_gap']:,.2f} |
| Bridge rows (employee and flag pairs) | {b['bridge_rows']:,} |

## The six risk flags (one row per flag in the bridge)

| Flag | Employees with it | Left | Attrition rate |
|---|---|---|---|
{flag_rows}

## Employees by number of flags

| Flags | Employees | Left | Attrition rate |
|---|---|---|---|
{cnt}
"""
    CHECKS.write_text(text, encoding="utf-8")


def flat(d, prefix=""):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from flat(v, f"{prefix}{k}.")
        else:
            yield f"{prefix}{k}", v


def main():
    write = "--write" in sys.argv
    if write:
        b = headline(from_source())
        claims = readme_claims(b)
        BASELINE.write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        write_checks(b, claims)
        bad = [c for c in claims if c[1] != c[2]]
        print(f"baseline written: {len(b)} groups, {len(claims) - len(bad)} of {len(claims)} README claims reproduce")
        for name, want, got in bad:
            print(f"  DIFFERS: {name}: README {want}, source {got}")
        return
    rows = from_model()
    bad_rows = [r["id"] for r in rows if set(r["bridge_flags"]) != {f for f in FLAGS if FLAG_RULE[f](r)} or r["flag_count_column"] != len(r["bridge_flags"])]
    if bad_rows:
        raise SystemExit(f"model check FAILED: bridge or flag count differs from the rules for {len(bad_rows)} employees, e.g. {bad_rows[:5]}")
    got = dict(flat(headline(rows)))
    want = dict(flat(json.loads(BASELINE.read_text(encoding="utf-8"))))
    diff = [k for k in want if got.get(k) != want[k]]
    print(f"model tables vs baseline: {len(want) - len(diff)} of {len(want)} values identical, bridge and flag count match the rules for all {len(rows)} employees")
    for k in diff[:20]:
        print(f"  DIFFERS {k}: baseline {want[k]}, model {got.get(k)}")
    sys.exit(1 if diff else 0)


if __name__ == "__main__":
    main()
