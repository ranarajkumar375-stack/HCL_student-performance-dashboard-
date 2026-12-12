# Star Schema & ER Diagram Guide (for draw.io)

**Project #12: Student Performance and Attendance Dashboard**

---

## 1. Visual Overview (Mermaid ER Diagram)

```mermaid
erDiagram
    dim_student ||--o{ fact_student_performance : "earns (1:N)"
    dim_subject ||--o{ fact_student_performance : "evaluated in (1:N)"
    dim_semester ||--o{ fact_student_performance : "recorded in (1:N)"
    dim_semester ||--o{ dim_student : "enrolled in (1:N)"
    dim_semester ||--o{ dim_subject : "offered in (1:N)"

    dim_student {
        TEXT student_id PK
        TEXT student_name
        TEXT department
        INTEGER semester FK
        INTEGER batch_year
        TEXT gender
    }

    dim_subject {
        TEXT subject_id PK
        TEXT subject_name
        TEXT department
        INTEGER semester FK
        INTEGER credits
        INTEGER max_marks
    }

    dim_semester {
        INTEGER semester PK
        TEXT semester_label
        TEXT academic_year
    }

    fact_student_performance {
        TEXT performance_id PK
        TEXT attendance_id
        TEXT student_id FK
        TEXT subject_id FK
        INTEGER semester FK
        INTEGER classes_held
        INTEGER classes_attended
        REAL attendance_pct
        TEXT mark_id
        INTEGER internal_marks
        INTEGER external_marks
        REAL total_marks
        INTEGER is_absent
        INTEGER is_invalid_mark
        TEXT exam_date
        TEXT department
        INTEGER is_defaulter
        TEXT attendance_status
        TEXT grade
        TEXT pass_status
    }
```

---

## 2. Entities, Keys & Cardinalities

| Entity | Role | Primary Key (PK) | Foreign Keys (FK) | Cardinality with Fact Table |
| :--- | :--- | :--- | :--- | :--- |
| **`dim_student`** | Dimension | `student_id` | `semester` -> `dim_semester(semester)` | **1 : N** (One student has 4 subject performance rows) |
| **`dim_subject`** | Dimension | `subject_id` | `semester` -> `dim_semester(semester)` | **1 : N** (One subject has 25 student performance rows) |
| **`dim_semester`** | Dimension | `semester` | None | **1 : N** (One semester has 400 performance rows) |
| **`fact_student_performance`** | Fact | `performance_id` | `student_id`, `subject_id`, `semester` | **N : 1** to each dimension; unique on `(student_id, subject_id, semester)` |

---

## 3. Step-by-Step Guide to Draw This in draw.io

1. **Open draw.io** (https://app.diagrams.net/) and create a **Blank Diagram**.
2. **Enable Entity Relation Shapes:**
   - In the left sidebar, click **More Shapes...** -> check **Entity Relation** under *Software* -> click **Apply**.
3. **Create the 4 Table Boxes:**
   - Drag 4 **Table** shapes (the 3-column/2-column ER table boxes) onto the canvas.
   - Arrange them in a **Star Schema** layout:
     - **Center:** `fact_student_performance`
     - **Left:** `dim_student`
     - **Right:** `dim_subject`
     - **Top or Bottom:** `dim_semester`
4. **Add Columns & Key Icons:**
   - Mark Primary Keys with **PK** (bold + underline) and Foreign Keys with **FK** (italic).
   - **`dim_student`:** `PK student_id`, `student_name`, `department`, `FK semester`, `batch_year`, `gender`
   - **`dim_subject`:** `PK subject_id`, `subject_name`, `department`, `FK semester`, `credits`, `max_marks`
   - **`dim_semester`:** `PK semester`, `semester_label`, `academic_year`
   - **`fact_student_performance`:** `PK performance_id`, `FK student_id`, `FK subject_id`, `FK semester`, `attendance_id`, `classes_held`, `classes_attended`, `attendance_pct`, `mark_id`, `internal_marks`, `external_marks`, `total_marks`, `is_absent`, `is_invalid_mark`, `exam_date`, `department`, `is_defaulter`, `attendance_status`, `grade`, `pass_status`
5. **Draw Crow's Foot Relationships (1:N):**
   - Connect `dim_student.student_id` -> `fact_student_performance.student_id`:
     - **Source end (dim_student):** `1` (Mandatory One — double vertical bar `||`)
     - **Target end (fact_student_performance):** `0..N` (Optional Many — circle + crow's foot `o<`)
   - Connect `dim_subject.subject_id` -> `fact_student_performance.subject_id`:
     - **Source end:** `||` (`1`) -> **Target end:** `o<` (`0..N`)
   - Connect `dim_semester.semester` -> `fact_student_performance.semester`:
     - **Source end:** `||` (`1`) -> **Target end:** `o<` (`0..N`)
   - *(Optional snowflake links)* Connect `dim_semester.semester` (`||`) -> `dim_student.semester` (`o<`) and `dim_subject.semester` (`o<`).
6. **Style & Export:**
   - Color dimension headers light blue (`#DAE8FC`) and the fact table header light gold/orange (`#FFE6CC`) so the star schema stands out visually.
   - Export as PNG/SVG (`File -> Export as -> PNG`) and save to `docs/` or `reports/charts/` for your project report.
