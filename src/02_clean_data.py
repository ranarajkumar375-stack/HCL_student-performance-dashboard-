"""Clean raw student, subject, attendance, and exam marks CSVs into star-schema tables.

Reads from data/raw/, applies documented data-quality fixes without silently dropping
valid rows, writes star-schema CSVs to data/clean/, and logs row counts to
reports/data_quality_log.csv.
"""

from pathlib import Path
import pandas as pd


def assign_grade(row: pd.Series) -> str:
    """Assign letter grade from cleaned total_marks and absence status."""
    if row["is_absent"] == 1 or row["total_marks"] < 40:
        return "F"
    if row["total_marks"] < 50:
        return "D"
    if row["total_marks"] < 60:
        return "C"
    if row["total_marks"] < 70:
        return "B"
    if row["total_marks"] < 80:
        return "B+"
    if row["total_marks"] < 90:
        return "A"
    return "A+"


def clean_pipeline(raw_dir: Path, clean_dir: Path, reports_dir: Path) -> pd.DataFrame:
    clean_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    students = pd.read_csv(raw_dir / "students.csv", dtype=str)
    subjects = pd.read_csv(raw_dir / "subjects.csv")
    attendance = pd.read_csv(raw_dir / "attendance.csv")
    exam_marks = pd.read_csv(raw_dir / "exam_marks.csv", dtype=str)

    quality_log: list[dict[str, object]] = []

    # Rule 1a: Strip whitespace and uppercase department codes in students.csv
    orig_dept = students["department"].copy()
    students["department"] = students["department"].str.strip().str.upper()
    dept_fixed = int((orig_dept != students["department"]).sum())
    quality_log.append({
        "issue": "Inconsistent department casing/whitespace in students",
        "rule_applied": "Trimmed whitespace and converted department to uppercase",
        "rows_affected": dept_fixed,
    })

    # Rule 1b: Strip whitespace and standardize student_name to title case
    orig_name = students["student_name"].copy()
    students["student_name"] = students["student_name"].str.strip().str.title()
    name_fixed = int((orig_name != students["student_name"]).sum())
    quality_log.append({
        "issue": "Inconsistent student name casing/whitespace in students",
        "rule_applied": "Trimmed whitespace and converted student_name to Title Case",
        "rows_affected": name_fixed,
    })

    students["semester"] = students["semester"].astype(int)
    students["batch_year"] = students["batch_year"].astype(int)

    # Rule 1c: Standardize department and subject_name whitespace in subjects.csv
    subjects["department"] = subjects["department"].str.strip().str.upper()
    subjects["subject_name"] = subjects["subject_name"].str.strip()

    # Rule 4a: Remove exact duplicate student-subject rows in attendance.csv
    att_before = len(attendance)
    attendance = attendance.drop_duplicates(subset=["student_id", "subject_id"], keep="first").copy()
    att_dups = att_before - len(attendance)
    quality_log.append({
        "issue": "Duplicate student-subject rows in attendance",
        "rule_applied": "Dropped exact duplicate (student_id, subject_id) rows keeping first",
        "rows_affected": att_dups,
    })

    # Rule 4b: Remove exact duplicate student-subject rows in exam_marks.csv
    mrk_before = len(exam_marks)
    exam_marks = exam_marks.drop_duplicates(subset=["student_id", "subject_id"], keep="first").copy()
    mrk_dups = mrk_before - len(exam_marks)
    quality_log.append({
        "issue": "Duplicate student-subject rows in exam_marks",
        "rule_applied": "Dropped exact duplicate (student_id, subject_id) rows keeping first",
        "rows_affected": mrk_dups,
    })

    # Rule 2: Flag absent ('AB') or NULL/empty total_marks with is_absent=1 and set numeric score to 0
    raw_total_str = exam_marks["total_marks"].fillna("").str.strip()
    absent_mask = raw_total_str.isin(["AB", ""])
    exam_marks["is_absent"] = absent_mask.astype(int)
    exam_marks["total_marks_num"] = pd.to_numeric(raw_total_str.where(~absent_mask, "0"), errors="coerce").fillna(0.0)
    exam_marks["internal_marks"] = pd.to_numeric(exam_marks["internal_marks"], errors="coerce").fillna(0).astype(int)
    exam_marks["external_marks"] = pd.to_numeric(
        exam_marks["external_marks"].replace("AB", "0"), errors="coerce"
    ).fillna(0).astype(int)
    quality_log.append({
        "issue": "Absent ('AB') or NULL total_marks in exam_marks",
        "rule_applied": "Set is_absent=1 and numeric total_marks=0 without dropping student rows",
        "rows_affected": int(absent_mask.sum()),
    })

    # Rule 3: Flag out-of-range marks (<0 or >100) and clip them to [0, 100]
    invalid_mask = (exam_marks["total_marks_num"] < 0) | (exam_marks["total_marks_num"] > 100)
    exam_marks["is_invalid_mark"] = invalid_mask.astype(int)
    exam_marks["total_marks"] = exam_marks["total_marks_num"].clip(lower=0.0, upper=100.0).round(2)
    quality_log.append({
        "issue": "Out-of-range total_marks (<0 or >100) in exam_marks",
        "rule_applied": "Set is_invalid_mark=1 and clipped total_marks to [0, 100]",
        "rows_affected": int(invalid_mask.sum()),
    })

    exam_marks["semester"] = exam_marks["semester"].astype(int)

    # Rule 5: Merge cleaned attendance and exam_marks per (student_id, subject_id, semester)
    fact = pd.merge(
        attendance[["attendance_id", "student_id", "subject_id", "semester", "classes_held", "classes_attended", "attendance_pct"]],
        exam_marks[["mark_id", "student_id", "subject_id", "semester", "internal_marks", "external_marks", "total_marks", "is_absent", "is_invalid_mark", "exam_date"]],
        on=["student_id", "subject_id", "semester"],
        how="inner",
    )

    # Bring in department from dim_student so fact table is self-contained for slicing
    fact = pd.merge(
        fact,
        students[["student_id", "department"]],
        on="student_id",
        how="left",
    )

    # Rule 6a: Add attendance_status ('Defaulter <75%' vs 'Eligible >=75%') and is_defaulter flag
    fact["is_defaulter"] = (fact["attendance_pct"] < 75.0).astype(int)
    fact["attendance_status"] = fact["is_defaulter"].map({1: "Defaulter <75%", 0: "Eligible >=75%"})
    quality_log.append({
        "issue": "Students below 75% attendance threshold",
        "rule_applied": "Flagged is_defaulter=1 and attendance_status='Defaulter <75%'",
        "rows_affected": int(fact["is_defaulter"].sum()),
    })

    # Rule 6b: Compute letter grade and pass_status ('Pass' if not absent and total_marks >= 40)
    fact["grade"] = fact.apply(assign_grade, axis=1)
    fact["pass_status"] = ((fact["is_absent"] == 0) & (fact["total_marks"] >= 40)).map({True: "Pass", False: "Fail"})
    fact.insert(0, "performance_id", [f"PERF{i:05d}" for i in range(1, len(fact) + 1)])

    # Build star-schema dimension tables
    dim_student = students[["student_id", "student_name", "department", "semester", "batch_year", "gender"]].copy()
    dim_subject = subjects[["subject_id", "subject_name", "department", "semester", "credits", "max_marks"]].copy()
    dim_semester = pd.DataFrame({
        "semester": sorted(dim_subject["semester"].unique()),
        "semester_label": [f"Semester {s}" for s in sorted(dim_subject["semester"].unique())],
        "academic_year": [f"Year {(s + 1) // 2}" for s in sorted(dim_subject["semester"].unique())],
    })

    # Save cleaned star-schema CSVs
    dim_student.to_csv(clean_dir / "dim_student.csv", index=False)
    dim_subject.to_csv(clean_dir / "dim_subject.csv", index=False)
    dim_semester.to_csv(clean_dir / "dim_semester.csv", index=False)
    fact.to_csv(clean_dir / "fact_student_performance.csv", index=False)

    # Save data quality log
    log_df = pd.DataFrame(quality_log, columns=["issue", "rule_applied", "rows_affected"])
    log_df.to_csv(reports_dir / "data_quality_log.csv", index=False)

    print("Saved star-schema tables to data/clean/:")
    print(f"  dim_student.csv              : {len(dim_student)} rows")
    print(f"  dim_subject.csv              : {len(dim_subject)} rows")
    print(f"  dim_semester.csv             : {len(dim_semester)} rows")
    print(f"  fact_student_performance.csv : {len(fact)} rows")
    print(f"Saved quality log to {reports_dir / 'data_quality_log.csv'}")
    return log_df


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    clean_pipeline(root / "data" / "raw", root / "data" / "clean", root / "reports")
