# Power BI Desktop Setup Guide
**Project #12: Student Performance and Attendance Dashboard**

---

## 1. Click-by-Click Import of `data/clean/` CSVs

1. **Open Power BI Desktop** and select **Blank report**.
2. On the **Home** ribbon, click **Get data** -> **Text/CSV**.
3. Navigate to `student-performance-dashboard/data/clean/` and select `fact_student_performance.csv` -> click **Open** -> click **Load** (repeat for `dim_student.csv`, `dim_subject.csv`, and `dim_semester.csv`).
4. Click **Transform data** on the **Home** ribbon to open **Power Query Editor** and verify data types for each table:
   - **`dim_student`:** `student_id` (Text), `student_name` (Text), `department` (Text), `semester` (Whole Number), `batch_year` (Whole Number), `gender` (Text).
   - **`dim_subject`:** `subject_id` (Text), `subject_name` (Text), `department` (Text), `semester` (Whole Number), `credits` (Whole Number), `max_marks` (Whole Number).
   - **`dim_semester`:** `semester` (Whole Number), `semester_label` (Text), `academic_year` (Text).
   - **`fact_student_performance`:** `performance_id` (Text), `student_id` (Text), `subject_id` (Text), `semester` (Whole Number), `classes_held` (Whole Number), `classes_attended` (Whole Number), `attendance_pct` (Decimal Number), `internal_marks` (Whole Number), `external_marks` (Whole Number), `total_marks` (Decimal Number), `is_absent` (Whole Number), `is_invalid_mark` (Whole Number), `exam_date` (Date), `department` (Text), `is_defaulter` (Whole Number), `attendance_status` (Text), `grade` (Text), `pass_status` (Text).
5. Ensure **Use First Row as Headers** is applied on all 4 tables, then click **Close & Apply** on the **Home** ribbon.

---

## 2. Star-Schema Relationships (Model View)

1. Click the **Model view** icon on the left sidebar of Power BI Desktop.
2. Remove any auto-detected relationships between `dim_semester` and `dim_student` or `dim_subject` (keep only direct dimension-to-fact relationships to avoid ambiguous filter paths).
3. Create/verify the following **3 active relationships**:

| From Table (Fact) | From Column | To Table (Dimension) | To Column | Cardinality | Cross-Filter Direction | Active |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fact_student_performance` | `student_id` | `dim_student` | `student_id` | **Many to One (`*:1`)** | **Single** | Yes |
| `fact_student_performance` | `subject_id` | `dim_subject` | `subject_id` | **Many to One (`*:1`)** | **Single** | Yes |
| `fact_student_performance` | `semester` | `dim_semester` | `semester` | **Many to One (`*:1`)** | **Single** | Yes |

> **Tip:** In your **Report view**, always use `dim_student[department]`, `dim_semester[semester_label]`, and `dim_subject[subject_name]` for slicers so filters flow cleanly from dimensions down to `fact_student_performance`.

---

## 3. Copy-Paste DAX Measures

Create a dedicated measures table (optional: **Home** -> **Enter data** -> name it `_Measures`) or add these measures directly to `fact_student_performance` via **New measure**:

### 1. Total Students
Counts the unique number of students in the current filter context.
```dax
Total Students = 
DISTINCTCOUNT(fact_student_performance[student_id])
```

### 2. Pass Rate %
Calculates the percentage of exam records with `pass_status = "Pass"`.
```dax
Pass Rate % = 
DIVIDE(
    CALCULATE(
        COUNTROWS(fact_student_performance),
        fact_student_performance[pass_status] = "Pass"
    ),
    COUNTROWS(fact_student_performance),
    0
)
```
*(Format this measure as **Percentage** with 2 decimal places.)*

### 3. Average Marks
Computes the mean `total_marks` across all visible exam records.
```dax
Average Marks = 
AVERAGE(fact_student_performance[total_marks])
```

### 4. Average Attendance %
Computes the mean `attendance_pct` across all visible student-subject records.
```dax
Average Attendance % = 
AVERAGE(fact_student_performance[attendance_pct])
```

### 5. Low Attendance Defaulters (<75%)
Counts student-subject records where `attendance_pct` is strictly below 75%.
```dax
Low Attendance Defaulters (<75%) = 
CALCULATE(
    COUNTROWS(fact_student_performance),
    fact_student_performance[is_defaulter] = 1
)
```

### 6. Absent Count
Counts the number of exam records where the student was marked absent (`is_absent = 1`).
```dax
Absent Count = 
CALCULATE(
    COUNTROWS(fact_student_performance),
    fact_student_performance[is_absent] = 1
)
```

### 7. Student Subject Rank (Tie-Aware with `DENSE`)
Ranks non-absent students within each subject by `total_marks` descending, giving tied top scorers the exact same rank without gaps.
```dax
Student Subject Rank = 
IF(
    HASONEVALUE(dim_student[student_id]) && HASONEVALUE(dim_subject[subject_id]),
    RANKX(
        FILTER(
            ALLSELECTED(dim_student),
            CALCULATE(MAX(fact_student_performance[is_absent])) = 0
        ),
        CALCULATE(MAX(fact_student_performance[total_marks])),
        ,
        DESC,
        Dense
    ),
    BLANK()
)
```

---

## 4. Recommended Dashboard Layout
- **Top Row (KPI Cards):** `Total Students`, `Pass Rate %`, `Average Marks`, `Average Attendance %`, `Low Attendance Defaulters (<75%)`, `Absent Count`.
- **Left Slicer Pane:** `dim_student[department]`, `dim_semester[semester_label]`, `dim_subject[subject_name]`, `fact_student_performance[attendance_status]`.
- **Main Visuals:**
  1. **Clustered Bar Chart:** `Pass Rate %` by `dim_student[department]` and `dim_subject[subject_name]`.
  2. **Line & Clustered Column Chart:** `Average Marks` and `Pass Rate %` by `dim_semester[semester_label]`.
  3. **Scatter Chart:** `attendance_pct` (X-axis) vs `total_marks` (Y-axis), legend = `attendance_status`, with a constant line at `75`.
  4. **Table Visual (Subject Toppers):** `dim_subject[subject_id]`, `dim_subject[subject_name]`, `dim_student[student_id]`, `dim_student[student_name]`, `Average Marks`, `Student Subject Rank` (filter visual to `Student Subject Rank <= 3`).

---

## 5. 3-Page Power BI Report Blueprint & Drill-Through Design

### Accessible Color Palette (WCAG AA / Colorblind-Safe)
| Role | Hex Code | Usage |
| :--- | :--- | :--- |
| **Primary Accent (Blue)** | `#0072B2` | Primary KPI cards, trend lines, department bars |
| **Positive / Eligible / Pass (Teal-Green)** | `#009E73` | `Eligible >=75%`, `Pass` bars, high-attendance markers |
| **Warning / Borderline (Amber)** | `#E69F00` | Absenteeism highlight, secondary reference lines |
| **Alert / Defaulter / Fail (Vermilion)** | `#D55E00` | `Defaulter <75%`, `Fail` bars, conditional alert formatting |
| **Text & Axis Dark Slate** | `#1F2937` | Titles, axis labels, data labels |
| **Card / Canvas Neutral** | `#F8FAFC` | Visual backgrounds and KPI card fill |

---

### Standard Slicers (Placed & Synced on Pages 1, 2, and 3)
Add a consistent top or left slicer bar on **Page 1**, **Page 2**, and **Page 3** using these exact fields, then enable **View -> Sync slicers** across all 3 pages:
1. `dim_student[department]` (Dropdown / Tile slicer)
2. `dim_semester[semester_label]` (Dropdown / Tile slicer)
3. `dim_subject[subject_name]` (Dropdown with Search enabled)
4. `fact_student_performance[attendance_status]` (Tile / List slicer: `Eligible >=75%`, `Defaulter <75%`)

---

### Page 1: Executive Overview
- **Top Row — 5 KPI Cards:**
  - `Total Students`, `Pass Rate %`, `Average Marks`, `Average Attendance %`, `Low Attendance Defaulters (<75%)`.
- **Bottom-Left — Semester Pass Rate Trend (Line Chart):**
  - **X-axis:** `dim_semester[semester_label]` (sorted by `dim_semester[semester]`)
  - **Y-axis:** `Pass Rate %` (Line color `#0072B2`, Data labels **On**)
  - **Secondary Y-axis (optional):** `Average Marks`
- **Bottom-Right — Department Average Marks (Clustered Bar Chart):**
  - **Y-axis:** `dim_student[department]`
  - **X-axis:** `Average Marks` (Bar color `#0072B2`, Data labels **On**, Tooltip: `Pass Rate %`)

---

### Page 2: Subject Performance & Toppers
- **Left Half — Subject Pass/Fail Breakdown (Stacked Bar Chart):**
  - **Y-axis:** `dim_subject[subject_name]`
  - **X-axis:** Count of `fact_student_performance[performance_id]`
  - **Legend:** `fact_student_performance[pass_status]` (`Pass` = `#009E73`, `Fail` = `#D55E00`)
  - **Sort:** Descending by `Fail` count or ascending by `Pass Rate %`.
- **Right Half — Subject Toppers Matrix (Matrix / Table Visual):**
  - **Rows:** `dim_subject[subject_id]`, `dim_subject[subject_name]`, `dim_student[student_id]`, `dim_student[student_name]`
  - **Values:** `Average Marks`, `Average Attendance %`, `Student Subject Rank`
  - **Visual-Level Filter:** `Student Subject Rank` `is less than or equal to` `3` (displays all tied toppers sharing rank 1, 2, or 3 via `RANKX(..., DESC, Dense)`).
  - **Formatting:** Enable **Stepped layout = Off** in Row headers so subject, ID, and student name appear in clean columns.

---

### Page 3: Attendance Defaulters (<75%) & Absenteeism
- **Top Summary Strip:** `Low Attendance Defaulters (<75%)` card + `Absent Count` card.
- **Left Half — Defaulter Action Table (Table Visual):**
  - **Columns:** `dim_student[student_id]`, `dim_student[student_name]`, `dim_student[department]`, `dim_semester[semester_label]`, `dim_subject[subject_id]`, `attendance_pct`, `total_marks`, `grade`, `pass_status`.
  - **Visual-Level Filter:** `fact_student_performance[attendance_status]` = `"Defaulter <75%"`.
  - **Conditional Formatting:**
    - `attendance_pct`: **Background color** rules (`< 60` -> light red `#FEE2E2` with `#D55E00` font; `60 to 74.99` -> light amber `#FEF3C7`).
    - `pass_status`: **Font color** rule (`"Fail"` -> `#D55E00` bold).
- **Right Half — Attendance % vs. Marks (Scatter Chart):**
  - **X-axis:** `fact_student_performance[attendance_pct]` (Don't summarize, or use `performance_id` in **Values** / Details)
  - **Y-axis:** `fact_student_performance[total_marks]`
  - **Legend:** `fact_student_performance[attendance_status]` (`Eligible >=75%` = `#009E73`, `Defaulter <75%` = `#D55E00`)
  - **Analytics Pane:** Add an **X-Axis Constant Line** at `75` (dashed, `#1F2937`) to mark the mandatory attendance cutoff.

---

### Drill-Through Page: Student Detail
1. Create a 4th report tab named **Student Detail**.
2. Drag `dim_student[student_id]` into the **Drill through** well in the Visualizations pane (keep **Keep all filters = On**).
3. Power BI automatically adds a **Back** button in the top-left corner.
4. Add:
   - **Student Profile Multi-Row Card:** `dim_student[student_name]`, `dim_student[department]`, `dim_student[batch_year]`, `dim_student[gender]`.
   - **KPI Cards:** `Average Marks`, `Average Attendance %`, `Low Attendance Defaulters (<75%)`, `Absent Count`.
   - **Subject Breakdown Table:** `dim_subject[subject_id]`, `dim_subject[subject_name]`, `classes_held`, `classes_attended`, `attendance_pct`, `internal_marks`, `external_marks`, `total_marks`, `grade`, `pass_status`.
5. **Usage:** Right-click any `student_id` or `student_name` on **Page 2** (Toppers) or **Page 3** (Defaulters) -> **Drill through** -> **Student Detail**.
