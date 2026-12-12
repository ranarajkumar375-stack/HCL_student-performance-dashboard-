"""Compute KPIs, generate 4 high-resolution charts, and export a 20-student hand-check CSV.

Assumptions:
1. Pass criterion: Student is present (is_absent == 0) AND cleaned total_marks >= 40.
   (Note: Low-attendance <75% is tracked via is_defaulter / attendance_status, while
   the cleaned dataset keeps academic exam pass_status separate from detention rules.)
2. Letter grade scale on cleaned total_marks [0, 100]:
   is_absent == 1 or <40 -> 'F', 40-49.99 -> 'D', 50-59.99 -> 'C',
   60-69.99 -> 'B', 70-79.99 -> 'B+', 80-89.99 -> 'A', 90-100 -> 'A+'.
3. Pearson correlation between attendance_pct and total_marks is computed on
   non-absent records (is_absent == 0) so absent '0' placeholders do not distort
   the linear relationship.
4. Top Performing Department is ranked by highest pass_rate_pct, with avg_marks
   as tie-breaker.
5. Highest-Fail Subject is ranked by highest fail_rate_pct (ties broken by fail_count).
6. Low-Attendance Defaulter Count (<75%) counts student-subject records with
   attendance_pct < 75.0 (694 records); unique student count is also included for clarity.
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def expected_grade_rule(is_absent: int, total_marks: float) -> str:
    """Independent reference implementation of the grading scale for hand-check audit."""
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


def run_analysis(raw_dir: Path, clean_dir: Path, reports_dir: Path) -> None:
    charts_dir = reports_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    dim_student = pd.read_csv(clean_dir / "dim_student.csv")
    dim_subject = pd.read_csv(clean_dir / "dim_subject.csv")
    fact = pd.read_csv(clean_dir / "fact_student_performance.csv")
    raw_marks = pd.read_csv(raw_dir / "exam_marks.csv", dtype=str).drop_duplicates(
        subset=["student_id", "subject_id"], keep="first"
    )

    # 1. Compute KPIs
    total_students = int(dim_student["student_id"].nunique())
    total_records = int(len(fact))
    overall_pass_rate = round(float((fact["pass_status"] == "Pass").mean() * 100), 2)
    avg_attendance = round(float(fact["attendance_pct"].mean()), 2)
    defaulter_record_count = int((fact["attendance_pct"] < 75.0).sum())
    defaulter_unique_students = int(fact.loc[fact["attendance_pct"] < 75.0, "student_id"].nunique())

    dept_stats = (
        fact.groupby("department", as_index=False)
        .agg(
            pass_rate=("pass_status", lambda s: (s == "Pass").mean() * 100),
            avg_marks=("total_marks", "mean"),
        )
        .sort_values(["pass_rate", "avg_marks"], ascending=[False, False])
    )
    top_dept_row = dept_stats.iloc[0]
    top_dept = f"{top_dept_row['department']} ({top_dept_row['pass_rate']:.2f}% pass, {top_dept_row['avg_marks']:.2f} avg marks)"

    subj_stats = (
        fact.merge(dim_subject[["subject_id", "subject_name"]], on="subject_id", how="left")
        .groupby(["subject_id", "subject_name"], as_index=False)
        .agg(
            enrolled=("performance_id", "count"),
            fail_count=("pass_status", lambda s: (s == "Fail").sum()),
            absent_count=("is_absent", "sum"),
        )
    )
    subj_stats["fail_rate_pct"] = (subj_stats["fail_count"] / subj_stats["enrolled"]) * 100
    subj_stats["absent_rate_pct"] = (subj_stats["absent_count"] / subj_stats["enrolled"]) * 100
    subj_stats = subj_stats.sort_values(["fail_rate_pct", "fail_count"], ascending=[False, False])
    worst_subj = subj_stats.iloc[0]
    highest_fail_subject = (
        f"{worst_subj['subject_id']} - {worst_subj['subject_name']} "
        f"({worst_subj['fail_rate_pct']:.2f}% fail rate)"
    )

    present_df = fact[fact["is_absent"] == 0]
    pearson_r = round(float(present_df["attendance_pct"].corr(present_df["total_marks"])), 4)

    kpis = {
        "Total Students": total_students,
        "Total Exam Records": total_records,
        "Overall Pass Rate %": overall_pass_rate,
        "Average Attendance %": avg_attendance,
        "Low-Attendance Defaulter Count (<75%)": defaulter_record_count,
        "Unique Students with <75% Attendance": defaulter_unique_students,
        "Top Performing Department": top_dept,
        "Highest-Fail Subject": highest_fail_subject,
        "Pearson Correlation (Attendance % vs Marks)": pearson_r,
    }
    (reports_dir / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    # 2. Chart 1: Semester Pass Rate & Avg Marks Trend
    sem_df = (
        fact.groupby("semester", as_index=False)
        .agg(
            pass_rate=("pass_status", lambda s: (s == "Pass").mean() * 100),
            avg_marks=("total_marks", "mean"),
        )
        .sort_values("semester")
    )
    fig, ax1 = plt.subplots(figsize=(9, 5), dpi=200)
    ax1.plot(sem_df["semester"], sem_df["pass_rate"], marker="o", linewidth=2.5, color="#1f77b4", label="Pass Rate (%)")
    ax1.set_title("Semester-Wise Pass Rate & Average Marks Trend", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("Semester", fontsize=11)
    ax1.set_ylabel("Pass Rate (%)", color="#1f77b4", fontsize=11)
    ax1.set_ylim(90, 101)
    ax1.set_xticks(sem_df["semester"])
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for _, r in sem_df.iterrows():
        ax1.annotate(f"{r['pass_rate']:.2f}%", (r["semester"], r["pass_rate"]),
                     textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color="#1f77b4")

    ax2 = ax1.twinx()
    ax2.plot(sem_df["semester"], sem_df["avg_marks"], marker="s", linestyle="--", linewidth=2, color="#ff7f0e", label="Avg Marks")
    ax2.set_ylabel("Average Marks (out of 100)", color="#ff7f0e", fontsize=11)
    ax2.set_ylim(60, 80)
    for _, r in sem_df.iterrows():
        ax2.annotate(f"{r['avg_marks']:.1f}", (r["semester"], r["avg_marks"]),
                     textcoords="offset points", xytext=(0, -14), ha="center", fontsize=9, color="#d95f02")
    fig.tight_layout()
    fig.savefig(charts_dir / "01_semester_pass_trend.png", dpi=200)
    plt.close(fig)

    # 3. Chart 2: Department-Wise Average Marks & Pass Rate
    dept_plot = dept_stats.sort_values("avg_marks", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 5), dpi=200)
    bars = ax.bar(dept_plot["department"], dept_plot["avg_marks"], color=["#2b8cbe", "#41b6c4", "#7fcdbb", "#a1dab4"], edgecolor="#333333")
    ax.set_title("Department-Wise Average Exam Marks & Pass Rate", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Department", fontsize=11)
    ax.set_ylabel("Average Total Marks", fontsize=11)
    ax.set_ylim(0, 88)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, (_, r) in zip(bars, dept_plot.iterrows()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2,
                f"{r['avg_marks']:.2f}\n({r['pass_rate']:.1f}% pass)",
                ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(charts_dir / "02_dept_avg_marks.png", dpi=200)
    plt.close(fig)

    # 4. Chart 3: Attendance % vs Exam Marks Scatter
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=200)
    elig = present_df[present_df["attendance_pct"] >= 75.0]
    defa = present_df[present_df["attendance_pct"] < 75.0]
    ax.scatter(elig["attendance_pct"], elig["total_marks"], alpha=0.45, s=22, color="#2ca02c", label="Eligible (>=75%)")
    ax.scatter(defa["attendance_pct"], defa["total_marks"], alpha=0.55, s=22, color="#d62728", label="Defaulter (<75%)")
    ax.axvline(75.0, color="#333333", linestyle="--", linewidth=1.5, label="75% Attendance Threshold")
    ax.set_title(f"Attendance % vs. Exam Marks (Pearson r = {pearson_r:.4f})", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Attendance (%)", fontsize=11)
    ax.set_ylabel("Total Exam Marks (out of 100)", fontsize=11)
    ax.set_xlim(30, 103)
    ax.set_ylim(0, 105)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(charts_dir / "03_attendance_vs_marks.png", dpi=200)
    plt.close(fig)

    # 5. Chart 4: Top 10 Subjects by Failure & Absenteeism Rates
    top10_fail = subj_stats.head(10).sort_values("fail_rate_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 6), dpi=200)
    y_pos = range(len(top10_fail))
    labels = [f"{r['subject_id']} ({r['subject_name'][:22]})" for _, r in top10_fail.iterrows()]
    h = 0.38
    b1 = ax.barh([y + h / 2 for y in y_pos], top10_fail["fail_rate_pct"], height=h, color="#e34a33", label="Fail Rate (%)")
    b2 = ax.barh([y - h / 2 for y in y_pos], top10_fail["absent_rate_pct"], height=h, color="#fdbb84", label="Absent Rate (%)")
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_title("Top 10 Subjects by Failure Rate & Absenteeism Rate", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Percentage (%)", fontsize=11)
    ax.set_xlim(0, max(top10_fail["fail_rate_pct"].max() + 5, 20))
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for bar in b1:
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2, f"{bar.get_width():.1f}%", va="center", fontsize=8)
    for bar in b2:
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2, f"{bar.get_width():.1f}%", va="center", fontsize=8)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(charts_dir / "04_subject_fail_absent_rates.png", dpi=200)
    plt.close(fig)

    # 6. Export 20 diverse students for manual hand-check
    merged_check = fact.merge(
        dim_student[["student_id", "student_name"]], on="student_id", how="left"
    ).merge(
        raw_marks[["student_id", "subject_id", "total_marks"]].rename(columns={"total_marks": "raw_total_marks"}),
        on=["student_id", "subject_id"],
        how="left",
    )

    absent_sample = merged_check[merged_check["is_absent"] == 1].head(5)
    defaulter_sample = merged_check[(merged_check["is_defaulter"] == 1) & (merged_check["is_absent"] == 0)].head(5)
    invalid_sample = merged_check[merged_check["is_invalid_mark"] == 1].head(3)
    # Tied toppers (students sharing max marks in CSE101)
    cse101_max = merged_check.loc[merged_check["subject_id"] == "CSE101", "total_marks"].max()
    tied_sample = merged_check[(merged_check["subject_id"] == "CSE101") & (merged_check["total_marks"] == cse101_max)].head(2)
    # Fill remaining up to 20 with regular passing records across departments
    picked_ids = set(pd.concat([absent_sample, defaulter_sample, invalid_sample, tied_sample])["performance_id"])
    regular_sample = merged_check[~merged_check["performance_id"].isin(picked_ids) & (merged_check["pass_status"] == "Pass")].head(20 - len(picked_ids))

    hand_check = pd.concat([absent_sample, defaulter_sample, invalid_sample, tied_sample, regular_sample], ignore_index=True).head(20)
    hand_check["expected_grade"] = hand_check.apply(
        lambda r: expected_grade_rule(int(r["is_absent"]), float(r["total_marks"])), axis=1
    )
    hand_check = hand_check.rename(columns={"grade": "calculated_grade"})
    hand_check["matches"] = hand_check["expected_grade"] == hand_check["calculated_grade"]

    cols = [
        "performance_id", "student_id", "student_name", "department", "semester", "subject_id",
        "attendance_pct", "attendance_status", "raw_total_marks", "total_marks",
        "is_absent", "is_invalid_mark", "expected_grade", "calculated_grade", "matches",
    ]
    hand_check[cols].to_csv(reports_dir / "hand_check_20_students.csv", index=False)

    print("Saved KPIs to reports/kpis.json:")
    print(json.dumps(kpis, indent=2))
    print("\nSaved 4 PNG charts to reports/charts/")
    print(f"Saved 20-student hand-check CSV ({int(hand_check['matches'].sum())}/20 matched)")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    run_analysis(root / "data" / "raw", root / "data" / "clean", root / "reports")
