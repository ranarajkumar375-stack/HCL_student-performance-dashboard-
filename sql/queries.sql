-- Analytical SQL Queries for Student Performance and Attendance Dashboard
-- Target Engine: SQLite (local verification) with Oracle SQL syntax notes in comments.
-- Note on Oracle differences:
--   - Use NVL(col, 0) in Oracle instead of COALESCE(col, 0).
--   - Use FETCH FIRST N ROWS ONLY in Oracle 12c+ instead of LIMIT N.
--   - Use SEQUENCE / GENERATED ALWAYS AS IDENTITY in Oracle for surrogate keys.

-- ============================================================================
-- QUERY 1: q1_overall_and_dept_pass_rates
-- Overall and department-wise pass rates, average marks, and attendance.
-- Oracle note: Oracle supports GROUP BY ROLLUP(department) directly;
-- UNION ALL is used here for cross-engine compatibility.
-- ============================================================================
WITH dept_and_overall AS (
    SELECT
        f.department,
        COUNT(*) AS total_records,
        SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) AS passed_count,
        ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct,
        ROUND(AVG(f.total_marks), 2) AS avg_marks,
        ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct
    FROM fact_student_performance f
    GROUP BY f.department
    UNION ALL
    SELECT
        'OVERALL' AS department,
        COUNT(*) AS total_records,
        SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) AS passed_count,
        ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct,
        ROUND(AVG(f.total_marks), 2) AS avg_marks,
        ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct
    FROM fact_student_performance f
)
SELECT
    department,
    total_records,
    passed_count,
    pass_rate_pct,
    avg_marks,
    avg_attendance_pct
FROM dept_and_overall
ORDER BY CASE WHEN department = 'OVERALL' THEN 1 ELSE 0 END, pass_rate_pct DESC;

-- ============================================================================
-- QUERY 2: q2_low_attendance_defaulters
-- Low-attendance (<75%) defaulter list by department and semester.
-- ============================================================================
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
WHERE f.attendance_pct < 75.0
ORDER BY f.department, f.semester, f.attendance_pct ASC, f.student_id;

-- ============================================================================
-- QUERY 3: q3_subject_toppers_dense_rank
-- Top 5 subject toppers per subject handling rank ties with DENSE_RANK().
-- Oracle note: Identical window function syntax in Oracle 9i+.
-- ============================================================================
WITH ranked_students AS (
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
FROM ranked_students
WHERE subject_rank <= 5
ORDER BY department, semester, subject_id, subject_rank, student_id;

-- ============================================================================
-- QUERY 4: q4_attendance_band_vs_marks
-- Attendance-band vs average marks and pass rate comparison using CASE.
-- ============================================================================
SELECT
    CASE
        WHEN f.attendance_pct < 60.0 THEN '1. Critical (<60%)'
        WHEN f.attendance_pct < 75.0 THEN '2. Defaulter (60%-74.99%)'
        WHEN f.attendance_pct < 90.0 THEN '3. Regular (75%-89.99%)'
        ELSE '4. High (>=90%)'
    END AS attendance_band,
    COUNT(*) AS record_count,
    ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct,
    ROUND(AVG(f.total_marks), 2) AS avg_marks,
    ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct
FROM fact_student_performance f
GROUP BY attendance_band
ORDER BY attendance_band;

-- ============================================================================
-- QUERY 5: q5_semester_trend_lag
-- Semester-over-semester average score change using the LAG() window function.
-- Oracle note: Use NVL(avg_marks - prev_sem_avg_marks, 0) instead of COALESCE.
-- ============================================================================
WITH sem_summary AS (
    SELECT
        f.semester,
        d.semester_label,
        COUNT(*) AS total_records,
        ROUND(AVG(f.total_marks), 2) AS avg_marks,
        ROUND(AVG(f.attendance_pct), 2) AS avg_attendance_pct,
        ROUND(100.0 * SUM(CASE WHEN f.pass_status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_rate_pct
    FROM fact_student_performance f
    JOIN dim_semester d ON f.semester = d.semester
    GROUP BY f.semester, d.semester_label
)
SELECT
    semester,
    semester_label,
    total_records,
    avg_marks,
    LAG(avg_marks) OVER (ORDER BY semester) AS prev_sem_avg_marks,
    ROUND(COALESCE(avg_marks - LAG(avg_marks) OVER (ORDER BY semester), 0.0), 2) AS sem_score_change,
    avg_attendance_pct,
    pass_rate_pct
FROM sem_summary
ORDER BY semester;

-- ============================================================================
-- QUERY 6: q6_subject_absenteeism_and_failure
-- Subject-wise absenteeism and failure rates.
-- ============================================================================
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
GROUP BY f.subject_id, sub.subject_name, f.department, f.semester
ORDER BY fail_rate_pct DESC, absent_rate_pct DESC, f.subject_id;

-- ============================================================================
-- QUERY 7: q7_grade_audit_sample_20
-- 20-student grade audit sample for manual hand-check verification.
-- Oracle note: Replace LIMIT 20 with FETCH FIRST 20 ROWS ONLY.
-- ============================================================================
SELECT
    f.performance_id,
    f.student_id,
    s.student_name,
    f.department,
    f.semester,
    f.subject_id,
    sub.subject_name,
    f.attendance_pct,
    f.attendance_status,
    f.internal_marks,
    f.external_marks,
    f.total_marks,
    f.is_absent,
    f.is_invalid_mark,
    f.grade,
    f.pass_status
FROM fact_student_performance f
JOIN dim_student s ON f.student_id = s.student_id
JOIN dim_subject sub ON f.subject_id = sub.subject_id
ORDER BY f.performance_id
LIMIT 20;
