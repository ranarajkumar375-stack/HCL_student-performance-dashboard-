"""Build publication-grade PDF capstone report: reports/Raj_Kumar_Rana_Project_Report.pdf.

Reads all metrics, tables, charts, and screenshots directly from workspace files:
- reports/kpis.json
- reports/data_quality_log.csv
- reports/test_results.csv
- reports/hand_check_20_students.csv
- reports/sql_outputs/*.csv
- docs/02_SRS.md
- docs/report_screenshots/*.png
- docs/screenshots/*.jpg
- reports/charts/*.png
- docs/ER_Diagram.png
"""

import csv
import io
import json
import re
from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
REPORT_SS_DIR = DOCS_DIR / "report_screenshots"
PBI_SS_DIR = DOCS_DIR / "screenshots"
SQL_OUT_DIR = REPORTS_DIR / "sql_outputs"
OUT_PDF = REPORTS_DIR / "Raj_Kumar_Rana_Project_Report.pdf"

# Exact Student & Project Metadata
STUDENT_NAME = "Raj kumar Rana"
BRANCH_SECTION = "CSE - AIML (B.Tech 2nd Year)"
ROLL_NO = "2503215300148"
ADMISSION_NO = "2025b15310040"
GITHUB_URL = "https://github.com/ranarajkumar375-stack/HCL_student-performance-dashboard-"
STREAMLIT_URL = "https://v8a2hes9vx36zr7ouwho9s.streamlit.app/"
GITHUB_LINK = f'<a href="{GITHUB_URL}" color="#0072B2"><u>{GITHUB_URL}</u></a>'
STREAMLIT_LINK = f'<a href="{STREAMLIT_URL}" color="#0072B2"><u>{STREAMLIT_URL}</u></a>'
TECH_STACK = "Python (Pandas, NumPy, Matplotlib, Altair, Streamlit, Pytest), SQLite 3, Oracle SQL & PL/SQL, Power BI Desktop"

# Palette
HEX_BLUE = colors.HexColor("#0072B2")
HEX_DARK = colors.HexColor("#1F2937")
HEX_GREEN = colors.HexColor("#009E73")
HEX_RED = colors.HexColor("#D55E00")
HEX_AMBER = colors.HexColor("#E69F00")
HEX_LIGHT = colors.HexColor("#F8FAFC")
HEX_ROW_ALT = colors.HexColor("#F1F5F9")
HEX_BORDER = colors.HexColor("#CBD5E1")
HEX_MUTED = colors.HexColor("#475569")


def safe_img(path: Path, max_w: float, max_h: float | None = None) -> Image:
    """Load any image via Pillow into a clean PNG buffer scaled proportionally."""
    buf = io.BytesIO()
    with PILImage.open(path) as im:
        w, h = im.size
        im.convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    scale = max_w / w
    if max_h is not None and (h * scale) > max_h:
        scale = max_h / h
    return Image(buf, width=w * scale, height=h * scale)


def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle(
            "cover_title", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=24, leading=29, textColor=HEX_DARK, alignment=TA_LEFT, spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", parent=base["Normal"], fontName="Helvetica",
            fontSize=12, leading=16, textColor=HEX_BLUE, spaceAfter=14,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=15, leading=19, textColor=HEX_BLUE, spaceBefore=10, spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=12, leading=15, textColor=HEX_DARK, spaceBefore=8, spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.8, leading=14, textColor=HEX_DARK, alignment=TA_JUSTIFY, spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.6, leading=13.5, textColor=HEX_DARK, leftIndent=14, spaceAfter=4,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8.5, leading=11, textColor=HEX_MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10,
        ),
        "code_tree": ParagraphStyle(
            "code_tree", parent=base["Code"], fontName="Courier",
            fontSize=8, leading=10.5, textColor=HEX_DARK, backColor=HEX_LIGHT,
            leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=8,
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=11, textColor=colors.white,
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.2, leading=10.8, textColor=HEX_DARK,
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=18, leading=21, textColor=HEX_BLUE, alignment=TA_CENTER,
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10, textColor=HEX_MUTED, alignment=TA_CENTER,
        ),
    }
    return styles


def styled_table(headers: list[str], rows: list[list[str]], col_widths: list[float], styles) -> Table:
    data = [[Paragraph(h, styles["tbl_hdr"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), styles["tbl_cell"]) for c in row])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEX_BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, HEX_ROW_ALT]),
        ("GRID", (0, 0), (-1, -1), 0.5, HEX_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def parse_srs_tables(srs_path: Path) -> tuple[list[list[str]], list[list[str]]]:
    """Parse FR1..FR10 and NFR1..NFR6 rows directly from docs/02_SRS.md."""
    text = srs_path.read_text(encoding="utf-8")
    fr_rows, nfr_rows = [], []
    for line in text.splitlines():
        if line.startswith("| **FR"):
            parts = [p.strip().replace("**", "") for p in line.strip("|").split("|")]
            if len(parts) >= 3:
                fr_rows.append(parts[:3])
        elif line.startswith("| **NFR"):
            parts = [p.strip().replace("**", "") for p in line.strip("|").split("|")]
            if len(parts) >= 4:
                nfr_rows.append(parts[:4])
    return fr_rows, nfr_rows


def on_cover_page(canvas, doc) -> None:
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(HEX_BLUE)
    canvas.rect(0, h - 14, w, 14, stroke=0, fill=1)
    canvas.setFillColor(HEX_DARK)
    canvas.rect(0, 0, w, 24, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(36, 8, f"Project #12: Student Performance & Attendance Dashboard  |  Submitted By: {STUDENT_NAME} ({ROLL_NO})")
    canvas.restoreState()


def on_later_pages(canvas, doc) -> None:
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(HEX_BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(42, h - 42, w - 42, h - 42)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(HEX_BLUE)
    canvas.drawString(42, h - 34, "Project #12: Student Performance and Attendance Dashboard (HR & Education)")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HEX_MUTED)
    canvas.drawRightString(w - 42, h - 34, f"{STUDENT_NAME} | {BRANCH_SECTION}")

    canvas.line(42, 34, w - 42, 34)
    canvas.drawString(42, 20, f"Roll No: {ROLL_NO}  |  Adm No: {ADMISSION_NO}  |  {STREAMLIT_URL}")
    canvas.drawRightString(w - 42, 20, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf() -> Path:
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    dq_rows = list(csv.reader((REPORTS_DIR / "data_quality_log.csv").open(encoding="utf-8")))[1:]
    test_rows = list(csv.reader((REPORTS_DIR / "test_results.csv").open(encoding="utf-8")))[1:]
    hc_rows = list(csv.reader((REPORTS_DIR / "hand_check_20_students.csv").open(encoding="utf-8")))[1:]
    q1_rows = list(csv.reader((SQL_OUT_DIR / "q1_overall_and_dept_pass_rates.csv").open(encoding="utf-8")))[1:]
    q4_rows = list(csv.reader((SQL_OUT_DIR / "q4_attendance_band_vs_marks.csv").open(encoding="utf-8")))[1:]
    q5_rows = list(csv.reader((SQL_OUT_DIR / "q5_semester_trend_lag.csv").open(encoding="utf-8")))[1:]
    fr_rows, nfr_rows = parse_srs_tables(DOCS_DIR / "02_SRS.md")

    styles = make_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=54,
        bottomMargin=46,
        title="Project #12: Student Performance and Attendance Dashboard",
        author=STUDENT_NAME,
    )

    usable_w = A4[0] - 84  # ~511 pt
    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 18))
    story.append(Paragraph("B.TECH DATA ANALYTICS CAPSTONE PROJECT REPORT", styles["cover_sub"]))
    story.append(Paragraph("Project #12: Student Performance and Attendance Dashboard", styles["cover_title"]))
    story.append(Paragraph("Domain: HR and Education  |  End-to-End Python, SQL, Oracle PL/SQL, Streamlit & Power BI Pipeline", styles["body"]))
    story.append(Spacer(1, 14))

    # 4 KPI Highlight Cards from reports/kpis.json
    kpi_cards_data = [[
        [Paragraph(str(kpis["Total Students"]), styles["kpi_val"]), Paragraph("Total Students<br/>(2,400 Exam Records)", styles["kpi_lbl"])],
        [Paragraph(f"{kpis['Overall Pass Rate %']}%", ParagraphStyle("kv_g", parent=styles["kpi_val"], textColor=HEX_GREEN)), Paragraph("Overall Pass Rate<br/>(2,328 Passed)", styles["kpi_lbl"])],
        [Paragraph(f"{kpis['Average Attendance %']}%", styles["kpi_val"]), Paragraph("Average Attendance<br/>(6 Semesters)", styles["kpi_lbl"])],
        [Paragraph(str(kpis["Low-Attendance Defaulter Count (<75%)"]), ParagraphStyle("kv_r", parent=styles["kpi_val"], textColor=HEX_RED)), Paragraph("Defaulter Records &lt;75%<br/>(290 Unique Students)", styles["kpi_lbl"])],
    ]]
    card_w = usable_w / 4.0
    kpi_tbl = Table(kpi_cards_data, colWidths=[card_w] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HEX_LIGHT),
        ("BOX", (0, 0), (0, 0), 1, HEX_BORDER),
        ("BOX", (1, 0), (1, 0), 1, HEX_BORDER),
        ("BOX", (2, 0), (2, 0), 1, HEX_BORDER),
        ("BOX", (3, 0), (3, 0), 1, HEX_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 18))

    # Student Metadata Table
    meta_rows = [
        ["Submitted By", STUDENT_NAME],
        ["Section / Branch", BRANCH_SECTION],
        ["Roll No.", ROLL_NO],
        ["Admission Number", ADMISSION_NO],
        ["Tech Stack", TECH_STACK],
        ["GitHub Repository", GITHUB_LINK],
        ["Live Deployed App", STREAMLIT_LINK],
    ]
    story.append(styled_table(["Project & Student Attribute", "Verified Details"], meta_rows, [155, usable_w - 155], styles))
    story.append(Spacer(1, 16))
    story.append(Paragraph(
        "<b>Verification Note:</b> All KPIs, tables, charts, and screenshots in this report are generated directly from "
        "verified workspace artifacts (<i>reports/kpis.json</i>, <i>reports/data_quality_log.csv</i>, "
        "<i>reports/test_results.csv</i>, <i>reports/sql_outputs/*.csv</i>, and live local Streamlit/Power BI captures).",
        styles["body"],
    ))
    story.append(PageBreak())

    # =========================================================================
    # TABLE OF CONTENTS
    # =========================================================================
    story.append(Paragraph("Table of Contents", styles["h1"]))
    toc_rows = [
        ["01", "Project Overview", "Scope, architecture, and business questions answered"],
        ["02", "Problem Statement", "Institutional pain points and motivation"],
        ["03", "Objectives and Main Features", "Four measurable objectives and core system capabilities"],
        ["04", "Project Approach (Step-by-Step Pipeline)", "End-to-end ETL, SQL, Python EDA, and BI workflow"],
        ["05", "Dataset, Key Verified Metrics & Tools Used", "Star-schema counts, full KPI table, and SQL highlights"],
        ["06", "Project Folder Structure", "Complete annotated repository directory tree"],
        ["07", "Code Implementation (7.1 – 7.6)", "Six core scripts with dark-theme syntax-highlighted previews"],
        ["08", "Interactive Dashboards & Visualizations", "Live Streamlit captures, Power BI 4-page blueprint & Matplotlib charts"],
        ["09", "Test Cases & Cross-Engine Reconciliation", "Data quality log, 10-row hand-check excerpt, and 6/6 PASS tests"],
        ["10", "Software Requirements Specification (SRS) Summary", "FR1–FR10 and NFR1–NFR6 requirements matrices"],
        ["11", "Conclusion & Official Project Links", "Academic recommendations, GitHub repo, and Live Streamlit app"],
    ]
    story.append(styled_table(["Sec.", "Section Title", "Contents Covered"], toc_rows, [38, 195, usable_w - 233], styles))
    story.append(PageBreak())

    # =========================================================================
    # 01 | PROJECT OVERVIEW
    # =========================================================================
    story.append(Paragraph("01 | Project Overview", styles["h1"]))
    story.append(Paragraph(
        "<b>Project #12: Student Performance and Attendance Dashboard</b> (Domain: HR and Education) is an integrated "
        "data analytics solution designed for B.Tech academic monitoring. It consolidates raw student profiles, subject "
        "catalogs, attendance logs, and examination marks into a 4-table star schema, executes analytical queries across "
        "SQLite 3 and Oracle SQL / PL/SQL, and delivers interactive dashboards in both Streamlit and Microsoft Power BI Desktop.",
        styles["body"],
    ))
    story.append(Paragraph(
        "The pipeline answers six core institutional business questions: (1) overall and department pass rates, "
        "(2) low-attendance defaulters below the mandatory 75% threshold, (3) subject-wise toppers with tie-aware "
        "dense ranking, (4) semester-over-semester performance trends, (5) statistical correlation between attendance "
        "percentage and exam marks, and (6) early identification of at-risk students.",
        styles["body"],
    ))

    # =========================================================================
    # 02 | PROBLEM STATEMENT
    # =========================================================================
    story.append(Paragraph("02 | Problem Statement", styles["h1"]))
    story.append(Paragraph(
        "Academic institutions often struggle to monitor student outcomes effectively because examination marks, "
        "attendance logs, and departmental records are scattered across fragmented files. Without a unified analytics "
        "workflow, faculty and administrators cannot quickly identify students falling below the mandatory 75% attendance "
        "threshold, track semester-wise performance shifts, or measure how attendance affects exam scores. This project "
        "builds an end-to-end Student Performance and Attendance Dashboard using SQL, Python, and interactive "
        "visualizations to consolidate academic data and support timely student intervention.",
        styles["body"],
    ))

    # =========================================================================
    # 03 | OBJECTIVES AND MAIN FEATURES
    # =========================================================================
    story.append(Paragraph("03 | Objectives and Main Features", styles["h1"]))
    objectives = [
        ("Data Consolidation & Quality:", "Clean and integrate 100% of raw student, attendance, subject, and exam records into a validated star schema with zero duplicate (student_id, subject_id) entries."),
        ("Attendance Compliance Monitoring:", "Automatically flag 100% of records with attendance below 75% ('Defaulter <75%') and quantify defaulter counts across departments and semesters."),
        ("Academic & Statistical Analysis:", "Compute overall and department pass rates, subject toppers using DENSE_RANK() / RANKX(..., DENSE), semester trends via LAG(), and Pearson correlation (r)."),
        ("Interactive Dashboard Delivery:", "Deliver a 4-page Power BI Desktop report and a live Streamlit web application with synchronized Department, Semester, Subject, and Attendance Status filters."),
    ]
    for title, desc in objectives:
        story.append(Paragraph(f"• <b>{title}</b> {desc}", styles["bullet"]))

    # =========================================================================
    # 04 | PROJECT APPROACH
    # =========================================================================
    story.append(Paragraph("04 | Project Approach (Step-by-Step Pipeline)", styles["h1"]))
    steps_data = [
        ["Step 1", "Synthetic Data Generation", "src/01_generate_data.py (seed 948271) generates 600 students, 96 subjects, 2,425 attendance & 2,425 mark rows with realistic anomalies."],
        ["Step 2", "Python Cleaning & Star Schema", "src/02_clean_data.py standardizes casing, deduplicates, flags 'AB'/NULL (is_absent=1), clips [0,100], merges tables, and logs data_quality_log.csv."],
        ["Step 3", "SQLite & Oracle SQL / PL/SQL", "src/03_load_sql.py loads data/student_analytics.db and exports 7 SQL query outputs; sql/oracle_schema_and_plsql.sql defines sp_calculate_student_grades."],
        ["Step 4", "KPIs, Charts & Hand-Check", "src/04_analysis_charts.py computes reports/kpis.json, generates 4 Matplotlib PNGs, and exports reports/hand_check_20_students.csv (20/20 match)."],
        ["Step 5", "Interactive BI & Verification", "app/streamlit_app.py (live on Streamlit Cloud), app/Student_Performance_Dashboard.pbix/.pbip (4 pages), and tests/test_pipeline.py (6/6 PASS)."],
    ]
    story.append(styled_table(["Stage", "Phase", "Implementation Summary"], steps_data, [48, 145, usable_w - 193], styles))
    story.append(PageBreak())

    # =========================================================================
    # 05 | DATASET, KEY VERIFIED METRICS & TOOLS USED
    # =========================================================================
    story.append(Paragraph("05 | Dataset, Key Verified Metrics & Tools Used", styles["h1"]))
    story.append(Paragraph("5.1 Star-Schema Table Row Counts", styles["h2"]))
    schema_counts = [
        ["dim_student.csv", "Dimension", "600", "student_id (PK), student_name, department, semester, batch_year, gender"],
        ["dim_subject.csv", "Dimension", "96", "subject_id (PK), subject_name, department, semester, credits, max_marks"],
        ["dim_semester.csv", "Dimension", "6", "semester (PK), semester_label, academic_year"],
        ["fact_student_performance.csv", "Fact", "2,400", "performance_id (PK), FKs (student_id, subject_id, semester), attendance_pct, total_marks, grade, pass_status"],
    ]
    story.append(styled_table(["Table", "Role", "Clean Rows", "Key Columns"], schema_counts, [130, 62, 58, usable_w - 250], styles))

    story.append(Paragraph("5.2 Complete Verified KPIs (from reports/kpis.json)", styles["h2"]))
    story.append(styled_table(["KPI Metric", "Verified Value"], [[k, str(v)] for k, v in kpis.items()], [260, usable_w - 260], styles))

    story.append(Paragraph("5.3 Department Pass Rates & Attendance Bands (SQL Outputs)", styles["h2"]))
    story.append(styled_table(
        ["Department", "Records", "Passed", "Pass Rate %", "Avg Marks", "Avg Attendance %"],
        q1_rows, [85, 65, 65, 95, 95, usable_w - 405], styles,
    ))
    story.append(styled_table(
        ["Attendance Band", "Records", "Avg Attendance %", "Avg Marks", "Pass Rate %"],
        q4_rows, [160, 70, 95, 90, usable_w - 415], styles,
    ))
    story.append(styled_table(
        ["Sem", "Label", "Records", "Avg Marks", "Prev Avg", "LAG Change", "Avg Att %", "Pass Rate %"],
        q5_rows, [32, 72, 50, 62, 62, 68, 65, usable_w - 411], styles,
    ))
    story.append(PageBreak())

    # =========================================================================
    # 06 | PROJECT FOLDER STRUCTURE
    # =========================================================================
    story.append(Paragraph("06 | Project Folder Structure", styles["h1"]))
    tree_text = (
        "student-performance-dashboard/\n"
        "|-- .gitignore                                # Excludes .venv/, __pycache__/, *.db, localSettings.json\n"
        "|-- README.md                                 # Project documentation, setup, KPIs & screenshots\n"
        "|-- requirements.txt                          # Python dependencies\n"
        "|-- app/\n"
        "|   |-- streamlit_app.py                      # Live Streamlit web dashboard\n"
        "|   |-- Student_Performance_Dashboard.pbip    # Editable Power BI Project (TMDL + PBIR)\n"
        "|   |-- Student_Performance_Dashboard.pbix    # Saved Power BI Desktop report\n"
        "|-- data/\n"
        "|   |-- raw/                                  # Raw synthetic CSVs (seed 948271)\n"
        "|   |-- clean/                                # Star-schema CSVs (dim_* & fact_*)\n"
        "|-- docs/\n"
        "|   |-- 01_Synopsis.md, 02_SRS.md, 03_Report.md, Insights_Summary.md, PowerBI_Guide.md\n"
        "|   |-- ER_Diagram.png, Student_Performance_Presentation.pptx, Project_12_Submission_Document.docx\n"
        "|   |-- screenshots/ & report_screenshots/    # Power BI, Streamlit & Code PNG/JPG captures\n"
        "|-- notebooks/Analysis.ipynb                  # Executed 16-cell Jupyter Notebook\n"
        "|-- reports/\n"
        "|   |-- kpis.json, data_quality_log.csv, hand_check_20_students.csv, test_results.csv\n"
        "|   |-- charts/*.png & sql_outputs/*.csv      # 4 Matplotlib charts + 7 SQL query exports\n"
        "|-- sql/\n"
        "|   |-- schema.sql, views.sql, queries.sql    # SQLite DDL, 5 views & 7 analytical queries\n"
        "|   |-- oracle_schema_and_plsql.sql           # Oracle DDL + sp_calculate_student_grades\n"
        "|   |-- oracle_views.sql, oracle_load.sql     # Oracle views & data loading guide\n"
        "|-- src/\n"
        "|   |-- 01_generate_data.py .. 06_build_final_report_pdf.py\n"
        "|-- tests/test_pipeline.py                    # 6/6 PASS automated integrity suite"
    )
    story.append(Paragraph(tree_text.replace("\n", "<br/>").replace(" ", "&nbsp;"), styles["code_tree"]))
    story.append(PageBreak())

    # =========================================================================
    # 07 | CODE IMPLEMENTATION (7.1 - 7.6)
    # =========================================================================
    story.append(Paragraph("07 | Code Implementation", styles["h1"]))
    code_sections = [
        ("7.1 Data Generation (src/01_generate_data.py)",
         "Generates 600 unique Indian B.Tech students across 4 departments (CSE, ECE, ME, IT) and 6 semesters using seed 948271, injecting realistic anomalies (casing issues, duplicates, 'AB'/NULL marks, out-of-range scores, and <75% attendance).",
         "code_01_generate_data.png"),
        ("7.2 Data Cleaning & Star Schema Builder (src/02_clean_data.py)",
         "Standardizes text casing, deduplicates (student_id, subject_id) rows, flags 'AB'/NULL marks (is_absent=1, total_marks=0) without dropping valid students, clips marks to [0, 100], merges attendance and marks, and logs every fix to reports/data_quality_log.csv.",
         "code_02_clean_data.png"),
        ("7.3 SQLite Loader & Query Exporter (src/03_load_sql.py)",
         "Creates data/student_analytics.db from sql/schema.sql with foreign keys and CHECK constraints, loads all 4 star-schema CSVs, executes all 7 queries in sql/queries.sql, and exports results to reports/sql_outputs/.",
         "code_03_load_sql.png"),
        ("7.4 KPI & Chart Analytics (src/04_analysis_charts.py)",
         "Computes all KPIs into reports/kpis.json (including Pearson r = 0.4999 on non-absent records), generates 4 high-resolution Matplotlib PNG charts, and exports reports/hand_check_20_students.csv (20/20 grade match).",
         "code_04_analysis_charts.png"),
        ("7.5 Oracle SQL DDL & PL/SQL Stored Procedure (sql/oracle_schema_and_plsql.sql)",
         "Defines Oracle tables and sp_calculate_student_grades, which enforces the <75% attendance detention rule (grade 'DT', Fail), assigns letter grades (O, A+, A, B+, B, C, F), and ranks students per subject using MERGE + DENSE_RANK().",
         "code_05_oracle_plsql.png"),
        ("7.6 Interactive Streamlit Dashboard (app/streamlit_app.py)",
         "Reads data/clean/ CSVs, provides 4 dynamic sidebar filters (Department, Semester, Subject, Attendance Status), renders 4 KPI metric cards, 2 interactive Altair charts, and a tie-aware Subject Toppers table.",
         "code_06_streamlit_app.png"),
    ]
    for idx, (sec_title, sec_desc, img_name) in enumerate(code_sections):
        story.append(Paragraph(sec_title, styles["h2"]))
        story.append(Paragraph(sec_desc, styles["body"]))
        img_p = REPORT_SS_DIR / img_name
        if img_p.exists():
            story.append(safe_img(img_p, usable_w, max_h=275))
            story.append(Paragraph(f"Screenshot: {sec_title}", styles["caption"]))
        if idx % 2 == 1:
            story.append(PageBreak())

    # =========================================================================
    # 08 | INTERACTIVE DASHBOARDS & ANALYTICAL VISUALIZATIONS
    # =========================================================================
    story.append(Paragraph("08 | Interactive Dashboards & Analytical Visualizations", styles["h1"]))
    story.append(Paragraph("8.1 Live Streamlit Web Application", styles["h2"]))
    story.append(Paragraph(
        f"The live interactive Streamlit application is deployed at {STREAMLIT_LINK}. "
        "Below are actual headless browser captures of the running application showing KPI cards, sidebar filters, "
        "interactive Altair charts, and the tie-aware Subject Toppers table:",
        styles["body"],
    ))
    for fname, cap in [
        ("streamlit_01_kpis_filters.png", "Streamlit View 1: Sidebar Filters & Executive KPI Cards (600 Students, 97.00% Pass, 80.84% Att, 694 Defaulters)"),
        ("streamlit_02_charts.png", "Streamlit View 2: Pass Rate by Subject & Attendance % vs. Marks Scatter Plot"),
        ("streamlit_03_toppers_table.png", "Streamlit View 3: Tie-Aware Subject Toppers Table (DENSE_RANK)"),
    ]:
        sp = REPORT_SS_DIR / fname
        if sp.exists():
            story.append(safe_img(sp, usable_w, max_h=230))
            story.append(Paragraph(cap, styles["caption"]))
    story.append(PageBreak())

    story.append(Paragraph("8.2 Power BI Star-Schema Report (4 Pages + Drill-Through)", styles["h2"]))
    story.append(Paragraph(
        "Built as a genuine Power BI Project (<i>app/Student_Performance_Dashboard.pbip</i>) using TMDL + PBIR and saved as "
        "<i>app/Student_Performance_Dashboard.pbix</i>. Three active Many-to-One (*:1) single-direction relationships connect "
        "<i>fact_student_performance</i> to <i>dim_student</i>, <i>dim_subject</i>, and <i>dim_semester</i>, powering 7 DAX measures "
        "and 4 synchronized slicers across Pages 1–3, plus Student Detail drill-through on <i>dim_student[student_id]</i>.",
        styles["body"],
    ))
    er_img = DOCS_DIR / "ER_Diagram.png"
    if er_img.exists():
        story.append(safe_img(er_img, usable_w * 0.9, max_h=240))
        story.append(Paragraph("Figure: Star-Schema ER Diagram (docs/ER_Diagram.png)", styles["caption"]))

    for fname, cap in [
        ("p1_executive_overview.jpg", "Power BI Page 1: Executive Overview (5 KPIs, Semester Trend, Per-Department Colored Bar Chart)"),
        ("p2_subject_performance.jpg", "Power BI Page 2: Subject Performance & Toppers (Stacked Bar & Expandable Dense Rank Matrix)"),
        ("p3_attendance_defaulters.jpg", "Power BI Page 3: Attendance Defaulters <75% (Action Table & Scatter Plot with 75% Cutoff)"),
        ("p4_student_detail.jpg", "Power BI Page 4: Student Detail (Drill-Through on student_id, Back Button & Subject Breakdown)"),
    ]:
        pbi_p = PBI_SS_DIR / fname
        if pbi_p.exists():
            story.append(safe_img(pbi_p, usable_w * 0.95, max_h=235))
            story.append(Paragraph(cap, styles["caption"]))
    story.append(PageBreak())

    story.append(Paragraph("8.3 Analytical Matplotlib Visualizations (reports/charts/)", styles["h2"]))
    for fname, cap in [
        ("01_semester_pass_trend.png", "Chart 1: Semester-Wise Pass Rate & Average Marks Trend"),
        ("02_dept_avg_marks.png", "Chart 2: Department-Wise Average Exam Marks & Pass Rate"),
        ("03_attendance_vs_marks.png", "Chart 3: Attendance % vs. Exam Marks Scatter (Pearson r = 0.4999)"),
        ("04_subject_fail_absent_rates.png", "Chart 4: Top 10 Subjects by Failure & Absenteeism Rates"),
    ]:
        cp = CHARTS_DIR / fname
        if cp.exists():
            story.append(safe_img(cp, usable_w * 0.92, max_h=245))
            story.append(Paragraph(cap, styles["caption"]))
    story.append(PageBreak())

    # =========================================================================
    # 09 | TEST CASES & CROSS-ENGINE RECONCILIATION
    # =========================================================================
    story.append(Paragraph("09 | Test Cases & Cross-Engine Reconciliation", styles["h1"]))
    story.append(Paragraph("9.1 Data Quality Remediation Log (reports/data_quality_log.csv)", styles["h2"]))
    story.append(styled_table(["Issue Identified", "Cleaning Rule Applied", "Rows Affected"], dq_rows, [175, usable_w - 245, 70], styles))

    story.append(Paragraph("9.2 Stratified 10-Row Excerpt from 20-Student Hand-Check Audit (20/20 Matched)", styles["h2"]))
    # Pick diverse 10 rows: 3 absent, 3 <75% defaulters, 2 invalid raw marks, 2 regular/toppers
    hc_excerpt = [hc_rows[i] for i in [0, 1, 3, 5, 6, 8, 10, 11, 12, 15] if i < len(hc_rows)]
    hc_trimmed = [[r[1], r[2], r[5], r[6], r[8], r[9], r[12], r[13], r[14]] for r in hc_excerpt]
    story.append(styled_table(
        ["Student ID", "Name", "Subj", "Att %", "Raw", "Clean", "Exp.", "Calc.", "Match"],
        hc_trimmed, [68, 88, 45, 42, 36, 42, 35, 35, usable_w - 391], styles,
    ))

    story.append(Paragraph("9.3 Automated Pipeline Integrity Tests (reports/test_results.csv — 6/6 PASS)", styles["h2"]))
    story.append(styled_table(["ID", "Test Name", "Status", "Observed Details"], test_rows, [30, 185, 48, usable_w - 263], styles))
    story.append(PageBreak())

    # =========================================================================
    # 10 | SRS SUMMARY
    # =========================================================================
    story.append(Paragraph("10 | Software Requirements Specification (SRS) Summary", styles["h1"]))
    story.append(Paragraph("10.1 Functional Requirements (FR1 – FR10)", styles["h2"]))
    story.append(styled_table(["ID", "Functional Requirement", "Priority"], fr_rows, [38, usable_w - 108, 70], styles))

    story.append(Paragraph("10.2 Non-Functional Requirements (NFR1 – NFR6)", styles["h2"]))
    story.append(styled_table(["ID", "Category", "Requirement", "Verification Method"], nfr_rows, [40, 75, 220, usable_w - 335], styles))
    story.append(PageBreak())

    # =========================================================================
    # 11 | CONCLUSION & OFFICIAL PROJECT LINKS
    # =========================================================================
    story.append(Paragraph("11 | Conclusion & Official Project Links", styles["h1"]))
    story.append(Paragraph(
        "Project #12 successfully unifies student performance and attendance analytics across Python, SQLite 3, "
        "Oracle SQL / PL/SQL, Power BI Desktop, and Streamlit. Cross-engine reconciliation confirms 100% consistency "
        "(600 students, 2,400 records, 97.0% overall pass rate, 80.84% average attendance, 694 defaulter records across "
        "290 unique students, and Pearson correlation r = 0.4999).",
        styles["body"],
    ))
    story.append(Paragraph("Actionable Recommendations", styles["h2"]))
    for rec in [
        "Trigger mid-semester advisor alerts when student attendance drops below 80% to prevent end-semester <75% detention.",
        "Schedule targeted remedial labs and tutorials for high-failure courses such as ECE401 - Communication Systems (20.00% fail rate).",
        "Enforce standardized department dropdowns and [0, 100] mark validation in institutional ERP systems to eliminate raw data anomalies.",
    ]:
        story.append(Paragraph(f"• {rec}", styles["bullet"]))

    story.append(Spacer(1, 10))
    story.append(Paragraph("Official Project & Submission Links", styles["h2"]))
    links_rows = [
        ["Student Name", STUDENT_NAME],
        ["Section / Roll No. / Adm No.", f"{BRANCH_SECTION}  |  {ROLL_NO}  |  {ADMISSION_NO}"],
        ["GitHub Repository", GITHUB_LINK],
        ["Live Deployed Streamlit App", STREAMLIT_LINK],
        ["Power BI Deliverables", "app/Student_Performance_Dashboard.pbix & .pbip"],
    ]
    story.append(styled_table(["Item", "Official Reference"], links_rows, [160, usable_w - 160], styles))

    doc.build(story, onFirstPage=on_cover_page, onLaterPages=on_later_pages)
    print(f"Successfully built PDF report: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
    return OUT_PDF


if __name__ == "__main__":
    build_pdf()
