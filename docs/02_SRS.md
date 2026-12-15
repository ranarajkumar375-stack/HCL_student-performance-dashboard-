# Software Requirements Specification (SRS)

*GitHub Repository:* https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-  
*Live Deployed App:* https://v8a2hes9vx36zr7ouwho9s.streamlit.app/  
*Submitted By:* Raj kumar Rana | CSE - AIML (B.Tech 2nd Year) | Roll No.: `2503215300148` | Admission No.: `2025b15310040`

---

## 1. Title Page & Project Information

| Field | Details |
| :--- | :--- |
| **Project Title** | Student Performance and Attendance Dashboard |
| **Project Number** | Project No. 12 |
| **Domain** | HR and Education |
| **Technology Stack** | Python (`pandas`, `matplotlib`, `streamlit`), SQLite & Oracle SQL / PL/SQL, Power BI Desktop (`.pbip` / `.pbix`) |
| **GitHub Repository** | https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard- |
| **Document Version** | 2.0 |

---

## 2. Introduction

### 2.1 Purpose
This Software Requirements Specification (SRS) defines the complete functional, non-functional, data, database, analytical, and dashboard requirements for **Project #12: Student Performance and Attendance Dashboard**. It aligns the project synopsis (`docs/01_Synopsis.md`) with the implemented Python ETL pipeline, Oracle SQL / PL/SQL scripts, SQLite verification database, Power BI Desktop report, and automated test suite.

### 2.2 Scope Overview
The system ingests raw student, subject, attendance, and exam mark CSVs (`data/raw/`), cleans and merges them into a star schema (`data/clean/`), runs analytical SQL queries and PL/SQL grading logic, generates statistical KPIs and charts (`reports/`), and delivers an interactive 4-page Power BI Desktop dashboard (`app/Student_Performance_Dashboard.pbix` and `.pbip`).

---

## 3. Problem Statement
Academic institutions often struggle to monitor student outcomes effectively because examination marks, attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive visualizations to consolidate academic data and support timely student intervention.

---

## 4. Project Objectives
1. **Data Consolidation & Quality:** Clean and integrate 100% of raw student, attendance, subject, and exam records into a validated star-schema dataset with zero duplicate `(student_id, subject_id)` entries and standardized text/numeric formats.
2. **Attendance Compliance Monitoring:** Automatically flag 100% of student–subject records with attendance strictly below `75%` (`Defaulter <75%`) and quantify defaulter counts across departments and semesters.
3. **Academic & Statistical Analysis:** Compute overall and department pass rates, subject-wise toppers with tie-aware ranking (`DENSE_RANK()` / `RANKX(..., DESC, DENSE)`), semester-over-semester score trends (`LAG()`), and Pearson correlation between attendance % and exam marks.
4. **Interactive Dashboard Delivery:** Deliver a 4-page Power BI Desktop dashboard (`Executive Overview`, `Subject Performance & Toppers`, `Attendance Defaulters <75%`, and `Student Detail` drill-through) with synchronized slicers.

---

## 5. Project Scope

### 5.1 In-Scope
- Synthetic dataset generation (`src/01_generate_data.py`, seed `948271`) with realistic anomalies (`AB`, NULL, `<0`, `>100`, duplicates, inconsistent department casing).
- Python cleaning and merging pipeline (`src/02_clean_data.py`) with audit logging (`reports/data_quality_log.csv`).
- Star-schema DDL for SQLite (`sql/schema.sql`) and Oracle SQL / PL/SQL (`sql/oracle_schema_and_plsql.sql`), plus 7 analytical queries (`sql/queries.sql`).
- KPI computation, `matplotlib` charts, and 20-student manual audit export (`src/04_analysis_charts.py`, `notebooks/Analysis.ipynb`).
- 4-page interactive Power BI Desktop project (`app/Student_Performance_Dashboard.pbip` and `app/Student_Performance_Dashboard.pbix`) and Streamlit companion (`app/streamlit_app.py`).
- Automated integrity and reconciliation test suite (`tests/test_pipeline.py`).

### 5.2 Out-of-Scope
- Live integration with external university ERP/LMS APIs.
- Predictive machine learning grade forecasting.
- Automated email/SMS alert dispatch to students or parents.

---

## 6. Existing System and Proposed System

| Aspect | Existing System (Manual Spreadsheets) | Proposed System (Integrated Analytics Pipeline) |
| :--- | :--- | :--- |
| **Data Storage** | Fragmented CSVs/spreadsheets with duplicates, `'AB'` strings, and casing errors | Validated 4-table star schema (`data/clean/` + SQLite/Oracle DB) |
| **Attendance Tracking** | Manual filtering per class to find `<75%` defaulters | Automated `is_defaulter` flagging and dedicated Power BI Defaulter page |
| **Rankings & Ties** | Manual sorting prone to skipping tied students | Tie-aware `DENSE_RANK()` (SQL) and `RANKX(..., DESC, DENSE)` (DAX) |
| **Reporting** | Static tables with no cross-filtering | 4-page Power BI dashboard with synced slicers and Student Detail drill-through |

---

## 7. Functional Requirements

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | **Data Ingestion & Cleaning:** Load raw CSVs from `data/raw/`, standardize department/name casing, deduplicate `(student_id, subject_id)`, handle `'AB'`/NULL marks (`is_absent=1`, `total_marks=0`), clip invalid marks (`<0` or `>100`), and export star-schema CSVs to `data/clean/`. | Must Have |
| **FR2** | **Grade & Pass Status Computation:** Compute letter grades and `pass_status` (`Pass` if `is_absent == 0` and `total_marks >= 40`, else `Fail`). | Must Have |
| **FR3** | **Attendance Defaulter Flagging:** Flag all records with `attendance_pct < 75.0` as `is_defaulter = 1` and `attendance_status = 'Defaulter <75%'`. | Must Have |
| **FR4** | **Overall & Department Pass Rates:** Calculate institution-wide and department-wise pass rates and average marks. | Must Have |
| **FR5** | **Low-Attendance Defaulter Report:** Produce a filterable list of all `<75%` attendance records ordered by department, semester, and attendance %. | Must Have |
| **FR6** | **Tie-Aware Subject Toppers:** Rank non-absent students per subject using `DENSE_RANK()` (SQL) and `RANKX(..., DESC, DENSE)` (DAX) so tied scorers share the same rank. | Must Have |
| **FR7** | **Semester Performance Trends:** Track average marks, pass rate %, and semester-over-semester score changes using `LAG()`. | Must Have |
| **FR8** | **Attendance vs. Marks Correlation:** Compute Pearson correlation ($r$) on non-absent records (`is_absent == 0`) and visualize attendance bands. | Should Have |
| **FR9** | **PL/SQL Grading Procedure:** Provide Oracle PL/SQL procedure `sp_calculate_student_grades` enforcing `<75%` detention (`'DT'`) and dense subject ranking. | Must Have |
| **FR10** | **Interactive Power BI Dashboard:** Provide 4 pages (`Executive Overview`, `Subject Performance & Toppers`, `Attendance Defaulters <75%`, `Student Detail` drill-through) with 4 synced slicers. | Must Have |

---

## 8. Non-Functional Requirements

| ID | Category | Requirement | Verification Method |
| :--- | :--- | :--- | :--- |
| **NFR1** | **Accuracy** | Python KPIs, SQL outputs, and Power BI measures must match 100%. | `tests/test_pipeline.py` (`T4`) + 20-student hand-check (`T6`). |
| **NFR2** | **Reproducibility** | Deterministic data generation (`seed = 948271`) and repeatable cleaning/SQL scripts. | Re-run `01_generate_data.py` -> `04_analysis_charts.py` and verify identical counts. |
| **NFR3** | **Integrity** | Zero duplicate `(student_id, subject_id)` keys, zero null IDs, and 100% FK integrity. | `tests/test_pipeline.py` (`T1`, `T2`, `T3`, `T5`). |
| **NFR4** | **Usability** | Accessible WCAG-AA/colorblind-safe palette (`#0072B2`, `#009E73`, `#E69F00`, `#D55E00`, `#1F2937`, `#F8FAFC`). | Visual inspection in Power BI Desktop & Streamlit screenshots. |
| **NFR5** | **Performance** | Cleaning pipeline, SQLite queries, and interactive dashboard filters execute smoothly on local and cloud hardware. | End-to-end Python pipeline + SQLite queries complete in $< 15$ seconds; Streamlit/Power BI slicer updates $< 2$ seconds. |
| **NFR6** | **Maintainability** | Modular scripts (`src/01`–`06`), documented schema (`sql/`), and automated test suite (`tests/`). | `tests/test_pipeline.py` passes (`6/6 PASS`) with clear directory separation. |

---

## 9. Dataset Description
The raw synthetic dataset (`data/raw/`) represents **600** B.Tech students across **4** departments (`CSE`, `ECE`, `ME`, `IT`) and **6** semesters (`96` subjects total):
- `students.csv`: **600** rows (`student_id`, `student_name`, `department`, `semester`, `batch_year`, `gender`).
- `subjects.csv`: **96** rows (`subject_id`, `subject_name`, `department`, `semester`, `credits`, `max_marks`).
- `attendance.csv`: **2,425** raw rows (`2,400` unique + `25` exact duplicates).
- `exam_marks.csv`: **2,425** raw rows (`2,400` unique + `25` exact duplicates; includes `30` `'AB'`, `20` NULL/empty, `12` `<0`, and `12` `>100` marks).

After cleaning (`src/02_clean_data.py`), `data/clean/` contains:
- `dim_student.csv` (**600** rows), `dim_subject.csv` (**96** rows), `dim_semester.csv` (**6** rows), `fact_student_performance.csv` (**2,400** rows).

---

## 10. System Architecture and Workflow
1. **Generate (`src/01_generate_data.py`):** Produces raw CSVs in `data/raw/`.
2. **Clean & Model (`src/02_clean_data.py`):** Fixes anomalies, merges attendance + marks, and outputs star-schema CSVs to `data/clean/` + `reports/data_quality_log.csv`.
3. **Load & Query (`src/03_load_sql.py`):** Creates `data/student_analytics.db` from `sql/schema.sql` and exports 7 SQL query results to `reports/sql_outputs/`.
4. **Analyze & Visualize (`src/04_analysis_charts.py`, `notebooks/Analysis.ipynb`):** Outputs `reports/kpis.json`, 4 PNG charts (`reports/charts/`), and `reports/hand_check_20_students.csv`.
5. **BI & Presentation (`app/Student_Performance_Dashboard.pbip` / `.pbix`):** Imports `data/clean/` into Power BI Desktop with TMDL + PBIR.
6. **Verify (`tests/test_pipeline.py`):** Runs 6 integrity/reconciliation tests and writes `reports/test_results.csv`.

---

## 11. Database Design
Implemented in `sql/schema.sql` (SQLite) and `sql/oracle_schema_and_plsql.sql` (Oracle):
- **`dim_semester`** (`PK: semester`) -> `1:N` -> `fact_student_performance`
- **`dim_student`** (`PK: student_id`) -> `1:N` -> `fact_student_performance`
- **`dim_subject`** (`PK: subject_id`) -> `1:N` -> `fact_student_performance`
- **`fact_student_performance`** (`PK: performance_id`, `UNIQUE(student_id, subject_id, semester)`), enforced with `CHECK` constraints on `attendance_pct` (`[0, 100]`), `total_marks` (`[0, 100]`), boolean flags (`0`/`1`), `grade`, and `pass_status`.

---

## 12. ER Diagram Reference
The Entity-Relationship / Star Schema diagram is created and stored at:
- Image: `docs/ER_Diagram.png`
- Documentation & draw.io guide: `docs/ER_Diagram.md`

---

## 13. KPI Definitions and Formulas

| KPI | Definition / Formula |
| :--- | :--- |
| **Total Students** | `DISTINCTCOUNT(fact_student_performance[student_id])` |
| **Pass Rate %** | `DIVIDE(CALCULATE(COUNTROWS(fact_student_performance), fact_student_performance[pass_status] = "Pass"), COUNTROWS(fact_student_performance), 0)` |
| **Average Marks** | `AVERAGE(fact_student_performance[total_marks])` |
| **Average Attendance %** | `AVERAGE(fact_student_performance[attendance_pct])` |
| **Low Attendance Defaulters (<75%)** | `CALCULATE(COUNTROWS(fact_student_performance), fact_student_performance[is_defaulter] = 1)` |
| **Absent Count** | `CALCULATE(COUNTROWS(fact_student_performance), fact_student_performance[is_absent] = 1)` |
| **Student Subject Rank** | `RANKX(FILTER(ALLSELECTED(dim_student), CALCULATE(MAX(fact_student_performance[is_absent])) = 0), CALCULATE(MAX(fact_student_performance[total_marks])), , DESC, DENSE)` |
| **Pearson Correlation ($r$)** | `present_df["attendance_pct"].corr(present_df["total_marks"])` where `is_absent == 0` |

---

## 14. Python Implementation
- `src/01_generate_data.py`: Reproducible synthetic dataset generator (`SEED = 948271`).
- `src/02_clean_data.py`: Applies 7 documented cleaning rules, computes letter grades (`A+`, `A`, `B+`, `B`, `C`, `D`, `F`), flags `<75%` defaulters, and outputs star-schema CSVs.
- `src/03_load_sql.py`: Builds `data/student_analytics.db` and executes all 7 queries in `sql/queries.sql`.
- `src/04_analysis_charts.py`: Computes `reports/kpis.json`, generates 4 `matplotlib` PNG charts, and exports `reports/hand_check_20_students.csv`.
- `notebooks/Analysis.ipynb`: Executed 16-cell Jupyter notebook with inline charts and insights.

---

## 15. Oracle SQL and PL/SQL Implementation
- `sql/oracle_schema_and_plsql.sql`: Oracle DDL (`VARCHAR2`, `NUMBER`, `DATE`, PK/FK/CHECK/UNIQUE) plus stored procedure `sp_calculate_student_grades(p_semester IN NUMBER DEFAULT NULL)` that enforces `<75%` detention (`grade = 'DT'`, `pass_status = 'Fail'`), assigns grades (`O`, `A+`, `A`, `B+`, `B`, `C`, `F`), and updates `subject_rank` via `MERGE` + `DENSE_RANK() OVER (PARTITION BY subject_id ORDER BY total_marks DESC, attendance_pct DESC)`. *(Note: Executed locally on SQLite via `sql/schema.sql` and `sql/queries.sql`; Oracle execution requires an Oracle DB instance.)*
- `sql/queries.sql`: 7 analytical queries (overall/dept pass rates, `<75%` defaulters, `DENSE_RANK()` top-5 toppers, `CASE` attendance bands, `LAG()` semester trends, subject absenteeism/failure rates, and 20-student audit sample).

---

## 16. Power BI Dashboard Description
Built in `app/Student_Performance_Dashboard.pbip` (TMDL + PBIR) and saved as `app/Student_Performance_Dashboard.pbix`:
1. **Page 1 — Executive Overview:** 5 KPI cards, Semester Pass Rate Trend line chart, Department Average Marks bar chart (per-department colors).
2. **Page 2 — Subject Performance & Toppers:** Native Stacked Bar Chart (`Subject-wise Pass & Fail Distribution`) and expandable Subject Toppers Matrix (`Student Subject Rank <= 3`, `steppedLayout: false`).
3. **Page 3 — Attendance Defaulters <75%:** 2 KPI cards (`694` defaulters, `50` absentees), Defaulter Action Table (`attendance_status = "Defaulter <75%"`), and Scatter Chart (`Attendance % vs Exam Marks (75% Cutoff)`).
4. **Page 4 — Student Detail:** Drill-through on `dim_student[student_id]`, Back button, Student Profile card, 4 KPI cards, and 10-column Subject-Wise Breakdown table.
- Synchronized slicers (`Department`, `Semester`, `Subject`, `Attendance Status`) across Pages 1–3.

---

## 17. Testing and Verification
Automated test suite `tests/test_pipeline.py` verifies 6 checks (`reports/test_results.csv` — **6/6 PASS**):
- **T1:** `0` duplicate `(student_id, subject_id)` keys in `fact_student_performance.csv`.
- **T2:** `0` null/missing required IDs across all 4 tables.
- **T3:** `0` out-of-range marks or attendance values (`[0, 100]`).
- **T4:** Python and SQLite outputs match (`600` students, `2,400` records, `97.0%` pass rate).
- **T5:** `0` orphan foreign keys across all 3 dimensions.
- **T6:** `20/20` rows in `reports/hand_check_20_students.csv` pass grade and `<75%` detention checks.

---

## 18. Expected Outcomes
A verified, end-to-end academic analytics solution enabling faculty and HODs to monitor pass rates, identify `<75%` attendance defaulters early, recognize tied subject toppers fairly, and quantify attendance–performance impact.

---

## 19. Limitations
- Uses a synthetic dataset (`seed 948271`) rather than live institutional ERP data.
- Oracle PL/SQL script (`sql/oracle_schema_and_plsql.sql`) was verified for syntax and logic, while automated execution ran against SQLite (`data/student_analytics.db`).
- Descriptive/diagnostic analytics only (no predictive ML forecasting).

---

## 20. Future Scope
- Connect directly to live college ERP/LMS databases via scheduled refresh.
- Add automated email/SMS notifications for students crossing below `75%` attendance.
- Add predictive risk scoring for early-semester intervention.

---

## 21. Conclusion
Project #12 meets all functional, analytical, and data-quality requirements, delivering a reconciled pipeline across Python, SQL, Jupyter, and Power BI Desktop with **6/6** automated tests passing.

---

## 22. GitHub Repository Link
https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-
