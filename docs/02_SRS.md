# Software Requirements Specification (SRS)
**Project #12: Student Performance and Attendance Dashboard**  
**Domain:** HR and Education  
**Version:** 1.0  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, and data requirements for the **Student Performance and Attendance Dashboard**. It translates the project synopsis (`docs/01_Synopsis.md`) into concrete, testable specifications for data cleaning (Python), analytical querying (Oracle SQL / PL/SQL and SQLite), and interactive reporting (Power BI Desktop).

### 1.2 Scope
The system ingests raw student, department, semester, subject, attendance, and examination records; cleans and validates them; executes SQL and statistical analyses; and presents an interactive Power BI dashboard answering the 6 core business questions (pass rates, `< 75%` attendance defaulters, subject-wise toppers with rank ties, semester trends, attendance–marks correlation, and at-risk student identification). Real-time ERP integration, ML grade forecasting, and automated alert dispatch are out of scope.

---

## 2. Overall Description

### 2.1 Target Users
| User Role | Primary Need |
| :--- | :--- |
| **Faculty / Class Advisors** | Identify low-attendance defaulters (`< 75%`) and at-risk students early in each subject/semester. |
| **Heads of Department (HODs)** | Compare department-level pass rates, average scores, and attendance compliance across semesters. |
| **Academic Administrators / Deans** | Monitor institution-wide KPIs, semester performance trends, and subject toppers. |
| **Data Analyst (Project Developer)** | Maintain the Python ETL pipeline, SQL analytical scripts, and Power BI data model. |

### 2.2 Assumptions
- Raw academic data is available in structured CSV format inside `data/raw/`.
- Each student has a unique identifier (`student_id`), and each academic record is uniquely identified by `(student_id, subject_id, semester)`.
- The institutional minimum attendance threshold is **75%**.
- Standard grading and pass/fail thresholds are consistently defined across departments (e.g., passing marks $\ge 40$ out of 100, or as specified in the grading table).

### 2.3 Constraints
- **Tools:** Must use Python (`pandas`, `matplotlib`), Oracle SQL / PL/SQL (with SQLite for local verification), and Power BI Desktop.
- **Timeline:** Must be completed within the 6-week project schedule.
- **Offline Execution:** All processing and dashboarding must run locally without requiring live university ERP/LMS APIs or paid cloud infrastructure.

---

## 3. Functional Requirements

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | **Data Ingestion & Cleaning:** The Python pipeline (`src/`) shall load raw CSV files from `data/raw/`, remove or flag duplicate `(student_id, subject_id, semester)` records, standardize text casing/formats, handle missing values, and export validated tables to `data/clean/`. | Must Have |
| **FR2** | **Grade & Pass Status Computation:** The system shall accurately compute each student's letter grade and pass/fail status from exam marks according to the defined grading scale. | Must Have |
| **FR3** | **Attendance Percentage & Defaulter Flagging:** The system shall compute attendance percentage (if raw class counts are provided) and flag all student records with attendance `< 75%` as defaulters. | Must Have |
| **FR4** | **Overall & Department Pass Rates:** SQL queries and Power BI measures shall calculate the overall institution pass rate as well as department-wise pass rates and average exam marks. | Must Have |
| **FR5** | **Low-Attendance Defaulter Report:** The system shall produce a filterable list of all students with attendance `< 75%`, along with defaulter counts and percentages per department and semester. | Must Have |
| **FR6** | **Subject-Wise Toppers with Tie Handling:** SQL queries (`DENSE_RANK()`) and dashboard views shall identify the top-performing students per subject, ensuring tied highest scorers receive the same rank without exclusion. | Must Have |
| **FR7** | **Semester Performance Trends:** The system shall aggregate average exam marks, pass rates, and attendance percentages by semester to show performance trends over time. | Must Have |
| **FR8** | **Attendance vs. Marks Correlation:** Python (`pandas`) and `matplotlib` scripts shall compute the Pearson correlation coefficient ($r$) between attendance percentage and exam marks, compare pass rates for $\ge 75\%$ vs. `< 75%` attendance groups, and save charts to `reports/charts/`. | Should Have |
| **FR9** | **At-Risk Student Prioritization:** The system shall flag high-risk students who have both attendance `< 75%` and failing or borderline exam marks for early faculty intervention. | Should Have |
| **FR10** | **Interactive Dashboard Slicers:** The Power BI dashboard (`app/`) shall provide interactive slicers for **Department**, **Semester**, and **Subject** that dynamically update all KPI cards and charts. | Must Have |

---

## 4. Non-Functional Requirements

| ID | Category | Requirement | How It Is Measured |
| :--- | :--- | :--- | :--- |
| **NFR1** | **Data Accuracy** | Cleaned datasets, SQL outputs, Python statistics, and Power BI KPIs must match 100% with zero calculation discrepancies. | Cross-check totals, pass rates, and grades across SQLite outputs, Python scripts, and Power BI visuals; verify 20 sampled students by hand. |
| **NFR2** | **Reproducibility** | Running the Python cleaning and SQL verification scripts from a clean workspace must produce identical outputs. | Execute scripts end-to-end on the raw dataset and verify identical row counts, checksums/outputs in `data/clean/` and `reports/sql_outputs/`. |
| **NFR3** | **Performance** | Data cleaning, SQL queries, and dashboard filter interactions must execute quickly on local hardware. | Python pipeline + SQLite queries complete in $< 10$ seconds; Power BI slicer interactions update visuals in $< 2$ seconds. |
| **NFR4** | **Usability** | The Power BI dashboard must be intuitive for non-technical faculty and administrators. | Clear visual hierarchy, labeled axes, concise KPI cards, consistent color coding (e.g., red for `< 75%` attendance/fail), and zero overlapping text. |
| **NFR5** | **Maintainability** | Code and SQL scripts must be modular, well-documented, and follow the project folder structure. | Automated tests in `tests/` pass; all scripts reside in `src/` and `sql/` with clear comments and a data dictionary in `docs/`. |

---

## 5. Data Requirements

### 5.1 Core Entities & Attributes
- **Students:** `student_id` (PK), `student_name`, `department`, `batch_year` (or enrollment year), `gender` (optional).
- **Subjects:** `subject_id` (PK), `subject_name`, `department`, `semester`, `max_marks`.
- **Academic Records (Fact):** `record_id` (PK), `student_id` (FK), `subject_id` (FK), `semester`, `classes_total`, `classes_attended`, `attendance_pct`, `exam_marks`, `grade`, `pass_status`, `is_defaulter` (`attendance_pct < 75`).

### 5.2 Data Quality Rules
- **Uniqueness:** Zero duplicate `(student_id, subject_id, semester)` rows in `data/clean/`.
- **Range Validation:** `attendance_pct` must be within `[0, 100]`; `exam_marks` must be within `[0, max_marks]`.
- **Referential Integrity:** Every `student_id` and `subject_id` in academic records must exist in the master student and subject tables (or normalized schema).
- **Null Handling:** Key identifiers, attendance, and exam marks must contain zero unhandled `NULL` values after cleaning.

---

## 6. Acceptance Criteria
The project will be considered complete and accepted when all of the following criteria are verified:

1. **Hand-Check Verification (20 Students):** Computed letter grades, pass/fail status, and attendance percentages in `data/clean/` and SQL outputs match manual hand calculations for a random sample of **20 students** with 100% accuracy.
2. **Low-Attendance Defaulter List (`< 75%`):** Both the SQL output (`reports/sql_outputs/`) and the Power BI dashboard produce an accurate, complete list of all students with attendance strictly below `75%`, along with department-wise defaulter counts and rates.
3. **Pass Rate & Subject Topper Views with Rank Ties:** The Power BI dashboard displays:
   - Overall and department-wise pass rate KPIs/charts.
   - Subject-wise topper views using tie-aware ranking (`DENSE_RANK`) so that all students tied for the highest score in any subject are displayed together.
4. **Trend & Correlation Outputs:** Semester-wise performance trends and the attendance vs. exam marks correlation analysis (`matplotlib` charts in `reports/charts/` and dashboard view) are generated and consistent with the underlying cleaned data.
5. **End-to-End Verification:** All Python tests in `tests/` pass, SQL scripts execute cleanly in SQLite (and follow valid Oracle SQL / PL/SQL syntax), and the Power BI `.pbix` file opens and filters without errors.
