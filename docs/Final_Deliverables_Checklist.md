# Final Deliverables Checklist — HCL Project No. 12
**Project:** Student Performance and Attendance Dashboard  
**Domain:** HR and Education  
**GitHub Repository:** https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-

| Requirement | Status | File path | Remarks |
| :--- | :--- | :--- | :--- |
| Problem statement | Complete | `docs/01_Synopsis.md`, `docs/02_SRS.md`, `README.md` | 3-sentence problem statement finalized and consistent across docs |
| KPI definitions | Complete | `docs/02_SRS.md`, `docs/PowerBI_Guide.md`, `reports/kpis.json` | All 8 KPIs defined and verified from `data/clean/` |
| ER diagram | Complete | `docs/ER_Diagram.png`, `docs/ER_Diagram.md` | Existing user-created ER diagram reused without duplication |
| SRS document | Complete | `docs/02_SRS.md` | Updated with all 22 required sections and GitHub link |
| Python cleaning script | Complete | `src/02_clean_data.py` | Cleans anomalies, merges attendance & marks, logs `data_quality_log.csv` |
| Jupyter Notebook | Complete | `notebooks/Analysis.ipynb` | 16-cell executed notebook with inline charts and insights |
| Oracle DDL scripts | Needs manual verification | `sql/oracle_schema_and_plsql.sql` | Oracle DDL syntax-complete; locally verified via SQLite `sql/schema.sql` |
| Data loading scripts | Complete | `src/03_load_sql.py` | Builds `data/student_analytics.db` and loads all 4 CSVs (`6`, `600`, `96`, `2,400` rows) |
| SQL queries and views | Complete | `sql/queries.sql`, `sql/views.sql`, `sql/oracle_views.sql`, `reports/sql_outputs/*.csv` | 7 analytical SQL queries + 5 views (`vw_*`) verified on SQLite; Oracle views ready |
| PL/SQL grade procedure | Needs manual verification | `sql/oracle_schema_and_plsql.sql` | `sp_calculate_student_grades` written (`<75%` `'DT'` + `DENSE_RANK()`); requires Oracle DB to execute |
| Manual grade verification (20 students) | Complete | `reports/hand_check_20_students.csv`, `tests/test_pipeline.py` | `20/20` matched (`T6: PASS`) |
| Absent marks test | Complete | `reports/hand_check_20_students.csv`, `tests/test_pipeline.py` | 50 `'AB'`/NULL marks flagged `is_absent=1`, `total_marks=0`, verified in `T6` |
| Low attendance test | Complete | `reports/sql_outputs/q2_low_attendance_defaulters.csv`, `tests/test_pipeline.py` | 694 records (`<75%`) flagged and verified in `T6` |
| Tie in rank test | Complete | `reports/sql_outputs/q3_subject_toppers_dense_rank.csv`, `reports/hand_check_20_students.csv` | `DENSE_RANK()` / `RANKX(..., DESC, DENSE)` verified (e.g., `CSE103` 3-way Rank 1 tie) |
| Power BI PBIX | Complete | `app/Student_Performance_Dashboard.pbix`, `app/Student_Performance_Dashboard.pbip` | Genuine PBIP + saved `.pbix` present in `app/` |
| Dashboard slicers and drill-through | Needs manual verification | `app/Student_Performance_Dashboard.pbix`, `docs/screenshots/*.jpg` | 4 synced slicers & `Student Detail` drill-through configured; confirm click-through in Power BI Desktop |
| Data-quality report | Complete | `reports/data_quality_log.csv` | Tracks all 7 cleaning rules and exact row counts |
| Insights summary | Complete | `docs/Insights_Summary.md` | Verified statistics, subject/dept breakdown, and recommendations |
| PowerPoint presentation | Complete | `docs/Student_Performance_Presentation.pptx`, `src/05_generate_ppt.py` | 12-slide presentation with ER diagram, charts, and Power BI screenshots |
| README | Complete | `README.md` | Updated with setup steps, KPIs, screenshots, testing, and GitHub link |
| Demo video | Pending | `docs/Demo_Video_Script.md` | Recording script ready; user to record video manually and add link to `README.md` |
| GitHub repository | Needs manual verification | `https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-` | Initial commit pushed; new/updated files staged for review before final push |
