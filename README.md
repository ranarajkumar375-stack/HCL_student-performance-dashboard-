# Project #12: Student Performance and Attendance Dashboard

**Domain:** HR and Education  
**Tech Stack:** Python (`pandas`, `matplotlib`, `streamlit`), SQLite & Oracle SQL / PL/SQL, Power BI Desktop

---

## Problem Statement
Academic institutions often struggle to monitor student outcomes effectively because examination marks, attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive visualizations to consolidate academic data and support timely student intervention.

---

## Key Results

### Verified KPIs (from `reports/kpis.json`)
| Metric | Value |
| :--- | :--- |
| **Total Students** | `600` |
| **Total Exam Records** | `2400` |
| **Overall Pass Rate %** | `97.0%` |
| **Average Attendance %** | `80.84%` |
| **Low-Attendance Defaulter Count (<75%)** | `694` (`290` unique students) |
| **Top Performing Department** | `CSE (97.33% pass, 70.77 avg marks)` |
| **Highest-Fail Subject** | `ECE401 - Communication Systems (20.00% fail rate)` |
| **Pearson Correlation (Attendance % vs Marks)** | `0.4999` |

### Data Quality & Pipeline Verification
- **Data Quality Remediation (`reports/data_quality_log.csv`):** Fixed `102` inconsistent department casing/whitespace rows, dropped `25` duplicate attendance rows and `25` duplicate exam mark rows, flagged `50` absent (`'AB'`/NULL) marks (`is_absent=1`, `total_marks=0`), clipped `24` out-of-range marks (`<0` or `>100`) to `[0, 100]`, and flagged `694` below-75% attendance records.
- **Automated Integrity Tests (`reports/test_results.csv`):** **6/6 PASS** (`T1`–`T6`, covering uniqueness, zero nulls, `[0, 100]` range checks, Python–SQL reconciliation, star-schema referential integrity, and 20-student grade/detention hand-check verification).

---

## Complete Folder Structure

```text
student-performance-dashboard/
├── README.md
├── app/
│   └── streamlit_app.py                  # Interactive Streamlit dashboard
├── data/
│   ├── student_analytics.db              # SQLite database built from star schema
│   ├── raw/
│   │   ├── attendance.csv                # Raw attendance logs (2,425 rows)
│   │   ├── exam_marks.csv                # Raw exam marks (2,425 rows)
│   │   ├── students.csv                  # Raw student profiles (600 rows)
│   │   └── subjects.csv                  # Raw subject catalog (96 rows)
│   └── clean/
│       ├── dim_semester.csv              # Semester dimension (6 rows)
│       ├── dim_student.csv               # Cleaned student dimension (600 rows)
│       ├── dim_subject.csv               # Cleaned subject dimension (96 rows)
│       └── fact_student_performance.csv  # Cleaned merged fact table (2,400 rows)
├── docs/
│   ├── 01_Synopsis.md                    # One-page project synopsis
│   ├── 02_SRS.md                         # Software Requirements Specification
│   ├── Data_Dictionary.csv               # Complete Excel-ready data dictionary
│   ├── ER_Diagram.md                     # Star schema & draw.io guide
│   └── PowerBI_Guide.md                  # Power BI import, DAX, & 3-page blueprint
├── notebooks/
│   └── Analysis.ipynb                    # Executed end-to-end Jupyter notebook
├── reports/
│   ├── data_quality_log.csv              # Row counts for every cleaning rule
│   ├── hand_check_20_students.csv        # 20-student manual audit sample
│   ├── kpis.json                         # Verified project KPIs
│   ├── test_results.csv                  # Automated test suite results (6/6 PASS)
│   ├── charts/
│   │   ├── 01_semester_pass_trend.png
│   │   ├── 02_dept_avg_marks.png
│   │   ├── 03_attendance_vs_marks.png
│   │   └── 04_subject_fail_absent_rates.png
│   └── sql_outputs/
│       ├── q1_overall_and_dept_pass_rates.csv
│       ├── q2_low_attendance_defaulters.csv
│       ├── q3_subject_toppers_dense_rank.csv
│       ├── q4_attendance_band_vs_marks.csv
│       ├── q5_semester_trend_lag.csv
│       ├── q6_subject_absenteeism_and_failure.csv
│       └── q7_grade_audit_sample_20.csv
├── sql/
│   ├── schema.sql                        # SQLite star-schema DDL
│   ├── oracle_schema_and_plsql.sql       # Oracle SQL DDL + sp_calculate_student_grades
│   └── queries.sql                       # 7 analytical SQL queries
├── src/
│   ├── 01_generate_data.py               # Synthetic data generator (seed 948271)
│   ├── 02_clean_data.py                  # Data cleaning & star-schema builder
│   ├── 03_load_sql.py                    # SQLite loader & query exporter
│   └── 04_analysis_charts.py             # KPI calculator & matplotlib chart generator
└── tests/
    └── test_pipeline.py                  # End-to-end data integrity test suite
```

---

## How to Run in 5 Steps

1. **Create and activate a virtual environment, then install dependencies:**
   ```powershell
   uv venv .venv
   .venv\Scripts\activate
   uv pip install pandas matplotlib streamlit altair
   ```
2. **Generate raw synthetic data and clean it into star-schema CSVs:**
   ```powershell
   python src/01_generate_data.py
   python src/02_clean_data.py
   ```
3. **Build the SQLite database and execute all 7 analytical SQL queries:**
   ```powershell
   python src/03_load_sql.py
   ```
4. **Compute KPIs, generate PNG charts, and run the automated test suite:**
   ```powershell
   python src/04_analysis_charts.py
   python tests/test_pipeline.py
   ```
5. **Launch the interactive Streamlit dashboard (or build the Power BI report using `docs/PowerBI_Guide.md`):**
   ```powershell
   streamlit run app/streamlit_app.py
   ```

---

## Data Source & Anti-Plagiarism Note
All datasets in `data/raw/` and `data/clean/` are **100% original synthetic data** generated specifically for this project using `src/01_generate_data.py` with fixed random seed **`948271`**. No external Kaggle or third-party student datasets were copied, ensuring complete originality and full reproducibility.

---

## Key Assumptions
1. **Pass Criterion:** A student passes a subject if they are present (`is_absent == 0`) and achieve `total_marks >= 40` out of `100`.
2. **Attendance Detention Rule:** Students with `attendance_pct < 75.0` are flagged as `'Defaulter <75%'` (`is_defaulter = 1`); in the Oracle PL/SQL procedure (`sp_calculate_student_grades`), `<75%` attendance enforces grade `'DT'` and `pass_status = 'Fail'`.
3. **Letter Grade Scale:** `90–100: A+` (or `O` in Oracle PL/SQL), `80–89.99: A`, `70–79.99: B+`, `60–69.99: B`, `50–59.99: C`, `40–49.99: D`, `<40` or absent: `F`.
4. **Correlation Calculation:** Pearson correlation (`0.4999`) between `attendance_pct` and `total_marks` is computed on non-absent records (`is_absent == 0`) so absent `0` placeholders do not distort the linear trend.
5. **Tie-Aware Ranking:** Subject toppers are ranked using `DENSE_RANK()` (SQL) / `RANKX(..., DESC, Dense)` (Power BI) so tied highest scorers receive the same rank without gaps.

---

## AI Usage Disclosure
AI assistance was used during development to draft documentation templates, boilerplate Python/SQL/DAX code, and automated test scaffolding. All data generation, cleaning rules, SQL query executions, chart outputs, KPI reconciliations, and the 20-student manual grade audit (`reports/hand_check_20_students.csv`) were executed and verified locally.

---

## Project Links (Placeholders)
- **Demo Video:** `[Add Demo Video Link Here — e.g., Google Drive / YouTube Unlisted URL]`
- **Power BI Dashboard (`.pbix`):** `[Add Power BI .pbix File Link or Path Here — e.g., app/Student_Performance_Dashboard.pbix]`
