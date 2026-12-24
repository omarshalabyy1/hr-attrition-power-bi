# Source data

The data is not committed and neither is its path. `analysis/source.py` reads the IBM HR Analytics Employee Attrition data (1,470 rows, 35 columns, one row per employee) and stops if it is not that file.

- Put the path of the `.xlsx` (the first sheet with the 35 columns is read) or the original Kaggle `.csv` in the variable `HR_SOURCE`, or on the first line of `data/input/source_path.txt` (gitignored).
- The Kaggle file is [IBM HR Analytics Employee Attrition](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset). A copy that reproduces all 45 README numbers checked in `powerbi/06-checks.md` is the one used for the numbers in this repo.
- Fallback only: `powerbi-kit/library/hr-attrition/HR_Employee_Data_Excel.xlsx` (sheet `Data`). Its Environment Satisfaction and Job Satisfaction counts differ, so 6 of the 45 README numbers do not reproduce from it (294 instead of 295 flagged); see `powerbi/06-checks.md`.
