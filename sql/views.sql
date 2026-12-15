-- SQLite-Compatible Views for Local Verification (mirrors sql/oracle_views.sql)

DROP VIEW IF EXISTS vw_dept_pass_rates;
DROP VIEW IF EXISTS vw_low_attendance_defaulters;
DROP VIEW IF EXISTS vw_subject_toppers;
DROP VIEW IF EXISTS vw_semester_trends;
DROP VIEW IF EXISTS vw_subject_absenteeism;

CREATE VIEW vw_dept_pass_rates AS
SELECT
    f.department,
    COUNT(*) AS total_records,
    SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) AS passed_count,
    ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct,
    ROUND(AVG(f.total_marks), 2) AS avg_marks,
    ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct
FROM fact_student_performance f
GROUP BY f.department;

CREATE VIEW vw_low_attendance_defaulters AS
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

CREATE VIEW vw_subject_toppers AS
WITH ranked AS (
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
SELECT * FROM ranked WHERE subject_rank <= 5;

CREATE VIEW vw_semester_trends AS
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

CREATE VIEW vw_subject_absenteeism AS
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
