# 1. Power Query

Written by `build_pbip.py` from the table specs. Power BI reads the clean CSV files in `output/` (`python analysis/pipeline.py`); Power Query only connects, types
and renames. All logic (keys, bands, the flag bridge) is done in the pipeline. The parameter `OutputFolder` holds the full path of the `output\` folder,
with a closing backslash. There is one query per table, so every query is a Dimension, a Fact or the Bridge; no staging query and no disabled query.

## Employee

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "fact_employee.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"employee_key", Int64.Type}, {"employee_number", Int64.Type}, {"job_role_key", Int64.Type}, {"education_field_key", Int64.Type}, {"education_level_key", Int64.Type}, {"marital_status_key", Int64.Type}, {"business_travel_key", Int64.Type}, {"gender_key", Int64.Type}, {"job_level_key", Int64.Type}, {"over_time_key", Int64.Type}, {"stock_option_level_key", Int64.Type}, {"age_band_key", Int64.Type}, {"tenure_band_key", Int64.Type}, {"income_band_key", Int64.Type}, {"environment_satisfaction_key", Int64.Type}, {"job_satisfaction_key", Int64.Type}, {"relationship_satisfaction_key", Int64.Type}, {"work_life_balance_key", Int64.Type}, {"job_involvement_key", Int64.Type}, {"attrition_flag", Int64.Type}, {"risk_flag_count", Int64.Type}, {"age", Int64.Type}, {"monthly_income", Int64.Type}, {"years_at_company", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"employee_key", "Employee Key"}, {"employee_number", "Employee Number"}, {"job_role_key", "Job Role Key"}, {"education_field_key", "Education Field Key"}, {"education_level_key", "Education Level Key"}, {"marital_status_key", "Marital Status Key"}, {"business_travel_key", "Business Travel Key"}, {"gender_key", "Gender Key"}, {"job_level_key", "Job Level Key"}, {"over_time_key", "Over Time Key"}, {"stock_option_level_key", "Stock Option Level Key"}, {"age_band_key", "Age Band Key"}, {"tenure_band_key", "Tenure Band Key"}, {"income_band_key", "Income Band Key"}, {"environment_satisfaction_key", "Environment Satisfaction Key"}, {"job_satisfaction_key", "Job Satisfaction Key"}, {"relationship_satisfaction_key", "Relationship Satisfaction Key"}, {"work_life_balance_key", "Work Life Balance Key"}, {"job_involvement_key", "Job Involvement Key"}, {"attrition_flag", "Attrition Flag"}, {"risk_flag_count", "Risk Flag Count"}, {"age", "Age"}, {"monthly_income", "Monthly Income"}, {"years_at_company", "Years At Company"}})
in
    Renamed
```

## Employee Risk Flag

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "bridge_employee_risk_flag.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"employee_key", Int64.Type}, {"risk_flag_key", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"employee_key", "Employee Key"}, {"risk_flag_key", "Risk Flag Key"}})
in
    Renamed
```

## Risk Flag

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_risk_flag.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"risk_flag_key", Int64.Type}, {"risk_flag", type text}, {"risk_flag_rule", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"risk_flag_key", "Risk Flag Key"}, {"risk_flag", "Risk Flag"}, {"risk_flag_rule", "Risk Flag Rule"}})
in
    Renamed
```

## Department

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_department.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"department_key", Int64.Type}, {"department", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"department_key", "Department Key"}, {"department", "Department"}})
in
    Renamed
```

## Job Role

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_job_role.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"job_role_key", Int64.Type}, {"department_key", Int64.Type}, {"job_role", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"job_role_key", "Job Role Key"}, {"department_key", "Department Key"}, {"job_role", "Job Role"}})
in
    Renamed
```

## Education Field

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_education_field.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"education_field_key", Int64.Type}, {"education_field", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"education_field_key", "Education Field Key"}, {"education_field", "Education Field"}})
in
    Renamed
```

## Education Level

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_education_level.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"education_level_key", Int64.Type}, {"education_level", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"education_level_key", "Education Level Key"}, {"education_level", "Education Level"}})
in
    Renamed
```

## Marital Status

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_marital_status.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"marital_status_key", Int64.Type}, {"marital_status", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"marital_status_key", "Marital Status Key"}, {"marital_status", "Marital Status"}})
in
    Renamed
```

## Business Travel

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_business_travel.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"business_travel_key", Int64.Type}, {"business_travel", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"business_travel_key", "Business Travel Key"}, {"business_travel", "Business Travel"}})
in
    Renamed
```

## Gender

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_gender.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"gender_key", Int64.Type}, {"gender", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"gender_key", "Gender Key"}, {"gender", "Gender"}})
in
    Renamed
```

## Job Level

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_job_level.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"job_level_key", Int64.Type}, {"job_level", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"job_level_key", "Job Level Key"}, {"job_level", "Job Level"}})
in
    Renamed
```

## Over Time

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_over_time.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"over_time_key", Int64.Type}, {"over_time", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"over_time_key", "Over Time Key"}, {"over_time", "Over Time"}})
in
    Renamed
```

## Stock Option Level

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_stock_option_level.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"stock_option_level_key", Int64.Type}, {"stock_option_level", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"stock_option_level_key", "Stock Option Level Key"}, {"stock_option_level", "Stock Option Level"}})
in
    Renamed
```

## Age Band

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_age_band.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"age_band_key", Int64.Type}, {"age_band", type text}, {"lower_bound", Int64.Type}, {"upper_bound", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"age_band_key", "Age Band Key"}, {"age_band", "Age Band"}, {"lower_bound", "Lower Bound"}, {"upper_bound", "Upper Bound"}})
in
    Renamed
```

## Tenure Band

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_tenure_band.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"tenure_band_key", Int64.Type}, {"tenure_band", type text}, {"lower_bound", Int64.Type}, {"upper_bound", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"tenure_band_key", "Tenure Band Key"}, {"tenure_band", "Tenure Band"}, {"lower_bound", "Lower Bound"}, {"upper_bound", "Upper Bound"}})
in
    Renamed
```

## Income Band

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_income_band.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"income_band_key", Int64.Type}, {"income_band", type text}, {"lower_bound", Int64.Type}, {"upper_bound", Int64.Type}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"income_band_key", "Income Band Key"}, {"income_band", "Income Band"}, {"lower_bound", "Lower Bound"}, {"upper_bound", "Upper Bound"}})
in
    Renamed
```

## Rating Scale

```m
let
    Source = Csv.Document(File.Contents(OutputFolder & "dim_rating_scale.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"rating_key", Int64.Type}, {"rating", Int64.Type}, {"rating_label", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"rating_key", "Rating Key"}, {"rating", "Rating"}, {"rating_label", "Rating Label"}})
in
    Renamed
```
