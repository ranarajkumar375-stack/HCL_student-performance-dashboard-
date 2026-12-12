# Final Project Report
**Project #12: Student Performance and Attendance Dashboard**  
**Domain:** HR and Education  
**Author:** B.Tech 2nd Year (Data Analytics)

---

## 1. Abstract
This report documents the design, implementation, and verification of the **Student Performance and Attendance Dashboard**—an end-to-end academic analytics pipeline built using Python (`pandas`, `matplotlib`, `streamlit`), SQLite and Oracle SQL / PL/SQL, and Power BI Desktop. Using a reproducible synthetic dataset of **600** B.Tech students across **4** departments (`CSE`, `ECE`, `ME`, `IT`), **6** semesters, and **96** subjects (**2,400** cleaned student–subject records), the system remediates real-world data-quality anomalies, models a 4-table star schema, executes 7 analytical SQL queries, and delivers interactive dashboards. Verified results show an overall pass rate of **97.0%**, average attendance of **80.84%**, **694** low-attendance defaulter records (`< 75%`) across **290** unique students, and a positive Pearson correlation of **0.4999** between attendance percentage and exam marks.

---

## 2. Problem Statement
Academic institutions often struggle to monitor student outcomes effectively because examination marks, attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive visualizations to consolidate academic data and support timely student intervention.

---

## 3. Data and Cleaning

### 3.1 Raw Dataset Overview
The raw dataset (`data/raw/`) was generated deterministically via `src/01_generate_data.py` (random seed `948271`) with realistic B.Tech subjects and injected data-quality anomalies:
- `students.csv`: **600** unique students (`150` per department, `25` per department per semester).
- `subjects.csv`: **96** subjects (`4` departments × `6` semesters × `4` subjects).
- `attendance.csv`: **2,425** rows (2,400 base + 25 exact duplicates).
- `exam_marks.csv`: **2,425** rows (2,400 base + 25 exact duplicates).

### 3.2 Data Cleaning & Quality Remediation Log (`reports/data_quality_log.csv`)
The Python cleaning pipeline (`src/02_clean_data.py`) resolved every anomaly without silently dropping valid student records, exporting 4 star-schema CSVs to `data/clean/`:

| issue | rule_applied | rows_affected |
| :--- | :--- | ---: |
| Inconsistent department casing/whitespace in students | Trimmed whitespace and converted department to uppercase | 102 |
| Inconsistent student name casing/whitespace in students | Trimmed whitespace and converted student_name to Title Case | 0 |
| Duplicate student-subject rows in attendance | Dropped exact duplicate `(student_id, subject_id)` rows keeping first | 25 |
| Duplicate student-subject rows in exam_marks | Dropped exact duplicate `(student_id, subject_id)` rows keeping first | 25 |
| Absent (`'AB'`) or NULL `total_marks` in exam_marks | Set `is_absent=1` and numeric `total_marks=0` without dropping student rows | 50 |
| Out-of-range `total_marks` (`<0` or `>100`) in exam_marks | Set `is_invalid_mark=1` and clipped `total_marks` to `[0, 100]` | 24 |
| Students below 75% attendance threshold | Flagged `is_defaulter=1` and `attendance_status='Defaulter <75%'` | 694 |

---

## 4. System Design (Star Schema & Oracle PL/SQL Grade Procedure)

### 4.1 Star Schema Architecture
The cleaned data (`data/clean/`) is structured as a star schema (`sql/schema.sql` for SQLite and `docs/ER_Diagram.md` for draw.io):
- **`fact_student_performance`** (**2,400** rows, PK: `performance_id`, unique on `(student_id, subject_id, semester)`): Stores attendance counts, `attendance_pct`, `internal_marks`, `external_marks`, `total_marks`, flags (`is_absent`, `is_invalid_mark`, `is_defaulter`), `attendance_status`, `grade`, and `pass_status`.
- **`dim_student`** (**600** rows, PK: `student_id`): Student demographics, department, semester, and batch year (`1:N` to fact).
- **`dim_subject`** (**96** rows, PK: `subject_id`): Subject title, department, semester, credits, and max marks (`1:N` to fact).
- **`dim_semester`** (**6** rows, PK: `semester`): Semester label and academic year (`1:N` to fact).

### 4.2 Oracle PL/SQL Stored Procedure (`sp_calculate_student_grades`)
In `sql/oracle_schema_and_plsql.sql`, the stored procedure `sp_calculate_student_grades` automates grading and tie-aware ranking inside Oracle:
1. **Attendance Detention Enforcement:** Any record with `attendance_pct < 75` is assigned `is_defaulter = 1`, `attendance_status = 'Defaulter <75%'`, `grade = 'DT'`, and `pass_status = 'Fail'`.
2. **Letter Grade Assignment:** Eligible present students are graded on `total_marks` (`>=90: O`, `>=80: A+`, `>=70: A`, `>=60: B+`, `>=50: B`, `>=40: C`, `<40 or is_absent=1: F`).
3. **Tie-Aware Subject Ranking:** Uses `MERGE` with `DENSE_RANK() OVER (PARTITION BY subject_id ORDER BY total_marks DESC, attendance_pct DESC)` to populate `subject_rank` so tied top scorers share the exact same rank without gaps.

---

## 5. Implementation
1. **Data Generation & Cleaning (`src/01_generate_data.py`, `src/02_clean_data.py`):** Python `pandas` pipeline producing star-schema CSVs and `reports/data_quality_log.csv`.
2. **Database & Analytical SQL (`sql/schema.sql`, `sql/queries.sql`, `src/03_load_sql.py`):** Builds `data/student_analytics.db` (SQLite) with `PRAGMA foreign_keys = ON` and exports 7 analytical query CSVs to `reports/sql_outputs/` (including `DENSE_RANK()` subject toppers, `CASE` attendance bands, and `LAG()` semester-over-semester score changes).
3. **Statistical Analysis, Charts & Notebook (`src/04_analysis_charts.py`, `notebooks/Analysis.ipynb`):** Computes `reports/kpis.json`, exports 4 `matplotlib` PNG charts to `reports/charts/`, exports `reports/hand_check_20_students.csv`, and documents the entire workflow in an executed Jupyter notebook.
4. **Interactive Dashboards (`app/streamlit_app.py`, `docs/PowerBI_Guide.md`):** A Streamlit web app with 4 sidebar filters, 4 KPI cards, and 3 interactive Altair visuals, plus a complete Power BI Desktop setup and 3-page + Student Detail drill-through blueprint with DAX measures.

---

## 6. Results

### 6.1 Core KPIs (from `reports/kpis.json`)
| KPI | Verified Value |
| :--- | :--- |
| **Total Students** | `600` |
| **Total Exam Records** | `2400` |
| **Overall Pass Rate %** | `97.0` |
| **Average Attendance %** | `80.84` |
| **Low-Attendance Defaulter Count (<75%)** | `694` |
| **Unique Students with <75% Attendance** | `290` |
| **Top Performing Department** | `CSE (97.33% pass, 70.77 avg marks)` |
| **Highest-Fail Subject** | `ECE401 - Communication Systems (20.00% fail rate)` |
| **Pearson Correlation (Attendance % vs Marks)** | `0.4999` |

### 6.2 Analytical SQL Highlights (`reports/sql_outputs/`)
- **Department Pass Rates (`q1_overall_and_dept_pass_rates.csv`):** CSE (`97.33%` pass, `70.77` avg marks), IT (`97.33%` pass, `69.61` avg marks), ME (`97.17%` pass, `71.19` avg marks), and ECE (`96.17%` pass, `69.31` avg marks).
- **Attendance Bands (`q4_attendance_band_vs_marks.csv`):** Average marks increase monotonically with attendance—`55.71` (`<60%`), `62.89` (`60%–74.99%`), `70.88` (`75%–89.99%`), and `78.73` (`>=90%`).
- **Semester Trends (`q5_semester_trend_lag.csv`):** Average marks dip in Semester 3 (`68.94`, `-1.6` vs Semester 2) and peak in Semester 6 (`71.33`, `+1.58` vs Semester 5; `98.25%` pass rate).

---

## 7. Insights and Recommendations
1. **Monitor the `< 75%` Attendance Cohort Early:** With **694** defaulter records across **290** unique students, nearly half of all students fall below 75% in at least one subject. *Recommendation:* Introduce mid-semester automated advisor alerts when attendance drops below 80%.
2. **Attendance Strongly Drives Exam Outcomes:** The Pearson correlation of **0.4999** and the **23.02-mark** gap between `>=90%` (`78.73`) and `<60%` (`55.71`) attendance bands confirm attendance is a primary lever for academic success. *Recommendation:* Pair attendance counseling with remedial labs.
3. **Target High-Failure Courses:** **ECE401 - Communication Systems** recorded a **20.00%** failure rate. *Recommendation:* Conduct mid-term diagnostic reviews and peer-assisted tutorials for top-10 high-fail subjects.
4. **Enforce Input Validation at Source:** Eliminating inconsistent department casing (`102` rows) and out-of-range marks (`24` rows) at ERP entry will prevent downstream reporting errors.

---

## 8. Testing & Verification (`reports/test_results.csv`)
All automated integrity, reconciliation, and 20-student hand-check tests in `tests/test_pipeline.py` passed (**6/6 PASS**):

| test_id | test_name | status | details |
| :--- | :--- | :--- | :--- |
| T1 | No duplicate `(student_id, subject_id)` keys in fact table | PASS | `duplicate_count=0` |
| T2 | No null/missing required IDs across dimension and fact tables | PASS | `total_null_ids=0` |
| T3 | Valid value ranges (`total_marks` and `attendance_pct` in `[0, 100]`) | PASS | `out_of_range_marks=0, out_of_range_attendance=0` |
| T4 | Python student count and pass rate match SQL output | PASS | `py_students=600, py_records=2400, sql_records=2400, py_pass_rate=97.0%, sql_pass_rate=97.0%` |
| T5 | Referential integrity from fact to all 3 dimensions | PASS | `missing_students=0, missing_subjects=0, missing_semesters=0` |
| T6 | 20-student hand-check passes grade & `<75%` detention checks | PASS | `rows=20, grade_mismatches=0, detention_mismatches=0` |

---

## 9. Limitations
- **Synthetic Dataset:** Data is simulated (`seed 948271`) rather than extracted from a live university ERP, so real institutional distributions may vary.
- **No Predictive Modeling:** Per project scope (`docs/01_Synopsis.md`), the system focuses on descriptive and diagnostic analytics rather than machine learning grade prediction.
- **Local SQLite Execution for Verification:** Oracle SQL / PL/SQL scripts (`sql/oracle_schema_and_plsql.sql`) are syntax-complete for Oracle, while automated local execution was verified against SQLite (`data/student_analytics.db`).

---

## 10. Conclusion
Project #12 successfully delivers a clean, tested, and reproducible **Student Performance and Attendance Dashboard** workflow. Every business question—from overall and department pass rates to `< 75%` defaulter tracking, `DENSE_RANK()` subject toppers with ties, `LAG()` semester trends, and attendance–marks correlation—is answered consistently across Python, SQL, Jupyter, Streamlit, and Power BI documentation, with **6/6** automated verification tests passing.

---

## 11. References
1. Project Synopsis: `docs/01_Synopsis.md`
2. Software Requirements Specification: `docs/02_SRS.md`
3. Data Dictionary: `docs/Data_Dictionary.csv`
4. Star Schema & ER Diagram Guide: `docs/ER_Diagram.md`
5. Power BI Desktop Setup & 3-Page Blueprint: `docs/PowerBI_Guide.md`
6. Python (`pandas`, `matplotlib`, `streamlit`), SQLite, and Oracle PL/SQL Documentation
