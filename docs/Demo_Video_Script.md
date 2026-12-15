# Demo Video Recording Script
**Project No. 12: Student Performance and Attendance Dashboard**  
**Target Duration:** 3–4 Minutes  
**Tools Shown:** VS Code / Terminal, Jupyter Notebook, SQL / PL/SQL, Power BI Desktop

---

## 1. Introduction (0:00 – 0:20)
- **Screen Action:** Show `README.md` or Slide 1 of `docs/Student_Performance_Presentation.pptx`.
- **Speaking Points:**  
  "Hello everyone! Today I am presenting **Project #12: Student Performance and Attendance Dashboard** in the HR and Education domain. The goal of this project is to combine fragmented student exam marks and attendance logs into a unified analytics workflow using Python, SQL, Oracle PL/SQL, and Power BI Desktop."

## 2. Problem Statement (0:20 – 0:40)
- **Screen Action:** Show Slide 2 of the presentation or `docs/01_Synopsis.md`.
- **Speaking Points:**  
  "In many colleges, attendance sheets and exam marks sit in separate files. Because of this, faculty struggle to spot students falling below the mandatory 75% attendance threshold in time, track semester-wise trends, or measure how attendance impacts exam scores."

## 3. Dataset Overview (0:40 – 1:05)
- **Screen Action:** Open `data/raw/students.csv` and `data/raw/exam_marks.csv` briefly in VS Code.
- **Speaking Points:**  
  "To keep the project 100% original, I generated a synthetic Indian B.Tech dataset (`seed 948271`) with **600 students** across **4 departments** (CSE, ECE, ME, IT), **6 semesters**, and **96 subjects**. I also injected real-world data issues: inconsistent department casing, 50 duplicate rows, 50 `'AB'`/NULL absent marks, 24 out-of-range marks, and 694 records below 75% attendance."

## 4. Python Cleaning & Merging (1:05 – 1:35)
- **Screen Action:** Open `src/02_clean_data.py` and `reports/data_quality_log.csv`.
- **Speaking Points:**  
  "In `src/02_clean_data.py`, we standardize department casing, drop exact duplicates, flag absent students (`is_absent = 1`, `total_marks = 0`) without deleting them, clip out-of-range marks to `[0, 100]`, merge attendance with marks, and flag `<75%` defaulters. Every fix is logged in `reports/data_quality_log.csv`, producing 4 clean star-schema CSVs in `data/clean/`."

## 5. Jupyter Notebook (1:35 – 1:55)
- **Screen Action:** Scroll through `notebooks/Analysis.ipynb` showing inline KPIs and `matplotlib` charts.
- **Speaking Points:**  
  "Our executed Jupyter Notebook (`notebooks/Analysis.ipynb`) documents each step and displays our 4 exploratory charts inline, including the semester trend and the attendance-vs-marks scatter plot showing a positive Pearson correlation of **0.4999**."

## 6. Oracle SQL & PL/SQL Work (1:55 – 2:20)
- **Screen Action:** Show `sql/oracle_schema_and_plsql.sql` (around `sp_calculate_student_grades`) and `sql/queries.sql`.
- **Speaking Points:**  
  "In `sql/oracle_schema_and_plsql.sql`, I wrote the Oracle DDL and stored procedure `sp_calculate_student_grades`, which enforces the `<75%` detention rule (`DT`), assigns letter grades, and ranks toppers per subject using `DENSE_RANK()` so tied scores share the same rank. I also verified 7 analytical queries locally on SQLite via `src/03_load_sql.py`."

## 7. ER Diagram (2:20 – 2:35)
- **Screen Action:** Open `docs/ER_Diagram.png`.
- **Speaking Points:**  
  "Here is our 4-table star schema ER diagram: the central `fact_student_performance` table (2,400 rows) connected via `1:N` relationships to `dim_student`, `dim_subject`, and `dim_semester`."

## 8. Power BI Dashboard — Overview & Slicers (2:35 – 3:05)
- **Screen Action:** Open `app/Student_Performance_Dashboard.pbix` on **Page 1: Executive Overview**. Click `CSE` in the Department slicer, then reset to `All`.
- **Speaking Points:**  
  "Opening our Power BI Desktop dashboard, Page 1 shows our 5 KPIs: **600** Total Students, **97.00%** Pass Rate, **70.22** Average Marks, **80.84** Average Attendance, and **694** Low Attendance Defaulters. Our 4 slicers—Department, Semester, Subject, and Attendance Status—are synchronized across Pages 1 to 3."

## 9. Power BI — Subject Toppers, Defaulters & Drill-Through (3:05 – 3:40)
- **Screen Action:**  
  1. Switch to **Page 2 (`Subject Performance & Toppers`)**, expand `CSE103` in the Matrix to show tied Rank 1 toppers.  
  2. Switch to **Page 3 (`Attendance Defaulters <75%`)** showing the Defaulter table and Scatter Chart (`75%` cutoff).  
  3. Right-click a `student_id` -> **Drill through** -> **Student Detail**, show the filtered profile & subject table, then click **Back**.
- **Speaking Points:**  
  "Page 2 shows Subject Pass/Fail distribution and our tie-aware Toppers Matrix (`Student Subject Rank <= 3`). Page 3 isolates `<75%` defaulters and plots every record against the 75% cutoff. Right-clicking any student drills through to **Student Detail** for individual counseling, and the Back button returns cleanly."

## 10. KPIs, Insights & Test Results (3:40 – 4:05)
- **Screen Action:** Show `reports/test_results.csv` and `reports/hand_check_20_students.csv` (or Slide 11).
- **Speaking Points:**  
  "Key insights: CSE leads with a **97.33%** pass rate, `ECE401` has the highest failure rate at **20.00%**, and **290 unique students** need attendance intervention. Finally, our automated test suite (`tests/test_pipeline.py`) passed **6 out of 6** checks, including a **20/20** manual grade verification."

## 11. Conclusion (4:05 – 4:20)
- **Screen Action:** Show GitHub repository page or Slide 12.
- **Speaking Points:**  
  "Everything—code, SQL, documentation, tests, and the Power BI `.pbix` file—is available in my GitHub repository. Thank you for watching!"
