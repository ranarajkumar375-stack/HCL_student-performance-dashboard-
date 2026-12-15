-- Oracle SQL Views for Student Performance and Attendance Dashboard
-- Run order:
--   1. @sql/oracle_schema_and_plsql.sql
--   2. Load data/clean/*.csv via SQL*Loader or SQL Developer Import Data
--   3. EXEC sp_calculate_student_grades;
--   4. @sql/oracle_views.sql

CREATE OR REPLACE VIEW vw_dept_pass_rates AS
SELECT
    f.department,
    COUNT(*) AS total_records,
    SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) AS passed_count,
    ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct,
    ROUND(AVG(f.total_marks), 2) AS avg_marks,
    ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct
FROM fact_student_performance f
GROUP BY f.department;

CREATE OR REPLACE VIEW vw_low_attendance_defaulters AS
SELECT
    f.department,
    f.semester,
    f.student_id,
    s.student_name,
    f.subject_id,
    sub.subject_name,
    f.classes_held,
    f.classes_attended,
    f.attendance_pct,
    f.total_marks,
    f.grade,
    f.pass_status
FROM fact_student_performance f
JOIN dim_student s ON f.student_id = s.student_id
JOIN dim_subject sub ON f.subject_id = sub.subject_id
WHERE f.attendance_pct < 75.0;

CREATE OR REPLACE VIEW vw_subject_toppers AS
SELECT
    subject_id,
    subject_name,
    department,
    semester,
    subject_rank,
    student_id,
    student_name,
    total_marks,
    attendance_pct
FROM (
    SELECT
        f.subject_id,
        sub.subject_name,
        f.department,
        f.semester,
        f.student_id,
        s.student_name,
        f.total_marks,
        f.attendance_pct,
        DENSE_RANK() OVER (
            PARTITION BY f.subject_id
            ORDER BY f.total_marks DESC
        ) AS subject_rank
    FROM fact_student_performance f
    JOIN dim_student s ON f.student_id = s.student_id
    JOIN dim_subject sub ON f.subject_id = sub.subject_id
    WHERE f.is_absent = 0
)
WHERE subject_rank <= 5;

CREATE OR REPLACE VIEW vw_semester_trends AS
SELECT
    f.semester,
    d.semester_label,
    COUNT(*) AS total_records,
    ROUND(AVG(f.total_marks), 2) AS avg_marks,
    ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct,
    ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct
FROM fact_student_performance f
JOIN dim_semester d ON f.semester = d.semester
GROUP BY f.semester, d.semester_label;

CREATE OR REPLACE VIEW vw_subject_absenteeism AS
SELECT
    f.subject_id,
    sub.subject_name,
    f.department,
    f.semester,
    COUNT(*) AS enrolled_count,
    SUM(f.is_absent) AS absent_count,
    ROUND(100.0 * SUM(f.is_absent) / COUNT(*), 2) AS absent_rate_pct,
    SUM(CASE WHEN f.pass_status = 'Fail' THEN 1 ELSE 0 END) AS fail_count,
    ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Fail' THEN 1 ELSE 0 END) / COUNT(*), 2) AS fail_rate_pct,
    ROUND(AVG(f.total_marks), 2) AS avg_marks
FROM fact_student_performance f
JOIN dim_subject sub ON f.subject_id = sub.subject_id
GROUP BY f.subject_id, sub.subject_name, f.department, f.semester;
