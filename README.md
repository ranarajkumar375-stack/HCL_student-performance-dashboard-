# Project #12: Student Performance and Attendance Dashboard

**Domain:** HR and Education  
**Submitted By:** Raj kumar Rana | **Section / Branch:** CSE - AIML (B.Tech 2nd Year) | **Roll No.:** `2503215300148` | **Admission No.:** `2025b15310040`  
**GitHub Repository:** https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-  
**Live Deployed App:** https://v8a2hes9vx36zr7ouwho9s.streamlit.app/  
**Tech Stack:** Python (`pandas`, `numpy`, `matplotlib`, `altair`, `streamlit`, `pytest`), SQLite 3, Oracle SQL & PL/SQL, Power BI Desktop (`.pbip` / `.pbix`)

---

## Project Overview
An end-to-end academic analytics solution that consolidates fragmented student, subject, attendance, and examination records into a validated 4-table star schema, executes analytical SQL and Oracle PL/SQL grading procedures, and delivers an interactive 4-page Power BI Desktop dashboard (plus a Jupyter notebook and Streamlit companion app).

---

## Problem Statement
Academic institutions often struggle to monitor student outcomes effectively because examination marks, attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive visualizations to consolidate academic data and support timely student intervention.

---

## Objectives
1. **Data Consolidation & Quality:** Clean and integrate 100% of raw student, attendance, subject, and exam records into a validated star schema with zero duplicate `(student_id, subject_id)` entries.
2. **Attendance Compliance Monitoring:** Flag 100% of records below `75%` attendance (`Defaulter <75%`) and quantify defaulter rates by department and semester.
3. **Academic & Statistical Analysis:** Compute overall/department pass rates, tie-aware subject toppers (`DENSE_RANK()` / `RANKX(..., DESC, DENSE)`), semester trends (`LAG()`), and Pearson correlation between attendance % and exam marks.
4. **Interactive Dashboard Delivery:** Deliver a 4-page Power BI Desktop report with synchronized slicers and Student Detail drill-through.

---

## Key Features
- **Automated Data Cleaning (`src/02_clean_data.py`):** Fixes casing/whitespace, deduplicates records, flags `'AB'`/NULL marks (`is_absent=1`, `total_marks=0`), clips out-of-range scores (`[0, 100]`), and logs row counts in `reports/data_quality_log.csv`.
- **Oracle PL/SQL & SQLite Analytics (`sql/`):** Stored procedure `sp_calculate_student_grades` (enforcing `<75%` `'DT'` detention + `DENSE_RANK()` subject ranking) and 7 analytical queries verified on SQLite.
- **4-Page Power BI Dashboard (`app/Student_Performance_Dashboard.pbix` & `.pbip`):**
  1. **Executive Overview** (5 KPIs, Semester Pass Rate Trend, Department Avg Marks with per-department colors)
  2. **Subject Performance & Toppers** (Stacked Pass/Fail Bar Chart + expandable Toppers Matrix with `Student Subject Rank <= 3`)
  3. **Attendance Defaulters <75%** (Defaulter Action Table + Attendance vs. Marks Scatter Plot with `75%` cutoff line)
  4. **Student Detail** (Drill-through on `dim_student[student_id]`, Back button, Profile card, KPIs, Subject Breakdown)
- **Synchronized Slicers:** Department, Semester, Subject (with Search), and Attendance Status synced across Pages 1–3.

---

## Technologies Used
- **Python:** `pandas`, `numpy`, `matplotlib`, `streamlit`, `altair`, `jupyter`, `nbformat`, `nbclient`, `ipykernel`, `python-pptx`
- **Databases & SQL:** Oracle SQL / PL/SQL (`sql/oracle_schema_and_plsql.sql`), SQLite (`sql/schema.sql`, `data/student_analytics.db`)
- **BI & Modeling:** Microsoft Power BI Desktop (`.pbip` TMDL + PBIR and `.pbix`), draw.io (`docs/ER_Diagram.png`)

---

## Dataset Information & Anti-Plagiarism Note
All datasets in `data/raw/` and `data/clean/` are **100% original synthetic Indian B.Tech data** generated deterministically via `src/01_generate_data.py` with random seed **`948271`**:
- `dim_student.csv`: **600** students (`150` per department: `CSE`, `ECE`, `ME`, `IT`; `25` per dept per semester across Semesters `1`–`6`)
- `dim_subject.csv`: **96** B.Tech subjects (`4` per dept per semester)
- `dim_semester.csv`: **6** semesters (`Semester 1`–`Semester 6`)
- `fact_student_performance.csv`: **2,400** cleaned, merged student–subject records

### Data Quality Remediation (`reports/data_quality_log.csv`)
- Fixed **102** inconsistent department casing/whitespace rows (`'cse'`, `'CSE '`, etc.)
- Dropped **25** duplicate attendance rows and **25** duplicate exam mark rows
- Flagged **50** absent (`'AB'`/NULL) marks (`is_absent=1`, `total_marks=0`) without dropping students
- Clipped **24** out-of-range marks (`<0` or `>100`) to `[0, 100]`
- Flagged **694** below-75% attendance records (`290` unique students)

---

## KPI Descriptions & Verified Results (`reports/kpis.json`)
| KPI | Verified Value | Description |
| :--- | :--- | :--- |
| **Total Students** | `600` | `DISTINCTCOUNT(fact_student_performance[student_id])` |
| **Total Exam Records** | `2400` | Total merged student–subject enrollments |
| **Overall Pass Rate %** | `97.0%` | Share of records with `pass_status = "Pass"` (`2,328 / 2,400`) |
| **Average Attendance %** | `80.84%` | Mean `attendance_pct` across all 2,400 records |
| **Low-Attendance Defaulter Count (<75%)** | `694` | Records with `attendance_pct < 75.0` (`290` unique students) |
| **Top Performing Department** | `CSE (97.33% pass, 70.77 avg marks)` | Highest pass rate (tie-breaker: average marks) |
| **Highest-Fail Subject** | `ECE401 - Communication Systems (20.00% fail rate)` | Highest subject failure rate (`5/25` failed, `4/25` absent) |
| **Pearson Correlation (Attendance % vs Marks)** | `0.4999` | Computed on non-absent records (`is_absent == 0`) |

---

## Complete Folder Structure

```text
student-performance-dashboard/
├── .gitignore
├── README.md
├── requirements.txt
├── app/
│   ├── Student_Performance_Dashboard.pbip      # Editable Power BI Project (TMDL + PBIR)
│   ├── Student_Performance_Dashboard.pbix      # Saved Power BI Desktop report
│   ├── Student_Performance_Dashboard.Report/   # PBIR 4-page report definition
│   ├── Student_Performance_Dashboard.SemanticModel/ # TMDL semantic model & 7 DAX measures
│   └── streamlit_app.py                        # Companion Streamlit web dashboard
├── data/
│   ├── raw/                                    # Raw synthetic CSVs (seed 948271)
│   └── clean/                                  # Star-schema CSVs (dim_* & fact_*)
├── docs/
│   ├── 01_Synopsis.md                          # Project synopsis
│   ├── 02_SRS.md                               # 22-section Software Requirements Specification
│   ├── 03_Report.md                            # Comprehensive final project report
│   ├── Data_Dictionary.csv                     # Excel-ready data dictionary
│   ├── Demo_Video_Script.md                    # Step-by-step demo recording script
│   ├── ER_Diagram.md                           # Star schema & draw.io guide
│   ├── ER_Diagram.png                          # ER / Star Schema diagram
│   ├── Final_Deliverables_Checklist.md         # HCL Project #12 audit checklist
│   ├── Insights_Summary.md                     # Verified insights & recommendations
│   ├── PowerBI_Guide.md                        # Power BI import, DAX & 4-page blueprint
│   ├── Student_Performance_Presentation.pptx   # 12-slide project presentation
│   └── screenshots/                            # Power BI Desktop screenshots (Pages 1–4)
├── notebooks/
│   └── Analysis.ipynb                          # Executed Jupyter Notebook with inline charts
├── reports/
│   ├── charts/                                 # 4 matplotlib PNG charts
│   ├── sql_outputs/                            # 7 exported SQL query CSVs
│   ├── data_quality_log.csv
│   ├── hand_check_20_students.csv              # 20-student manual audit sample
│   ├── kpis.json
│   └── test_results.csv                        # Automated test results (6/6 PASS)
├── sql/
│   ├── oracle_schema_and_plsql.sql             # Oracle DDL + sp_calculate_student_grades
│   ├── queries.sql                             # 7 analytical SQL queries
│   └── schema.sql                              # SQLite star-schema DDL
├── src/
│   ├── 01_generate_data.py
│   ├── 02_clean_data.py
│   ├── 03_load_sql.py
│   ├── 04_analysis_charts.py
│   └── 05_generate_ppt.py
└── tests/
    └── test_pipeline.py
```

---

## Setup & Execution Instructions

### 1. Python Installation
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Execute Python Scripts (End-to-End Pipeline)
```powershell
python src/01_generate_data.py     # Generate raw CSVs in data/raw/
python src/02_clean_data.py        # Clean & export star-schema CSVs to data/clean/
python src/03_load_sql.py          # Build data/student_analytics.db & run 7 SQL queries
python src/04_analysis_charts.py   # Compute KPIs, 4 PNG charts & 20-student hand-check
python src/05_generate_ppt.py      # Build docs/Student_Performance_Presentation.pptx
```

### 3. Run the Jupyter Notebook
```powershell
jupyter notebook notebooks/Analysis.ipynb
```

### 4. Oracle SQL & PL/SQL Execution
- **Local Verification (SQLite):** Already automated via `python src/03_load_sql.py` using `sql/schema.sql` and `sql/queries.sql`.
- **Oracle Database Execution:** Run `sql/oracle_schema_and_plsql.sql` in Oracle SQL*Plus / SQL Developer, load the `data/clean/` CSVs, and execute:
  ```sql
  EXEC sp_calculate_student_grades;
  ```

### 5. Power BI Dashboard
- Open `app/Student_Performance_Dashboard.pbix` (or `app/Student_Performance_Dashboard.pbip`) in **Microsoft Power BI Desktop**.
- Click **Refresh** if needed to reload `data/clean/*.csv`, or follow `docs/PowerBI_Guide.md` for full DAX and layout details.
- *(Optional)* Launch the Streamlit companion app: `streamlit run app/streamlit_app.py`.

---

## Screenshots & Previews

### ER / Star Schema Diagram (`docs/ER_Diagram.png`)
![ER Diagram](docs/ER_Diagram.png)

### Power BI Dashboard (`docs/screenshots/`)
| Page 1: Executive Overview | Page 2: Subject Performance & Toppers |
| :---: | :---: |
| ![Executive Overview](docs/screenshots/p1_executive_overview.jpg) | ![Subject Performance](docs/screenshots/p2_subject_performance.jpg) |
| **Page 3: Attendance Defaulters `<75%`** | **Page 4: Student Detail (Drill-Through)** |
| ![Attendance Defaulters](docs/screenshots/p3_attendance_defaulters.jpg) | ![Student Detail](docs/screenshots/p4_student_detail.jpg) |

---

## Testing Information
Run the automated integrity and reconciliation suite:
```powershell
python tests/test_pipeline.py
```
Verified **6/6 PASS** in `reports/test_results.csv` (`T1`–`T6`: zero duplicate keys, zero null IDs, `[0, 100]` range checks, Python–SQL pass rate match at `97.0%`, 100% FK integrity, and `20/20` manual grade & `<75%` detention match in `reports/hand_check_20_students.csv`).

---

## Key Assumptions & AI Usage Disclosure
- **Pass Criterion:** `is_absent == 0` and `total_marks >= 40` (`sp_calculate_student_grades` in Oracle additionally enforces `'DT'` / `'Fail'` for `<75%` attendance).
- **Pearson Correlation (`0.4999`):** Computed on non-absent records (`is_absent == 0`).
- **AI Usage Disclosure:** AI assistance was used to structure documentation, boilerplate code, SQL templates, PBIP definitions, and tests; all scripts, SQL queries, charts, Power BI visuals, and the 20-student audit were verified locally.

---

## Future Scope & Project Links
- **Future Scope:** Live ERP/LMS database integration, automated mid-semester attendance email/SMS alerts, and predictive student risk modeling.
- **Demo Video:** `[Pending — Record using docs/Demo_Video_Script.md and add link here]`
- **Power BI File:** [`app/Student_Performance_Dashboard.pbix`](app/Student_Performance_Dashboard.pbix)
- **Live Deployed App:** https://v8a2hes9vx36zr7ouwho9s.streamlit.app/
- **GitHub Repository:** https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-
