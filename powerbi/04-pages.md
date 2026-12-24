# 4. Pages

Written by `build_pbip.py`. Each page is 1280 x 720 with a drawn background (sidebar, cards, KPI icon tiles); visuals sit on the cards.

## Home (`pg00Home`)

| Visual | Type | Fields |
|---|---|---|
| kpiEmployees | cardVisual | Headcount |
| kpiLeavers | cardVisual | Leavers |
| kpiAtRisk | cardVisual | High-Risk Active Employees |
| tile0Overview | actionButton |  |
| tile1Where | actionButton |  |
| tile2Why | actionButton |  |
| tile3Outliers | actionButton |  |
| tile4Who | actionButton |  |

## Overview (`pg01Overview`)

| Visual | Type | Fields |
|---|---|---|
| brandName | textbox |  |
| brandSub | textbox |  |
| footnote1 | textbox |  |
| footnote2 | textbox |  |
| nav0Home | actionButton |  |
| nav1Overview | actionButton |  |
| nav2Where | actionButton |  |
| nav3Why | actionButton |  |
| nav4Outliers | actionButton |  |
| nav5Who | actionButton |  |
| headerTitle | textbox |  |
| headerSubtitle | textbox |  |
| slicerDepartment | slicer | Department |
| slicerGender | slicer | Gender |
| kpi0Headcount | cardVisual | Headcount |
| kpi1Leavers | cardVisual | Leavers |
| kpi2Attrition | cardVisual | Attrition Rate % |
| kpi3Active | cardVisual | Active Employees |
| kpi4HighRisk | cardVisual | High-Risk Active Employees |
| barDepartment | donutChart | Department, Leavers |
| colTenure | areaChart | Tenure Band, Attrition Rate % |
| colAge | lineClusteredColumnComboChart | Age Band, Headcount, Attrition Rate % |
| barMarital | clusteredBarChart | Marital Status, Leavers |
| barGender | clusteredBarChart | Gender, Attrition Rate % |

## Where (`pg02Where`)

| Visual | Type | Fields |
|---|---|---|
| brandName | textbox |  |
| brandSub | textbox |  |
| footnote1 | textbox |  |
| footnote2 | textbox |  |
| nav0Home | actionButton |  |
| nav1Overview | actionButton |  |
| nav2Where | actionButton |  |
| nav3Why | actionButton |  |
| nav4Outliers | actionButton |  |
| nav5Who | actionButton |  |
| headerTitle | textbox |  |
| headerSubtitle | textbox |  |
| slicerDepartment | slicer | Department |
| slicerGender | slicer | Gender |
| kpi0Headcount | cardVisual | Headcount |
| kpi1Leavers | cardVisual | Leavers |
| kpi2Attrition | cardVisual | Attrition Rate % |
| kpi3Company | cardVisual | Company Attrition Rate % |
| barJobRole | clusteredBarChart | Job Role, Attrition Rate % |
| barEducationField | treemap | Education Field, Leavers |
| barTravel | columnChart | Business Travel, Attrition Rate % |
| tbRoles | tableEx | Department, Job Role, Headcount, Leavers, Attrition Rate %, Attrition Bar SVG |

## Why (`pg03Why`)

| Visual | Type | Fields |
|---|---|---|
| brandName | textbox |  |
| brandSub | textbox |  |
| footnote1 | textbox |  |
| footnote2 | textbox |  |
| nav0Home | actionButton |  |
| nav1Overview | actionButton |  |
| nav2Where | actionButton |  |
| nav3Why | actionButton |  |
| nav4Outliers | actionButton |  |
| nav5Who | actionButton |  |
| headerTitle | textbox |  |
| headerSubtitle | textbox |  |
| slicerDepartment | slicer | Department |
| slicerGender | slicer | Gender |
| kpi0Overtime | cardVisual | Overtime Attrition Rate % |
| kpi1No | cardVisual | No Overtime Attrition Rate % |
| kpi2Income | cardVisual | Income Gap Stayers vs Leavers |
| kpi3Early | cardVisual | Early Tenure Leavers % |
| kpi4Attrition | cardVisual | Attrition Rate % |
| colJobLevel | lineChart | Job Level, Attrition Rate % |
| colIncomeBand | columnChart | Income Band, Attrition Rate % |
| colStock | lineClusteredColumnComboChart | Stock Option Level, Headcount, Attrition Rate % |
| colEnvironment | areaChart | Rating Label, Environment Satisfaction Attrition % |
| mxOvertimeLevel | pivotTable | Job Level, Attrition Rate %, Over Time |

## Outliers (`pg04Outliers`)

| Visual | Type | Fields |
|---|---|---|
| brandName | textbox |  |
| brandSub | textbox |  |
| footnote1 | textbox |  |
| footnote2 | textbox |  |
| nav0Home | actionButton |  |
| nav1Overview | actionButton |  |
| nav2Where | actionButton |  |
| nav3Why | actionButton |  |
| nav4Outliers | actionButton |  |
| nav5Who | actionButton |  |
| headerTitle | textbox |  |
| headerSubtitle | textbox |  |
| slicerDepartment | slicer | Department |
| slicerGender | slicer | Gender |
| kpi0Income | cardVisual | Income Outlier Threshold |
| kpi1Income | cardVisual | Income Outliers Count |
| kpi2Income | cardVisual | Income Outliers Attrition % |
| kpi3Tenure | cardVisual | Tenure Outliers Count |
| kpi4Tenure | cardVisual | Tenure Outliers Attrition % |
| scIncomeTenure | scatterChart | Employee Number, Average Years At Company, Average Monthly Income |
| colInvolvement | lineChart | Rating Label, Job Involvement Attrition % |
| mxRatings | pivotTable | Rating Label, Environment Satisfaction Attrition %, Job Satisfaction Attrition %, Relationship Satisfaction Attrition %, Work Life Balance Attrition %, Job Involvement Attrition % |
| barEducationLevel | donutChart | Education Level, Leavers |

## Who is next (`pg05WhoIsNext`)

| Visual | Type | Fields |
|---|---|---|
| brandName | textbox |  |
| brandSub | textbox |  |
| footnote1 | textbox |  |
| footnote2 | textbox |  |
| nav0Home | actionButton |  |
| nav1Overview | actionButton |  |
| nav2Where | actionButton |  |
| nav3Why | actionButton |  |
| nav4Outliers | actionButton |  |
| nav5Who | actionButton |  |
| headerTitle | textbox |  |
| headerSubtitle | textbox |  |
| slicerDepartment | slicer | Department |
| slicerGender | slicer | Gender |
| kpi0HighRisk | cardVisual | High-Risk Active Employees |
| kpi1HighRisk | cardVisual | High-Risk Employees |
| kpi2HighRisk | cardVisual | High-Risk Attrition % |
| kpi3Attrition | cardVisual | Attrition Rate % |
| colFlagCount | lineClusteredColumnComboChart | Risk Flag Count, Headcount, Attrition Rate % |
| tbFlags | tableEx | Risk Flag, Headcount, Leavers, Attrition Rate %, Attrition Bar SVG |
| tbCallList | tableEx | Employee Number, Department, Job Role, Job Level, Monthly Income, Years At Company, Risk Flag Count, Risk Flag Dots SVG |
