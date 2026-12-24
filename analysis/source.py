"""Read the IBM HR attrition source (1,470 employees, 35 columns) with the standard column names, and stop if it is not that file.

Used by analysis/baseline.py and analysis/pipeline.py. The source is not stored in this repo and its path is not committed (see data/input/README.md).
It reads the first Excel sheet that holds the 35 columns, or the original Kaggle CSV: headers are matched without spaces and case, and the three
columns the two versions write differently (Department, Education) are mapped to one set of labels, and the underscore in
Business Travel is taken out.
"""
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
# where the source is: the HR_SOURCE variable, else the first line of the gitignored data/input/source_path.txt (see data/input/README.md)
SOURCE_FILE = ROOT / "data" / "input" / "source_path.txt"

COLUMNS = ["Age", "Attrition", "BusinessTravel", "DailyRate", "Department", "DistanceFromHome", "Education", "EducationField", "EmployeeCount",
           "EmployeeNumber", "EnvironmentSatisfaction", "Gender", "HourlyRate", "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
           "MaritalStatus", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked", "Over18", "OverTime", "PercentSalaryHike", "PerformanceRating",
           "RelationshipSatisfaction", "StandardHours", "StockOptionLevel", "TotalWorkingYears", "TrainingTimesLastYear", "WorkLifeBalance",
           "YearsAtCompany", "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager"]
DEPARTMENT = {"HR": "Human Resources", "R&D": "R&D", "Research & Development": "R&D", "Sales": "Sales", "Human Resources": "Human Resources"}
EDUCATION = {1: "Below College", 2: "College", 3: "Bachelor", 4: "Master", 5: "Doctor"}  # the data dictionary of the dataset
EDUCATION_TEXT = {"High School": "Below College", "Associates Degree": "College", "Bachelor's Degree": "Bachelor", "Master's Degree": "Master",
                  "Doctoral Degree": "Doctor"}  # the labels the powerbi-kit library copy writes, mapped by rank
EDUCATION_ORDER = list(EDUCATION.values())


def source_path():
    if os.environ.get("HR_SOURCE"):
        return Path(os.environ["HR_SOURCE"])
    if SOURCE_FILE.exists():
        return Path(SOURCE_FILE.read_text(encoding="utf-8").splitlines()[0].strip())
    raise SystemExit("source not set: put the path of the IBM HR attrition .xlsx or .csv in the HR_SOURCE variable or in data/input/source_path.txt")


def load():
    path = source_path()
    if not path.exists():
        raise SystemExit(f"source not found: {path} (fix HR_SOURCE or data/input/source_path.txt)")
    norm = lambda s: str(s).replace(" ", "").replace("_", "").lower()
    if path.suffix.lower() in (".xlsx", ".xlsm"):  # the first sheet that holds all 35 columns (Data, or WA_Fn-UseC_-HR-Employee-Attriti)
        sheets = pd.read_excel(path, sheet_name=None)
        raw = next((d for d in sheets.values() if {norm(c) for c in COLUMNS} <= {norm(c) for c in d.columns}), None)
        if raw is None:
            raise SystemExit(f"source stopped: no sheet of {path.name} holds the 35 columns")
    else:
        raw = pd.read_csv(path)
    by_norm = {norm(c): c for c in raw.columns}
    missing = [c for c in COLUMNS if norm(c) not in by_norm]
    if missing:
        raise SystemExit(f"source stopped: missing columns {missing}")
    df = raw[[by_norm[norm(c)] for c in COLUMNS]].copy()
    df.columns = COLUMNS
    df["Department"] = df["Department"].map(DEPARTMENT)
    df["BusinessTravel"] = df["BusinessTravel"].str.replace("_", " ")  # Travel_Rarely -> Travel Rarely: no underscores on a slicer
    df["Education"] = df["Education"].map(EDUCATION) if df["Education"].dtype != object else df["Education"].map(EDUCATION_TEXT)
    problems = []
    if len(df) != 1470:
        problems.append(f"{len(df)} rows, expected 1,470")
    if df.isna().any().any():
        problems.append("empty cells: " + ", ".join(df.columns[df.isna().any()]))
    if not df["EmployeeNumber"].is_unique:
        problems.append("EmployeeNumber repeats")
    if set(df["Attrition"]) != {"Yes", "No"}:
        problems.append("Attrition is not Yes/No")
    if problems:
        raise SystemExit("source stopped: " + "; ".join(problems))
    return df
