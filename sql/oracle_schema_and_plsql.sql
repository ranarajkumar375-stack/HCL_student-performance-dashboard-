-- Oracle SQL Star Schema DDL & PL/SQL Stored Procedure
-- Project #12: Student Performance and Attendance Dashboard

-- ============================================================================
-- 1. DROP EXISTING OBJECTS (Optional clean reset)
-- ============================================================================
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fact_student_performance CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_subject CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_student CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_semester CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

-- ============================================================================
-- 2. CREATE STAR SCHEMA TABLES
-- ============================================================================
CREATE TABLE dim_semester (
    semester        NUMBER(2)     CONSTRAINT pk_dim_semester PRIMARY KEY,
    semester_label  VARCHAR2(20)  NOT NULL,
    academic_year   VARCHAR2(20)  NOT NULL,
    CONSTRAINT chk_ora_sem_range CHECK (semester BETWEEN 1 AND 6)
);

CREATE TABLE dim_student (
    student_id      VARCHAR2(15)  CONSTRAINT pk_dim_student PRIMARY KEY,
    student_name    VARCHAR2(100) NOT NULL,
    department      VARCHAR2(10)  NOT NULL,
    semester        NUMBER(2)     NOT NULL,
    batch_year      NUMBER(4)     NOT NULL,
    gender          VARCHAR2(5)   NOT NULL,
    CONSTRAINT chk_ora_stu_dept CHECK (department IN ('CSE', 'ECE', 'ME', 'IT')),
    CONSTRAINT chk_ora_stu_sem  CHECK (semester BETWEEN 1 AND 6),
    CONSTRAINT chk_ora_stu_gen  CHECK (gender IN ('M', 'F')),
    CONSTRAINT fk_ora_stu_sem   FOREIGN KEY (semester) REFERENCES dim_semester(semester)
);

CREATE TABLE dim_subject (
    subject_id      VARCHAR2(15)  CONSTRAINT pk_dim_subject PRIMARY KEY,
    subject_name    VARCHAR2(100) NOT NULL,
    department      VARCHAR2(10)  NOT NULL,
    semester        NUMBER(2)     NOT NULL,
    credits         NUMBER(2)     NOT NULL,
    max_marks       NUMBER(3)     NOT NULL,
    CONSTRAINT chk_ora_subj_dept    CHECK (department IN ('CSE', 'ECE', 'ME', 'IT')),
    CONSTRAINT chk_ora_subj_sem     CHECK (semester BETWEEN 1 AND 6),
    CONSTRAINT chk_ora_subj_credits CHECK (credits IN (3, 4)),
    CONSTRAINT chk_ora_subj_max     CHECK (max_marks = 100),
    CONSTRAINT fk_ora_subj_sem      FOREIGN KEY (semester) REFERENCES dim_semester(semester)
);

CREATE TABLE fact_student_performance (
    performance_id      VARCHAR2(15)  CONSTRAINT pk_fact_perf PRIMARY KEY,
    attendance_id       VARCHAR2(15)  NOT NULL,
    student_id          VARCHAR2(15)  NOT NULL,
    subject_id          VARCHAR2(15)  NOT NULL,
    semester            NUMBER(2)     NOT NULL,
    classes_held        NUMBER(4)     NOT NULL,
    classes_attended    NUMBER(4)     NOT NULL,
    attendance_pct      NUMBER(5,2)   NOT NULL,
    mark_id             VARCHAR2(15)  NOT NULL,
    internal_marks      NUMBER(3)     NOT NULL,
    external_marks      NUMBER(3)     NOT NULL,
    total_marks         NUMBER(5,2)   NOT NULL,
    is_absent           NUMBER(1)     NOT NULL,
    is_invalid_mark     NUMBER(1)     NOT NULL,
    exam_date           DATE          NOT NULL,
    department          VARCHAR2(10)  NOT NULL,
    is_defaulter        NUMBER(1)     NOT NULL,
    attendance_status   VARCHAR2(20)  NOT NULL,
    grade               VARCHAR2(5)   NOT NULL,
    pass_status         VARCHAR2(10)  NOT NULL,
    subject_rank        NUMBER(4),
    CONSTRAINT uq_ora_stu_subj_sem  UNIQUE (student_id, subject_id, semester),
    CONSTRAINT chk_ora_classes      CHECK (classes_held > 0 AND classes_attended >= 0 AND classes_attended <= classes_held),
    CONSTRAINT chk_ora_att_pct      CHECK (attendance_pct BETWEEN 0 AND 100),
    CONSTRAINT chk_ora_marks        CHECK (total_marks BETWEEN 0 AND 100),
    CONSTRAINT chk_ora_flags        CHECK (is_absent IN (0, 1) AND is_invalid_mark IN (0, 1) AND is_defaulter IN (0, 1)),
    CONSTRAINT chk_ora_att_status   CHECK (attendance_status IN ('Defaulter <75%', 'Eligible >=75%')),
    CONSTRAINT chk_ora_grade        CHECK (grade IN ('O', 'A+', 'A', 'B+', 'B', 'C', 'D', 'F', 'DT')),
    CONSTRAINT chk_ora_pass         CHECK (pass_status IN ('Pass', 'Fail')),
    CONSTRAINT fk_ora_fact_student  FOREIGN KEY (student_id) REFERENCES dim_student(student_id),
    CONSTRAINT fk_ora_fact_subject  FOREIGN KEY (subject_id) REFERENCES dim_subject(subject_id),
    CONSTRAINT fk_ora_fact_semester FOREIGN KEY (semester)   REFERENCES dim_semester(semester)
);

-- ============================================================================
-- 3. PL/SQL STORED PROCEDURE: sp_calculate_student_grades
-- ============================================================================
-- Rules enforced:
--   1. Attendance < 75% -> Detained ('DT'), is_defaulter = 1, pass_status = 'Fail'.
--   2. Absent students (is_absent = 1) -> grade = 'F', pass_status = 'Fail'.
--   3. Eligible students (>= 75% attendance and present):
--        90-100: O | 80-89: A+ | 70-79: A | 60-69: B+ | 50-59: B | 40-49: C | <40: F
--   4. Ranks students per subject using DENSE_RANK() so tied scores share the same rank.

CREATE OR REPLACE PROCEDURE sp_calculate_student_grades (
    p_semester IN NUMBER DEFAULT NULL
) AS
BEGIN
    -- Step 1: Update attendance status, letter grades, and pass/fail status
    UPDATE fact_student_performance
       SET is_defaulter = CASE
               WHEN attendance_pct < 75 THEN 1
               ELSE 0
           END,
           attendance_status = CASE
               WHEN attendance_pct < 75 THEN 'Defaulter <75%'
               ELSE 'Eligible >=75%'
           END,
           grade = CASE
               WHEN attendance_pct < 75 THEN 'DT'
               WHEN is_absent = 1 OR total_marks < 40 THEN 'F'
               WHEN total_marks >= 90 THEN 'O'
               WHEN total_marks >= 80 THEN 'A+'
               WHEN total_marks >= 70 THEN 'A'
               WHEN total_marks >= 60 THEN 'B+'
               WHEN total_marks >= 50 THEN 'B'
               ELSE 'C'
           END,
           pass_status = CASE
               WHEN attendance_pct < 75 OR is_absent = 1 OR total_marks < 40 THEN 'Fail'
               ELSE 'Pass'
           END
     WHERE p_semester IS NULL OR semester = p_semester;

    -- Step 2: Rank students per subject using DENSE_RANK() to handle ties properly
    MERGE INTO fact_student_performance f
    USING (
        SELECT performance_id,
               DENSE_RANK() OVER (
                   PARTITION BY subject_id
                   ORDER BY total_marks DESC, attendance_pct DESC
               ) AS calc_rank
          FROM fact_student_performance
         WHERE p_semester IS NULL OR semester = p_semester
    ) r
    ON (f.performance_id = r.performance_id)
    WHEN MATCHED THEN
        UPDATE SET f.subject_rank = r.calc_rank;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('sp_calculate_student_grades completed successfully.');
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('Error in sp_calculate_student_grades: ' || SQLERRM);
        RAISE;
END sp_calculate_student_grades;
/
