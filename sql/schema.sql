-- Star Schema DDL for SQLite (Local Verification)
-- Project #12: Student Performance and Attendance Dashboard

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_student_performance;
DROP TABLE IF EXISTS dim_subject;
DROP TABLE IF EXISTS dim_student;
DROP TABLE IF EXISTS dim_semester;

CREATE TABLE dim_semester (
    semester        INTEGER PRIMARY KEY,
    semester_label  TEXT NOT NULL,
    academic_year   TEXT NOT NULL,
    CONSTRAINT chk_dim_sem_range CHECK (semester BETWEEN 1 AND 6)
);

CREATE TABLE dim_student (
    student_id      TEXT PRIMARY KEY,
    student_name    TEXT NOT NULL,
    department      TEXT NOT NULL,
    semester        INTEGER NOT NULL,
    batch_year      INTEGER NOT NULL,
    gender          TEXT NOT NULL,
    CONSTRAINT chk_stu_dept CHECK (department IN ('CSE', 'ECE', 'ME', 'IT')),
    CONSTRAINT chk_stu_sem  CHECK (semester BETWEEN 1 AND 6),
    CONSTRAINT chk_stu_gen  CHECK (gender IN ('M', 'F')),
    CONSTRAINT fk_stu_sem   FOREIGN KEY (semester) REFERENCES dim_semester(semester)
);

CREATE TABLE dim_subject (
    subject_id      TEXT PRIMARY KEY,
    subject_name    TEXT NOT NULL,
    department      TEXT NOT NULL,
    semester        INTEGER NOT NULL,
    credits         INTEGER NOT NULL,
    max_marks       INTEGER NOT NULL,
    CONSTRAINT chk_subj_dept    CHECK (department IN ('CSE', 'ECE', 'ME', 'IT')),
    CONSTRAINT chk_subj_sem     CHECK (semester BETWEEN 1 AND 6),
    CONSTRAINT chk_subj_credits CHECK (credits IN (3, 4)),
    CONSTRAINT chk_subj_max     CHECK (max_marks = 100),
    CONSTRAINT fk_subj_sem      FOREIGN KEY (semester) REFERENCES dim_semester(semester)
);

CREATE TABLE fact_student_performance (
    performance_id      TEXT PRIMARY KEY,
    attendance_id       TEXT NOT NULL,
    student_id          TEXT NOT NULL,
    subject_id          TEXT NOT NULL,
    semester            INTEGER NOT NULL,
    classes_held        INTEGER NOT NULL,
    classes_attended    INTEGER NOT NULL,
    attendance_pct      REAL NOT NULL,
    mark_id             TEXT NOT NULL,
    internal_marks      INTEGER NOT NULL,
    external_marks      INTEGER NOT NULL,
    total_marks         REAL NOT NULL,
    is_absent           INTEGER NOT NULL,
    is_invalid_mark     INTEGER NOT NULL,
    exam_date           TEXT NOT NULL,
    department          TEXT NOT NULL,
    is_defaulter        INTEGER NOT NULL,
    attendance_status   TEXT NOT NULL,
    grade               TEXT NOT NULL,
    pass_status         TEXT NOT NULL,
    CONSTRAINT uq_fact_stu_subj_sem UNIQUE (student_id, subject_id, semester),
    CONSTRAINT chk_fact_classes     CHECK (classes_held > 0 AND classes_attended >= 0 AND classes_attended <= classes_held),
    CONSTRAINT chk_fact_att_pct     CHECK (attendance_pct >= 0 AND attendance_pct <= 100),
    CONSTRAINT chk_fact_marks       CHECK (total_marks >= 0 AND total_marks <= 100),
    CONSTRAINT chk_fact_flags       CHECK (is_absent IN (0, 1) AND is_invalid_mark IN (0, 1) AND is_defaulter IN (0, 1)),
    CONSTRAINT chk_fact_att_status  CHECK (attendance_status IN ('Defaulter <75%', 'Eligible >=75%')),
    CONSTRAINT chk_fact_grade       CHECK (grade IN ('O', 'A+', 'A', 'B+', 'B', 'C', 'D', 'F', 'DT')),
    CONSTRAINT chk_fact_pass        CHECK (pass_status IN ('Pass', 'Fail')),
    CONSTRAINT fk_fact_student      FOREIGN KEY (student_id) REFERENCES dim_student(student_id),
    CONSTRAINT fk_fact_subject      FOREIGN KEY (subject_id) REFERENCES dim_subject(subject_id),
    CONSTRAINT fk_fact_semester     FOREIGN KEY (semester) REFERENCES dim_semester(semester)
);

CREATE INDEX idx_fact_student    ON fact_student_performance(student_id);
CREATE INDEX idx_fact_subject    ON fact_student_performance(subject_id);
CREATE INDEX idx_fact_semester   ON fact_student_performance(semester);
CREATE INDEX idx_fact_department ON fact_student_performance(department);
