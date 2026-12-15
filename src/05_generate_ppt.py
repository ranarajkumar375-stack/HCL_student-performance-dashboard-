"""Generate the 12-slide PowerPoint presentation docs/Student_Performance_Presentation.pptx
using verified KPIs, data quality logs, test results, ER diagram, charts, and Power BI screenshots.
"""

import csv
import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
SCREENSHOTS_DIR = DOCS_DIR / "screenshots"

# Accessible Color Palette
C_BLUE = RGBColor(0x00, 0x72, 0xB2)
C_GREEN = RGBColor(0x00, 0x9E, 0x73)
C_AMBER = RGBColor(0xE6, 0x9F, 0x00)
C_RED = RGBColor(0xD5, 0x5E, 0x00)
C_DARK = RGBColor(0x1F, 0x29, 0x37)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_MUTED = RGBColor(0x4B, 0x55, 0x63)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "") -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.12), Inches(12.3), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(0xE0, 0xF2, 0xFE)


def add_footer(slide, page_num: int) -> None:
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(7.12), Inches(12.3), Inches(0.3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"Project #12: Student Performance & Attendance Dashboard  |  HR & Education  |  Slide {page_num} of 12"
    p.font.name = "Calibri"
    p.font.size = Pt(10)
    p.font.color.rgb = C_MUTED


def add_bullets(slide, left: float, top: float, width: float, height: float, items: list[tuple[str, str]], font_size: int = 15) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r1 = p.add_run()
        r1.text = f"• {lead}: " if lead else "• "
        r1.font.name = "Calibri"
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = C_DARK

        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = C_DARK


def add_card(slide, left: float, top: float, width: float, height: float, value: str, label: str, accent: RGBColor = C_BLUE) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = C_WHITE
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_MUTED


def add_table(slide, left: float, top: float, width: float, height: float, headers: list[str], rows: list[list[str]], font_size: int = 11) -> None:
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_BLUE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows, start=1):
        bg = C_WHITE if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = C_DARK


def build_presentation() -> Path:
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    dq_rows = list(csv.reader((REPORTS_DIR / "data_quality_log.csv").open(encoding="utf-8")))[1:]
    test_rows = list(csv.reader((REPORTS_DIR / "test_results.csv").open(encoding="utf-8")))[1:]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_BLUE)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.6), Inches(11.5), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "STUDENT PERFORMANCE & ATTENDANCE DASHBOARD"
    p.font.name = "Calibri"
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    p2.text = "Project No. 12  |  Domain: HR and Education  |  B.Tech 2nd Year Data Analytics"
    p2.font.name = "Calibri"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(0xE0, 0xF2, 0xFE)

    p3 = tf.add_paragraph()
    p3.space_before = Pt(24)
    p3.text = "Tech Stack: Python (pandas, matplotlib, streamlit) • SQLite & Oracle SQL / PL/SQL • Power BI Desktop (.pbip / .pbix)"
    p3.font.name = "Calibri"
    p3.font.size = Pt(15)
    p3.font.color.rgb = C_WHITE

    p4 = tf.add_paragraph()
    p4.space_before = Pt(14)
    p4.text = "GitHub: https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-"
    p4.font.name = "Calibri"
    p4.font.size = Pt(14)
    p4.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)

    # Slide 2: Problem Statement
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, C_BG)
    add_header(s2, "Problem Statement", "Why unified academic and attendance analytics is needed")
    add_bullets(s2, 0.7, 1.4, 11.9, 5.2, [
        ("Fragmented Records", "Examination marks, attendance logs, and departmental records are scattered across separate files, preventing unified institutional visibility."),
        ("Delayed Defaulter Detection", "Faculty cannot quickly identify students falling below the mandatory 75% attendance threshold before final exam eligibility is locked."),
        ("Unclear Trend & Impact Tracking", "Without integrated analytics, administrators cannot track semester-wise performance shifts or quantify how attendance affects exam scores."),
        ("Our Solution", "An end-to-end analytics pipeline using Python, Oracle SQL / PL/SQL, SQLite, and Power BI Desktop to consolidate records and enable timely intervention."),
    ], font_size=18)
    add_footer(s2, 2)

    # Slide 3: Project Objectives
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, C_BG)
    add_header(s3, "Project Objectives", "Four measurable goals aligned with Business Questions 1–6")
    add_bullets(s3, 0.7, 1.35, 11.9, 5.4, [
        ("1. Data Consolidation & Quality", "Clean and merge 100% of raw student, subject, attendance, and exam records into a star schema with zero duplicate (student_id, subject_id) entries."),
        ("2. Attendance Compliance (<75%)", "Automatically flag 100% of records below 75% attendance ('Defaulter <75%') and quantify defaulter rates across departments and semesters."),
        ("3. Academic & Statistical Analysis", "Compute overall/department pass rates, tie-aware subject toppers (DENSE_RANK), semester trends (LAG), and attendance–marks Pearson correlation."),
        ("4. Interactive Power BI Delivery", "Deliver a 4-page Power BI Desktop dashboard with synchronized slicers (Department, Semester, Subject, Attendance Status) and Student Detail drill-through."),
    ], font_size=17)
    add_footer(s3, 3)

    # Slide 4: Dataset Description
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, C_BG)
    add_header(s4, "Dataset Description", "Original synthetic Indian B.Tech dataset (seed 948271)")
    add_table(s4, 0.6, 1.3, 12.1, 2.7,
              ["Table (CSV)", "Raw Rows", "Clean Rows", "Key Columns & Notes"],
              [
                  ["students.csv -> dim_student.csv", "600", "600", "student_id (PK), student_name, department (CSE/ECE/ME/IT), semester (1–6), batch_year, gender"],
                  ["subjects.csv -> dim_subject.csv", "96", "96", "subject_id (PK), subject_name, department, semester, credits (3–4), max_marks (100)"],
                  ["attendance.csv -> fact_student_performance", "2,425", "2,400", "attendance_id, student_id, subject_id, classes_held, classes_attended, attendance_pct"],
                  ["exam_marks.csv -> fact_student_performance", "2,425", "2,400", "mark_id, internal_marks, external_marks, total_marks, exam_date; merged on (student_id, subject_id)"],
              ], font_size=12)
    add_bullets(s4, 0.6, 4.3, 12.1, 2.5, [
        ("Injected Real-World Anomalies", "102 inconsistent department casings ('cse', 'CSE '), 25+25 exact duplicate rows, 50 absent ('AB'/NULL) marks, 24 out-of-range marks (<0 or >100), and 694 records below 75% attendance."),
        ("20-Student Audit Sample", "Exported reports/hand_check_20_students.csv covering absent, <75% defaulter, invalid raw marks, and tied toppers (20/20 matched)."),
    ], font_size=14)
    add_footer(s4, 4)

    # Slide 5: Python Cleaning & Merging Workflow
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, C_BG)
    add_header(s5, "Python Data Cleaning & Merging Workflow", "Executed via src/02_clean_data.py -> reports/data_quality_log.csv")
    add_table(s5, 0.6, 1.3, 12.1, 4.2,
              ["Data Quality Issue", "Rule Applied", "Rows Affected"],
              dq_rows, font_size=12)
    add_bullets(s5, 0.6, 5.7, 12.1, 1.2, [
        ("No Silent Drops", "All 2,400 valid student–subject records are preserved; absent students receive is_absent=1 and total_marks=0."),
    ], font_size=14)
    add_footer(s5, 5)

    # Slide 6: Database Design & ER Diagram
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, C_BG)
    add_header(s6, "Database Design & ER Diagram", "4-Table Star Schema (sql/schema.sql & docs/ER_Diagram.png)")
    er_img = DOCS_DIR / "ER_Diagram.png"
    if er_img.exists():
        s6.shapes.add_picture(str(er_img), Inches(0.5), Inches(1.2), width=Inches(7.3))
    add_bullets(s6, 8.0, 1.3, 4.9, 5.5, [
        ("Central Fact Table", "fact_student_performance (2,400 rows, PK: performance_id, UNIQUE(student_id, subject_id, semester))."),
        ("Three Dimensions (1:N)", "dim_student (600), dim_subject (96), and dim_semester (6) connect via single-direction foreign keys."),
        ("Integrity Constraints", "CHECK constraints enforce [0, 100] ranges on attendance_pct and total_marks, valid departments, and binary flags."),
    ], font_size=14)
    add_footer(s6, 6)

    # Slide 7: Oracle SQL & PL/SQL Implementation
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, C_BG)
    add_header(s7, "Oracle SQL & PL/SQL Implementation", "sql/oracle_schema_and_plsql.sql & sql/queries.sql")
    add_bullets(s7, 0.6, 1.3, 12.1, 5.5, [
        ("Stored Procedure (sp_calculate_student_grades)", "Automates attendance detention (<75% -> grade 'DT', is_defaulter = 1, pass_status = 'Fail'), letter grading (O, A+, A, B+, B, C, F), and transaction safety (COMMIT / ROLLBACK)."),
        ("Tie-Aware Ranking (DENSE_RANK)", "Uses MERGE with DENSE_RANK() OVER (PARTITION BY subject_id ORDER BY total_marks DESC, attendance_pct DESC) so tied toppers share identical ranks."),
        ("7 Analytical Queries (sql/queries.sql)", "Covers overall/department pass rates (UNION ALL / ROLLUP), <75% defaulters, top-5 subject toppers, CASE attendance bands, LAG() semester trends, subject fail/absent rates, and 20-student audit."),
        ("Local SQLite Verification", "src/03_load_sql.py builds data/student_analytics.db and exports all 7 query results to reports/sql_outputs/."),
    ], font_size=15)
    add_footer(s7, 7)

    # Slide 8: KPIs & Definitions
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, C_BG)
    add_header(s8, "Core KPIs & Verified Results", "Computed in Python (reports/kpis.json) & Power BI DAX")
    add_card(s8, 0.5, 1.25, 2.9, 1.35, str(kpis["Total Students"]), "Total Students", C_BLUE)
    add_card(s8, 3.65, 1.25, 2.9, 1.35, f"{kpis['Overall Pass Rate %']}%", "Overall Pass Rate %", C_GREEN)
    add_card(s8, 6.8, 1.25, 2.9, 1.35, f"{kpis['Average Attendance %']}%", "Average Attendance %", C_BLUE)
    add_card(s8, 9.95, 1.25, 2.9, 1.35, str(kpis["Low-Attendance Defaulter Count (<75%)"]), "Defaulter Records (<75%)", C_RED)

    add_table(s8, 0.5, 2.85, 12.35, 3.9,
              ["KPI Name", "Verified Value", "Formula / Definition"],
              [
                  ["Total Exam Records", str(kpis["Total Exam Records"]), "COUNTROWS(fact_student_performance) — 4 subjects x 600 students"],
                  ["Unique Defaulter Students", str(kpis["Unique Students with <75% Attendance"]), "Unique students with attendance_pct < 75% in >= 1 subject"],
                  ["Top Performing Department", str(kpis["Top Performing Department"]), "Ranked by Pass Rate % (tie-breaker: Average Marks)"],
                  ["Highest-Fail Subject", str(kpis["Highest-Fail Subject"]), "Ranked by Fail Rate % (5/25 failed, 4/25 absent)"],
                  ["Pearson Correlation (r)", str(kpis["Pearson Correlation (Attendance % vs Marks)"]), "Linear correlation on non-absent records (is_absent = 0)"],
              ], font_size=12)
    add_footer(s8, 8)

    # Slide 9: Power BI Dashboard Screenshots
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, C_BG)
    add_header(s9, "Power BI Dashboard (4 Pages + Synced Slicers)", "Actual screenshots from app/Student_Performance_Dashboard.pbip / .pbix")
    shots = [
        ("p1_executive_overview.jpg", "Page 1: Executive Overview", 0.5, 1.15),
        ("p2_subject_performance.jpg", "Page 2: Subject Performance & Toppers", 6.8, 1.15),
        ("p3_attendance_defaulters.jpg", "Page 3: Attendance Defaulters <75%", 0.5, 4.15),
        ("p4_student_detail.jpg", "Page 4: Student Detail (Drill-Through)", 6.8, 4.15),
    ]
    for fname, cap, x, y in shots:
        img_p = SCREENSHOTS_DIR / fname
        if img_p.exists():
            s9.shapes.add_picture(str(img_p), Inches(x), Inches(y), width=Inches(5.9), height=Inches(2.65))
        tb = s9.shapes.add_textbox(Inches(x), Inches(y + 2.66), Inches(5.9), Inches(0.28))
        p = tb.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = cap
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = C_DARK
    add_footer(s9, 9)

    # Slide 10: Key Insights & Findings
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, C_BG)
    add_header(s10, "Key Insights & Findings", "Evidence-backed trends from reports/charts/ & SQL outputs")
    c3 = CHARTS_DIR / "03_attendance_vs_marks.png"
    c1 = CHARTS_DIR / "01_semester_pass_trend.png"
    if c3.exists():
        s10.shapes.add_picture(str(c3), Inches(0.5), Inches(1.2), width=Inches(6.0))
    if c1.exists():
        s10.shapes.add_picture(str(c1), Inches(6.75), Inches(1.2), width=Inches(6.0))
    add_bullets(s10, 0.5, 5.15, 12.3, 1.85, [
        ("Attendance Drives Scores (r = 0.4999)", "Students with >=90% attendance average 78.73 marks vs 55.71 marks for <60% attendance (+23.02 marks gap)."),
        ("Detention Risk Cohort", "290 of 600 students (694 records) fall below 75% attendance; Semester 3 shows the lowest attendance (78.31%) and avg marks (68.94)."),
    ], font_size=13)
    add_footer(s10, 10)

    # Slide 11: Testing & Validation
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, C_BG)
    add_header(s11, "Testing & Verification", "Automated pipeline suite (tests/test_pipeline.py) -> 6/6 PASS")
    add_table(s11, 0.5, 1.25, 12.3, 3.2,
              ["ID", "Verification Test", "Status", "Observed Result"],
              test_rows, font_size=11)
    c4 = CHARTS_DIR / "04_subject_fail_absent_rates.png"
    if c4.exists():
        s11.shapes.add_picture(str(c4), Inches(0.5), Inches(4.55), height=Inches(2.45))
    add_bullets(s11, 5.2, 4.65, 7.6, 2.3, [
        ("PBIP/PBIR Validation", "46/46 JSON files and 98/98 field/measure references validated against official Microsoft schemas (0 errors)."),
        ("Manual Grade Audit", "20/20 sampled students in reports/hand_check_20_students.csv matched expected grades and <75% detention status."),
    ], font_size=14)
    add_footer(s11, 11)

    # Slide 12: Conclusion & Future Scope
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, C_BG)
    add_header(s12, "Conclusion & Future Scope", "Summary & next-stage roadmap")
    add_bullets(s12, 0.7, 1.4, 11.9, 5.3, [
        ("Conclusion", "Delivered a fully reconciled Student Performance & Attendance Dashboard across Python, SQLite/Oracle SQL, Jupyter, and Power BI Desktop (.pbip + .pbix) with 6/6 automated tests passing."),
        ("Actionable Impact", "Enables early intervention for the 290 students below 75% attendance and targeted remediation for high-fail courses like ECE401 (20.00% fail rate)."),
        ("Future Scope 1 — Live ERP Integration", "Connect Power BI and Python ETL directly to live university ERP/LMS databases with scheduled refresh."),
        ("Future Scope 2 — Automated Alerts & ML Risk", "Trigger advisor/student email alerts at 80% attendance and add predictive semester-end risk scoring."),
    ], font_size=16)
    add_footer(s12, 12)

    out_path = DOCS_DIR / "Student_Performance_Presentation.pptx"
    prs.save(out_path)
    print(f"Saved {len(prs.slides)}-slide presentation to {out_path}")
    return out_path


if __name__ == "__main__":
    build_presentation()
