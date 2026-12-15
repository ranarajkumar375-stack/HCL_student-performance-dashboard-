-- Self-Contained Oracle Live SQL Demo Script (https://livesql.oracle.com/)
-- Project #12: Student Performance and Attendance Dashboard
-- Paste this entire script into Oracle Live SQL and click "Run" to execute
-- DDL, sample inserts, sp_calculate_student_grades, views, and verification queries.

-- 1. Create Star Schema Tables
CREATE TABLE dim_semester (
    semester        NUMBER(2)     CONSTRAINT pk_dim_semester PRIMARY KEY,
    semester_label  VARCHAR2(20)  NOT NULL,
    academic_year   VARCHAR2(20)  NOT NULL
);

CREATE TABLE dim_student (
    student_id      VARCHAR2(15)  CONSTRAINT pk_dim_student PRIMARY KEY,
    student_name    VARCHAR2(100) NOT NULL,
    department      VARCHAR2(10)  NOT NULL,
    semester        NUMBER(2)     NOT NULL REFERENCES dim_semester(semester),
    batch_year      NUMBER(4)     NOT NULL,
    gender          VARCHAR2(5)   NOT NULL
);

CREATE TABLE dim_subject (
    subject_id      VARCHAR2(15)  CONSTRAINT pk_dim_subject PRIMARY KEY,
    subject_name    VARCHAR2(100) NOT NULL,
    department      VARCHAR2(10)  NOT NULL,
    semester        NUMBER(2)     NOT NULL REFERENCES dim_semester(semester),
    credits         NUMBER(2)     NOT NULL,
    max_marks       NUMBER(3)     NOT NULL
);

CREATE TABLE fact_student_performance (
    performance_id      VARCHAR2(15)  CONSTRAINT pk_fact_perf PRIMARY KEY,
    attendance_id       VARCHAR2(15)  NOT NULL,
    student_id          VARCHAR2(15)  NOT NULL REFERENCES dim_student(student_id),
    subject_id          VARCHAR2(15)  NOT NULL REFERENCES dim_subject(subject_id),
    semester            NUMBER(2)     NOT NULL REFERENCES dim_semester(semester),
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
    subject_rank        NUMBER(4)
);

-- 2. Insert Representative Sample Records (Tied Toppers, <75% Defaulter, Absent Student)
INSERT INTO dim_semester VALUES (1, 'Semester 1', 'Year 1');

INSERT INTO dim_student VALUES ('BT25CSE001', 'Khushi Saxena', 'CSE', 1, 2025, 'F');
INSERT INTO dim_student VALUES ('BT25CSE002', 'Sakshi Joshi',  'CSE', 1, 2025, 'F');
INSERT INTO dim_student VALUES ('BT25CSE003', 'Dev Das',       'CSE', 1, 2025, 'M');
INSERT INTO dim_student VALUES ('BT25CSE004', 'Rohan Mehta',   'CSE', 1, 2025, 'M');

INSERT INTO dim_subject VALUES ('CSE104', 'Engineering Physics', 'CSE', 1, 4, 100);

INSERT INTO fact_student_performance VALUES ('PERF00001','ATT00001','BT25CSE001','CSE104',1,50,49,98.00,'MRK00001',29,69,98,0,0,DATE '2025-12-10','CSE',0,'Eligible >=75%','A+','Pass',NULL);
INSERT INTO fact_student_performance VALUES ('PERF00002','ATT00002','BT25CSE002','CSE104',1,55,49,89.09,'MRK00002',29,69,98,0,0,DATE '2025-12-10','CSE',0,'Eligible >=75%','A+','Pass',NULL);
INSERT INTO fact_student_performance VALUES ('PERF00003','ATT00003','BT25CSE003','CSE104',1,50,32,64.00,'MRK00003',22,48,70,0,0,DATE '2025-12-10','CSE',1,'Defaulter <75%','B+','Pass',NULL);
INSERT INTO fact_student_performance VALUES ('PERF00004','ATT00004','BT25CSE004','CSE104',1,50,42,84.00,'MRK00004',15,0,0,1,0,DATE '2025-12-10','CSE',0,'Eligible >=75%','F','Fail',NULL);

-- 3. Create & Execute PL/SQL Stored Procedure
CREATE OR REPLACE PROCEDURE sp_calculate_student_grades (
    p_semester IN NUMBER DEFAULT NULL
) AS
BEGIN
    UPDATE fact_student_performance
       SET is_defaulter = CASE WHEN attendance_pct < 75 THEN 1 ELSE 0 END,
           attendance_status = CASE WHEN attendance_pct < 75 THEN 'Defaulter <75%' ELSE 'Eligible >=75%' END,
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

    MERGE INTO fact_student_performance f
    USING (
        SELECT performance_id,
               DENSE_RANK() OVER (
                   PARTITION BY subject_id
                   ORDER BY total_marks DESC
               ) AS calc_rank
          FROM fact_student_performance
         WHERE p_semester IS NULL OR semester = p_semester
    ) r
    ON (f.performance_id = r.performance_id)
    WHEN MATCHED THEN
        UPDATE SET f.subject_rank = r.calc_rank;

    COMMIT;
END sp_calculate_student_grades;
/

BEGIN
    sp_calculate_student_grades(1);
END;
/

-- 4. Verify Results (Tied Rank 1, <75% 'DT' Detention, Absent 'F')
SELECT f.student_id, s.student_name, f.subject_id, f.attendance_pct,
       f.total_marks, f.is_absent, f.grade, f.pass_status, f.subject_rank
  FROM fact_student_performance f
  JOIN dim_student s ON f.student_id = s.student_id
 ORDER BY f.subject_rank, f.student_id;
