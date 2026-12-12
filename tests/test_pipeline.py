"""End-to-end data integrity and reconciliation tests for Student Performance & Attendance Dashboard."""

import csv
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
REPORTS_DIR = ROOT / "reports"
SQL_OUT_DIR = REPORTS_DIR / "sql_outputs"


def expected_grade_rule(is_absent: int, total_marks: float) -> str:
    """Independent reference grading scale."""
    if is_absent == 1 or total_marks < 40:
        return "F"
    if total_marks < 50:
        return "D"
    if total_marks < 60:
        return "C"
    if total_marks < 70:
        return "B"
    if total_marks < 80:
        return "B+"
    if total_marks < 90:
        return "A"
    return "A+"


def run_tests() -> int:
    dim_student = pd.read_csv(CLEAN_DIR / "dim_student.csv")
    dim_subject = pd.read_csv(CLEAN_DIR / "dim_subject.csv")
    dim_semester = pd.read_csv(CLEAN_DIR / "dim_semester.csv")
    fact = pd.read_csv(CLEAN_DIR / "fact_student_performance.csv")
    sql_q1 = pd.read_csv(SQL_OUT_DIR / "q1_overall_and_dept_pass_rates.csv")
    hand_check = pd.read_csv(REPORTS_DIR / "hand_check_20_students.csv")

    results: list[dict[str, str]] = []

    def record(test_id: str, test_name: str, passed: bool, details: str) -> None:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {test_id}: {test_name} -- {details}")
        results.append({
            "test_id": test_id,
            "test_name": test_name,
            "status": status,
            "details": details,
        })

    # Test 1: No duplicate (student_id, subject_id) keys in fact_student_performance.csv
    dup_count = int(fact.duplicated(subset=["student_id", "subject_id"]).sum())
    record(
        "T1",
        "No duplicate (student_id, subject_id) keys in fact table",
        dup_count == 0,
        f"duplicate_count={dup_count}",
    )

    # Test 2: No null/missing required IDs
    null_checks = {
        "dim_student.student_id": int(dim_student["student_id"].isna().sum()),
        "dim_subject.subject_id": int(dim_subject["subject_id"].isna().sum()),
        "dim_semester.semester": int(dim_semester["semester"].isna().sum()),
        "fact.performance_id": int(fact["performance_id"].isna().sum()),
        "fact.student_id": int(fact["student_id"].isna().sum()),
        "fact.subject_id": int(fact["subject_id"].isna().sum()),
        "fact.semester": int(fact["semester"].isna().sum()),
    }
    total_nulls = sum(null_checks.values())
    record(
        "T2",
        "No null/missing required IDs across dimension and fact tables",
        total_nulls == 0,
        f"total_null_ids={total_nulls}",
    )

    # Test 3: Valid value ranges (marks in [0, 100], attendance in [0, 100])
    bad_marks = int(((fact["total_marks"] < 0) | (fact["total_marks"] > 100) | fact["total_marks"].isna()).sum())
    bad_att = int(((fact["attendance_pct"] < 0) | (fact["attendance_pct"] > 100) | fact["attendance_pct"].isna()).sum())
    record(
        "T3",
        "Valid value ranges (total_marks and attendance_pct in [0, 100])",
        bad_marks == 0 and bad_att == 0,
        f"out_of_range_marks={bad_marks}, out_of_range_attendance={bad_att}",
    )

    # Test 4: Python total student count and pass rate match SQL query output
    py_students = int(dim_student["student_id"].nunique())
    py_records = int(len(fact))
    py_pass_rate = round(float((fact["pass_status"] == "Pass").mean() * 100), 2)

    overall_row = sql_q1[sql_q1["department"] == "OVERALL"].iloc[0]
    sql_records = int(overall_row["total_records"])
    sql_pass_rate = round(float(overall_row["pass_rate_pct"]), 2)
    sql_fact_students = int(fact["student_id"].nunique())

    match_counts = (py_students == sql_fact_students == 600) and (py_records == sql_records)
    match_pass_rate = abs(py_pass_rate - sql_pass_rate) < 0.01
    record(
        "T4",
        "Python student count and pass rate match SQL output",
        match_counts and match_pass_rate,
        f"py_students={py_students}, py_records={py_records}, sql_records={sql_records}, py_pass_rate={py_pass_rate}%, sql_pass_rate={sql_pass_rate}%",
    )

    # Test 5: Referential integrity (every fact row maps to a valid dimension key)
    missing_students = int((~fact["student_id"].isin(dim_student["student_id"])).sum())
    missing_subjects = int((~fact["subject_id"].isin(dim_subject["subject_id"])).sum())
    missing_semesters = int((~fact["semester"].isin(dim_semester["semester"])).sum())
    orphan_total = missing_students + missing_subjects + missing_semesters
    record(
        "T5",
        "Referential integrity from fact to all 3 dimensions",
        orphan_total == 0,
        f"missing_students={missing_students}, missing_subjects={missing_subjects}, missing_semesters={missing_semesters}",
    )

    # Test 6: All 20 rows in hand_check_20_students.csv pass automated grade and <75% detention checks
    row_count_ok = len(hand_check) == 20
    grade_mismatches = 0
    detention_mismatches = 0
    for _, row in hand_check.iterrows():
        exp_g = expected_grade_rule(int(row["is_absent"]), float(row["total_marks"]))
        if exp_g != str(row["calculated_grade"]) or str(row["expected_grade"]) != str(row["calculated_grade"]):
            grade_mismatches += 1
        expected_status = "Defaulter <75%" if float(row["attendance_pct"]) < 75.0 else "Eligible >=75%"
        if str(row["attendance_status"]) != expected_status:
            detention_mismatches += 1

    record(
        "T6",
        "20-student hand-check passes grade & <75% detention checks",
        row_count_ok and grade_mismatches == 0 and detention_mismatches == 0,
        f"rows={len(hand_check)}, grade_mismatches={grade_mismatches}, detention_mismatches={detention_mismatches}",
    )

    out_path = REPORTS_DIR / "test_results.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["test_id", "test_name", "status", "details"])
        writer.writeheader()
        writer.writerows(results)

    passed_all = all(r["status"] == "PASS" for r in results)
    print(f"\nSaved test results to {out_path} ({sum(r['status'] == 'PASS' for r in results)}/{len(results)} passed)")
    return 0 if passed_all else 1


if __name__ == "__main__":
    sys.exit(run_tests())
