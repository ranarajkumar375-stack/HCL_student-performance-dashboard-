# Project #12: Student Performance and Attendance Dashboard

**Domain:** HR and Education  
**Student Level:** B.Tech 2nd Year (Data Analytics)

---

## Problem Statement
Academic institutions often struggle to monitor student outcomes effectively because examination marks, attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive visualizations to consolidate academic data and support timely student intervention.

---

## Objectives
1. **Data Consolidation & Quality:** Clean and integrate 100% of raw student, attendance, subject, and exam records into a validated dataset with zero duplicate student–subject–semester entries and standardized data types.
2. **Attendance Compliance Monitoring:** Automatically identify 100% of students with attendance below 75% and quantify defaulter counts and rates by department and semester.
3. **Academic & Statistical Analysis:** Compute overall and department pass rates, subject-wise toppers with tie-aware ranking, semester performance trends, and the Pearson correlation between attendance percentage and exam marks.
4. **Interactive Dashboard Delivery:** Deliver an interactive dashboard featuring key KPIs and filterable views (by department, semester, and subject) to answer all 6 core business questions.

---

## Scope (In/Out)

### In-Scope
- Answering the 6 core business questions:
  1. **Overall & Department Pass Rates:** Overall institution pass rate and department-wise pass rates and average marks.
  2. **Low-Attendance Defaulters (< 75%):** List of students below 75% attendance and defaulter percentage per department.
  3. **Subject-Wise Toppers (Handling Rank Ties):** Top-scoring students per subject using tie-aware ranking (`DENSE_RANK`).
  4. **Semester Performance Trends:** Semester-over-semester trends in average marks, pass rates, and attendance.
  5. **Attendance vs. Exam Marks Correlation:** Statistical correlation between attendance percentage and exam marks, plus pass rate comparison ($\ge 75\%$ vs. $< 75\%$).
  6. **At-Risk Student Prioritization:** Flagging students with both below-75% attendance and failing or borderline exam scores.
- Data cleaning, exploratory data analysis (EDA), SQL querying, and building an interactive Power BI dashboard.

### Out-of-Scope
- Real-time integration with live university ERP/LMS databases.
- Predictive machine learning models for future grade forecasting.
- Student-facing mobile app or automated email/SMS alert dispatch.

---

## Data Source
- Structured academic dataset (synthetic/simulated college dataset stored in `data/raw/` and cleaned into `data/clean/`), containing student profiles, departments, semesters, subjects, attendance percentages (or classes attended vs. total classes), and examination marks/pass status.

---

## Tools
- **Python (`pandas`, `matplotlib`):** Data cleaning, validation, statistical correlation, and exploratory charts.
- **Oracle SQL / PL/SQL (plus SQLite for local verification):** Relational table design, analytical queries (aggregations, `DENSE_RANK()`, filtering, views/procedures).
- **Power BI Desktop:** Interactive dashboard, KPI cards, slicers (department, semester, subject), and visual storytelling.

---

## Deliverables
1. **Project Synopsis & Documentation (`docs/`):** Synopsis, data dictionary, and metric definitions.
2. **Cleaned Dataset (`data/clean/`):** Validated CSV/relational tables ready for SQL and BI analysis.
3. **Python Scripts & Notebooks (`src/`, `notebooks/`, `reports/charts/`):** Cleaning pipeline, EDA, correlation analysis, and saved charts.
4. **SQL Scripts & Outputs (`sql/`, `reports/sql_outputs/`):** Oracle SQL / PL/SQL queries (verified locally on SQLite) and exported query results.
5. **Interactive Power BI Dashboard (`app/`):** `.pbix` dashboard file with screenshots/export for presentation.

---

## 6-Week Plan

| Week | Phase | Key Activities |
| :--- | :--- | :--- |
| **Week 1** | Setup & Planning | Finalize problem statement, objectives, business questions, folder structure, and project synopsis. |
| **Week 2** | Data Preparation | Collect/generate raw dataset, inspect data quality, and clean/standardize records using Python (`pandas`). |
| **Week 3** | SQL Analysis | Design schema, load data, write Oracle SQL / PL/SQL queries (verified in SQLite) for all 6 business questions. |
| **Week 4** | Python EDA & Stats | Perform statistical analysis (attendance vs. marks correlation) and generate `matplotlib` visual reports. |
| **Week 5** | Dashboard Building | Import cleaned data into Power BI Desktop, build data model, DAX measures, KPIs, and interactive visuals. |
| **Week 6** | Testing & Presentation | Validate numbers across SQL, Python, and Power BI; finalize documentation, tests, and project report. |

---

## Expected Outcome
A complete, verified Student Performance and Attendance Analytics solution that clearly highlights pass rates, attendance defaulters (< 75%), subject toppers with fair tie-handling, semester trends, and the impact of attendance on exam scores—enabling educators to spot at-risk students early and make data-driven academic decisions.
