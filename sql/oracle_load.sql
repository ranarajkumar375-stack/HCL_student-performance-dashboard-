-- Oracle Data Loading Script & SQL*Loader / External Table Guide
-- Project #12: Student Performance and Attendance Dashboard
--
-- Execution Order on Oracle Database:
--   1. @sql/oracle_schema_and_plsql.sql   (Creates tables, constraints, and sp_calculate_student_grades)
--   2. Load data/clean/*.csv using Option A (SQL*Loader) or Option B (SQL Developer Import)
--   3. EXEC sp_calculate_student_grades;  (Computes grades, <75% 'DT' detention, and DENSE_RANK)
--   4. @sql/oracle_views.sql              (Creates analytical views vw_*)
--   5. @sql/queries.sql                   (Runs the 7 analytical queries)

-- ============================================================================
-- OPTION A: SQL*Loader Commands (run from project root in terminal)
-- ============================================================================
-- sqlldr userid=username/password@service control=sql/ldr_dim_semester.ctl
-- sqlldr userid=username/password@service control=sql/ldr_dim_student.ctl
-- sqlldr userid=username/password@service control=sql/ldr_dim_subject.ctl
-- sqlldr userid=username/password@service control=sql/ldr_fact_performance.ctl

-- ============================================================================
-- OPTION B: Verification Queries After Loading CSVs
-- ============================================================================
SELECT 'dim_semester' AS table_name, COUNT(*) AS row_count FROM dim_semester
UNION ALL
SELECT 'dim_student', COUNT(*) FROM dim_student
UNION ALL
SELECT 'dim_subject', COUNT(*) FROM dim_subject
UNION ALL
SELECT 'fact_student_performance', COUNT(*) FROM fact_student_performance;

-- Execute PL/SQL grading and dense-ranking procedure:
SET SERVEROUTPUT ON;
EXEC sp_calculate_student_grades;

-- Verify top-ranked students and <75% detained records:
SELECT subject_id, student_id, total_marks, attendance_pct, grade, pass_status, subject_rank
  FROM fact_student_performance
 WHERE subject_rank <= 3
 ORDER BY subject_id, subject_rank, student_id
 FETCH FIRST 20 ROWS ONLY;
