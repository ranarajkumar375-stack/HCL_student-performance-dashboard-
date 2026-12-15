"""Generate a complete Word (.docx) submission document containing verified KPIs,
tables, ER diagram, Python charts, and all 4 Power BI dashboard screenshots.
"""

import csv
import io
import json
from pathlib import Path
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
SCREENSHOTS_DIR = DOCS_DIR / "screenshots"


def add_image_safe(doc: Document, img_path: Path, width_inches: float) -> None:
    """Convert any image format to a clean PNG stream via Pillow before embedding in Word."""
    buf = io.BytesIO()
    with Image.open(img_path) as im:
        im.convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    doc.add_picture(buf, width=Inches(width_inches))


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Light Grid Accent 1"
    for c, h in enumerate(headers):
        cell = tbl.rows[0].cells[c]
        cell.text = h
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
    for r_idx, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            cell = tbl.rows[r_idx].cells[c]
            cell.text = str(val)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
    doc.add_paragraph()


def build_docx() -> Path:
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    dq_rows = list(csv.reader((REPORTS_DIR / "data_quality_log.csv").open(encoding="utf-8")))[1:]
    test_rows = list(csv.reader((REPORTS_DIR / "test_results.csv").open(encoding="utf-8")))[1:]

    doc = Document()

    # Title
    title = doc.add_heading("Project No. 12: Student Performance and Attendance Dashboard", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub = doc.add_paragraph("Domain: HR and Education  |  B.Tech 2nd Year Data Analytics\nGitHub: https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 1. Problem Statement
    doc.add_heading("1. Problem Statement", level=1)
    doc.add_paragraph(
        "Academic institutions often struggle to monitor student outcomes effectively because examination marks, "
        "attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics "
        "workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance "
        "threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project "
        "builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and Power BI Desktop to "
        "consolidate academic data and support timely student intervention."
    )

    # 2. Core KPIs
    doc.add_heading("2. Verified KPIs & Results", level=1)
    kpi_rows = [[k, str(v)] for k, v in kpis.items()]
    add_table(doc, ["KPI", "Verified Value"], kpi_rows)

    # 3. ER Diagram
    doc.add_heading("3. ER / Star-Schema Diagram", level=1)
    doc.add_paragraph(
        "Central fact table fact_student_performance (2,400 rows) connected via 1:N relationships to "
        "dim_student (600), dim_subject (96), and dim_semester (6)."
    )
    er_path = DOCS_DIR / "ER_Diagram.png"
    if er_path.exists():
        add_image_safe(doc, er_path, 6.2)
        doc.add_paragraph("Figure 1: Star Schema ER Diagram (docs/ER_Diagram.png)")

    # 4. Data Quality Report
    doc.add_heading("4. Data Cleaning & Quality Log", level=1)
    add_table(doc, ["Issue", "Rule Applied", "Rows Affected"], dq_rows)

    # 5. Python Exploratory Charts
    doc.add_page_break()
    doc.add_heading("5. Python Exploratory Analysis Charts", level=1)
    charts = [
        ("01_semester_pass_trend.png", "Figure 2: Semester-Wise Pass Rate & Average Marks Trend"),
        ("02_dept_avg_marks.png", "Figure 3: Department-Wise Average Exam Marks & Pass Rate"),
        ("03_attendance_vs_marks.png", "Figure 4: Attendance % vs. Exam Marks (Pearson r = 0.4999)"),
        ("04_subject_fail_absent_rates.png", "Figure 5: Top 10 Subjects by Failure & Absenteeism Rates"),
    ]
    for fname, cap in charts:
        cp = CHARTS_DIR / fname
        if cp.exists():
            add_image_safe(doc, cp, 5.8)
            doc.add_paragraph(cap)

    # 6. Power BI Dashboard Screenshots
    doc.add_page_break()
    doc.add_heading("6. Power BI Dashboard Screenshots", level=1)
    shots = [
        ("p1_executive_overview.jpg", "Figure 6: Page 1 — Executive Overview (5 KPIs, Synced Slicers, Dept Colors)"),
        ("p2_subject_performance.jpg", "Figure 7: Page 2 — Subject Performance & Toppers (Stacked Bar & Dense Rank Matrix)"),
        ("p3_attendance_defaulters.jpg", "Figure 8: Page 3 — Attendance Defaulters <75% & Scatter Plot"),
        ("p4_student_detail.jpg", "Figure 9: Page 4 — Student Detail (Drill-Through & Back Navigation)"),
    ]
    for fname, cap in shots:
        sp = SCREENSHOTS_DIR / fname
        if sp.exists():
            add_image_safe(doc, sp, 6.2)
            doc.add_paragraph(cap)

    # 7. Automated Test Results
    doc.add_heading("7. Automated Testing & Verification (6/6 PASS)", level=1)
    add_table(doc, ["Test ID", "Test Name", "Status", "Details"], test_rows)

    # 8. Insights & Recommendations
    doc.add_heading("8. Key Insights & Recommendations", level=1)
    for bullet in [
        "Overall Pass Rate is 97.0% across 600 students (2,400 records), with CSE leading at 97.33% pass rate (70.77 avg marks).",
        "694 records (290 unique students) fall below the mandatory 75% attendance threshold.",
        "Attendance % and Exam Marks show a positive Pearson correlation of r = 0.4999 (>=90% band averages 78.73 marks vs 55.71 for <60%).",
        "ECE401 - Communication Systems has the highest failure rate (20.00%) and absenteeism (16.00%).",
        "Recommendations: Introduce mid-semester attendance alerts at <80%, schedule remedial labs for ECE401, and enforce ERP input validation.",
    ]:
        p = doc.add_paragraph(bullet, style="List Bullet")
        for r in p.runs:
            r.font.size = Pt(10.5)

    out_path = DOCS_DIR / "Project_12_Submission_Document.docx"
    doc.save(out_path)
    print(f"Saved Word submission document to {out_path}")
    return out_path


if __name__ == "__main__":
    build_docx()
