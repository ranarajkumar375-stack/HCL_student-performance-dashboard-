"""Generate synthetic raw dataset for Student Performance and Attendance Dashboard.

Creates 4 CSV files in data/raw/:
- students.csv
- subjects.csv
- attendance.csv
- exam_marks.csv

Uses random seed 948271 for full reproducibility and injects realistic data quality issues.
"""

import csv
import random
from pathlib import Path

SEED = 948271
NUM_STUDENTS = 600
DEPARTMENTS = ["CSE", "ECE", "ME", "IT"]
SEMESTERS = [1, 2, 3, 4, 5, 6]

FIRST_NAMES_M = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Dhruv", "Kabir", "Ritvik", "Rohan",
    "Karan", "Siddharth", "Pranav", "Nikhil", "Rahul", "Manish", "Harsh", "Yash",
    "Varun", "Tanmay", "Dev", "Kunal", "Saurabh", "Ankit", "Gaurav", "Abhishek",
]

FIRST_NAMES_F = [
    "Aadhya", "Ananya", "Diya", "Pari", "Saanvi", "Myra", "Aarohi", "Ira",
    "Anika", "Navya", "Kavya", "Riya", "Sneha", "Pooja", "Neha", "Priya",
    "Shruti", "Ishita", "Meera", "Tanvi", "Nandini", "Aditi", "kritika", "Simran",
    "Khushi", "Muskan", "bhavna", "Sakshi", "pallavi", "Divya", "Swati", "Rashmi",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Patel", "Singh", "Kumar", "Rana", "Mishra",
    "Tiwari", "Yadav", "Joshi", "Nair", "Iyer", "Reddy", "Kulkarni", "Deshmukh",
    "Agarwal", "Bansal", "Chopra", "Malhotra", "Mehta", "Shah", "Bose", "Das",
    "Chatterjee", "Sen", "Rao", "Pillai", "Chauhan", "Thakur", "Pandey", "Saxena",
]

SUBJECT_CATALOG = {
    "CSE": {
        1: ["Engineering Mathematics I", "Programming in C", "Basic Electrical Engineering", "Engineering Physics"],
        2: ["Engineering Mathematics II", "Data Structures", "Digital Logic Design", "Discrete Mathematics"],
        3: ["Object Oriented Programming", "Computer Organization", "Database Management Systems", "Operating Systems"],
        4: ["Design & Analysis of Algorithms", "Computer Networks", "Software Engineering", "Theory of Computation"],
        5: ["Machine Learning", "Compiler Design", "Web Technologies", "Cloud Computing"],
        6: ["Artificial Intelligence", "Big Data Analytics", "Information Security", "Distributed Systems"],
    },
    "ECE": {
        1: ["Engineering Mathematics I", "Basic Electronics", "Engineering Chemistry", "Engineering Mechanics"],
        2: ["Engineering Mathematics II", "Network Analysis", "Electronic Devices", "Signals & Systems"],
        3: ["Analog Circuits", "Digital Electronics", "Electromagnetic Fields", "Microprocessors"],
        4: ["Communication Systems", "Control Systems", "Linear Integrated Circuits", "VLSI Design"],
        5: ["Digital Signal Processing", "Microwave Engineering", "Embedded Systems", "Antenna & Wave Propagation"],
        6: ["Wireless Communication", "Optical Fiber Communication", "IoT Systems", "Image Processing"],
    },
    "ME": {
        1: ["Engineering Mathematics I", "Engineering Graphics", "Engineering Physics", "Basic Mechanical Engg"],
        2: ["Engineering Mathematics II", "Engineering Mechanics", "Material Science", "Thermodynamics"],
        3: ["Strength of Materials", "Fluid Mechanics", "Manufacturing Processes", "Kinematics of Machinery"],
        4: ["Dynamics of Machinery", "Heat Transfer", "Machine Design I", "Metrology & Quality Control"],
        5: ["Internal Combustion Engines", "CAD/CAM", "Machine Design II", "Industrial Engineering"],
        6: ["Refrigeration & Air Conditioning", "Finite Element Analysis", "Robotics & Automation", "Power Plant Engineering"],
    },
    "IT": {
        1: ["Engineering Mathematics I", "Problem Solving in C", "Digital Fundamentals", "Communication Skills"],
        2: ["Engineering Mathematics II", "Data Structures & Algorithms", "Computer Architecture", "Discrete Structures"],
        3: ["Java Programming", "Database Systems", "Operating Systems", "Data Communication"],
        4: ["Web Application Development", "Computer Networks", "Software Testing", "Automata & Formal Languages"],
        5: ["Data Mining & Warehousing", "Python for Data Science", "Network Security", "Mobile Computing"],
        6: ["Deep Learning", "DevOps & Microservices", "Cyber Forensics", "Enterprise Resource Planning"],
    },
}

SEMESTER_EXAM_DATES = {
    1: "2025-12-10",
    2: "2026-05-15",
    3: "2025-12-12",
    4: "2026-05-18",
    5: "2025-12-14",
    6: "2026-05-20",
}


def messy_department(dept: str, rng: random.Random) -> str:
    """Return a clean department code most of the time, or an inconsistent casing/whitespace variant."""
    if rng.random() < 0.14:
        variants = [
            dept.lower(),
            dept.capitalize(),
            f"{dept} ",
            f" {dept}",
            f"{dept.lower()} ",
        ]
        return rng.choice(variants)
    return dept


def generate_dataset(output_dir: Path) -> None:
    rng = random.Random(SEED)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate Subjects (96 rows: 4 depts x 6 sems x 4 subjects)
    subjects = []
    subjects_by_dept_sem = {}
    for dept in DEPARTMENTS:
        for sem in SEMESTERS:
            subjects_by_dept_sem[(dept, sem)] = []
            for idx, subj_name in enumerate(SUBJECT_CATALOG[dept][sem], start=1):
                subj_id = f"{dept}{sem}0{idx}"
                row = {
                    "subject_id": subj_id,
                    "subject_name": subj_name,
                    "department": dept,
                    "semester": sem,
                    "credits": 4 if idx <= 3 else 3,
                    "max_marks": 100,
                }
                subjects.append(row)
                subjects_by_dept_sem[(dept, sem)].append(row)

    # 2. Generate 600 Students (25 per dept per semester = 600)
    students = []
    student_counter = 1
    for dept in DEPARTMENTS:
        for sem in SEMESTERS:
            batch_year = 2026 - ((sem + 1) // 2)
            for _ in range(25):
                gender = rng.choice(["M", "F"])
                first = rng.choice(FIRST_NAMES_M if gender == "M" else FIRST_NAMES_F).capitalize()
                last = rng.choice(LAST_NAMES)
                student_id = f"BT{str(batch_year)[-2:]}{dept}{student_counter:03d}"
                students.append({
                    "student_id": student_id,
                    "student_name": f"{first} {last}",
                    "department": messy_department(dept, rng),
                    "clean_department": dept,
                    "semester": sem,
                    "batch_year": batch_year,
                    "gender": gender,
                })
                student_counter += 1

    # 3. Generate Attendance and Exam Marks (2,400 base rows)
    attendance_rows = []
    exam_rows = []
    att_idx = 1
    mrk_idx = 1

    for stu in students:
        dept = stu["clean_department"]
        sem = stu["semester"]
        stu_subjects = subjects_by_dept_sem[(dept, sem)]

        # Student-level baseline tendency for realistic correlation
        base_attendance = rng.gauss(82, 11)
        base_attendance = max(42.0, min(99.0, base_attendance))

        for subj in stu_subjects:
            classes_held = rng.choice([40, 45, 48, 50, 52, 55, 60])
            # Subject-level attendance variation (ensures ~20% below 75%)
            att_pct = max(35.0, min(100.0, base_attendance + rng.gauss(0, 6)))
            classes_attended = int(round((att_pct / 100.0) * classes_held))
            classes_attended = max(0, min(classes_held, classes_attended))
            actual_att_pct = round((classes_attended / classes_held) * 100.0, 2)

            attendance_rows.append({
                "attendance_id": f"ATT{att_idx:05d}",
                "student_id": stu["student_id"],
                "subject_id": subj["subject_id"],
                "semester": sem,
                "classes_held": classes_held,
                "classes_attended": classes_attended,
                "attendance_pct": actual_att_pct,
            })
            att_idx += 1

            # Marks correlated with attendance + random noise
            expected_marks = 22.0 + 0.62 * actual_att_pct + rng.gauss(0, 10.5)
            total_marks = int(round(max(12, min(99, expected_marks))))
            internal_marks = min(30, max(5, int(round(total_marks * 0.30 + rng.randint(-2, 2)))))
            external_marks = total_marks - internal_marks
            if external_marks < 0:
                external_marks = 0
                total_marks = internal_marks

            exam_rows.append({
                "mark_id": f"MRK{mrk_idx:05d}",
                "student_id": stu["student_id"],
                "subject_id": subj["subject_id"],
                "semester": sem,
                "internal_marks": internal_marks,
                "external_marks": external_marks,
                "total_marks": total_marks,
                "exam_date": SEMESTER_EXAM_DATES[sem],
            })
            mrk_idx += 1

    # Inject intentional topper ties in several subjects for DENSE_RANK testing
    subject_groups = {}
    for row in exam_rows:
        subject_groups.setdefault(row["subject_id"], []).append(row)
    for subj_id in list(subject_groups.keys())[:12]:
        rows = subject_groups[subj_id]
        if len(rows) >= 2:
            top_score = max(r["total_marks"] for r in rows)
            rows[0]["total_marks"] = top_score
            rows[0]["internal_marks"] = min(30, int(round(top_score * 0.3)))
            rows[0]["external_marks"] = top_score - rows[0]["internal_marks"]
            rows[1]["total_marks"] = top_score
            rows[1]["internal_marks"] = min(30, int(round(top_score * 0.3)))
            rows[1]["external_marks"] = top_score - rows[1]["internal_marks"]

    # Inject realistic data-quality problems into exam_marks:
    # - 'AB' (absent)
    # - NULL / empty string
    # - Out-of-range (<0 or >100)
    indices = list(range(len(exam_rows)))
    rng.shuffle(indices)

    for i in indices[:30]:
        exam_rows[i]["external_marks"] = "AB"
        exam_rows[i]["total_marks"] = "AB"

    for i in indices[30:50]:
        exam_rows[i]["total_marks"] = ""

    for i in indices[50:62]:
        exam_rows[i]["total_marks"] = rng.choice([-5, -12, -1])

    for i in indices[62:74]:
        exam_rows[i]["total_marks"] = rng.choice([104, 112, 125])

    # Inject exact duplicate student-subject rows in attendance and exam_marks
    dup_att_indices = rng.sample(range(len(attendance_rows)), 25)
    for idx in dup_att_indices:
        attendance_rows.append(dict(attendance_rows[idx]))

    dup_mrk_indices = rng.sample(range(len(exam_rows)), 25)
    for idx in dup_mrk_indices:
        exam_rows.append(dict(exam_rows[idx]))

    # Write CSV files
    def write_csv(filename: str, fieldnames: list[str], rows: list[dict]) -> None:
        filepath = output_dir / filename
        with filepath.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in rows:
                writer.writerow({k: r[k] for k in fieldnames})

    write_csv(
        "students.csv",
        ["student_id", "student_name", "department", "semester", "batch_year", "gender"],
        students,
    )
    write_csv(
        "subjects.csv",
        ["subject_id", "subject_name", "department", "semester", "credits", "max_marks"],
        subjects,
    )
    write_csv(
        "attendance.csv",
        ["attendance_id", "student_id", "subject_id", "semester", "classes_held", "classes_attended", "attendance_pct"],
        attendance_rows,
    )
    write_csv(
        "exam_marks.csv",
        ["mark_id", "student_id", "subject_id", "semester", "internal_marks", "external_marks", "total_marks", "exam_date"],
        exam_rows,
    )

    print(f"Generated raw dataset in {output_dir}:")
    print(f"  students.csv   : {len(students)} rows")
    print(f"  subjects.csv   : {len(subjects)} rows")
    print(f"  attendance.csv : {len(attendance_rows)} rows (includes {len(dup_att_indices)} exact duplicates)")
    print(f"  exam_marks.csv : {len(exam_rows)} rows (includes {len(dup_mrk_indices)} exact duplicates)")


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    generate_dataset(project_root / "data" / "raw")
