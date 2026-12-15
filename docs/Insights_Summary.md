# Insights Summary — Student Performance & Attendance Dashboard
**Project No. 12 | Domain: HR and Education**  
*All statistics below are verified directly from `data/clean/`, `reports/kpis.json`, and `reports/sql_outputs/`.*

---

## 1. Overall Student Performance
| Metric | Verified Value | Source |
| :--- | :--- | :--- |
| **Total Students** | **600** (`150` per dept: CSE, ECE, ME, IT) | `reports/kpis.json` |
| **Total Exam Records** | **2,400** (`4` subjects per student across `96` subjects) | `reports/kpis.json` |
| **Overall Pass Rate %** | **97.0%** (`2,328` Pass / `72` Fail) | `reports/kpis.json`, `q1_overall_and_dept_pass_rates.csv` |
| **Average Marks** | **70.22** (out of 100) | `q1_overall_and_dept_pass_rates.csv` |
| **Average Attendance %** | **80.84%** | `reports/kpis.json` |
| **Absent Count (`is_absent = 1`)** | **50** records (`2.08%` of all exam records) | `data/clean/fact_student_performance.csv` |

### Department-Wise Breakdown (`q1_overall_and_dept_pass_rates.csv`)
| Department | Total Records | Passed | Pass Rate % | Average Marks | Average Attendance % |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **CSE** | 600 | 584 | **97.33%** | **70.77** | 79.94% |
| **IT** | 600 | 584 | **97.33%** | 69.61 | 80.72% |
| **ME** | 600 | 583 | 97.17% | **71.19** | **82.50%** |
| **ECE** | 600 | 577 | 96.17% | 69.31 | 80.20% |

- **Top Performing Department:** **CSE** leads on pass rate (**97.33%**, tied with IT) with higher average marks (**70.77** vs IT's **69.61**), while **ME** achieves the highest average marks (**71.19**) and highest average attendance (**82.50%**).

---

## 2. Subject-Wise Performance & Top-Performing Students

### Grade Distribution (`fact_student_performance.csv`)
- **B+:** `695` | **B:** `593` | **A:** `441` | **C:** `310` | **A+:** `213` | **D:** `76` | **F:** `72`

### Highest-Failure & Absenteeism Subjects (`q6_subject_absenteeism_and_failure.csv`)
| Subject ID | Subject Name | Dept | Sem | Absent Count | Absent Rate % | Fail Count | Fail Rate % | Avg Marks |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **ECE401** | Communication Systems | ECE | 4 | 4 | 16.00% | 5 | **20.00%** | 55.20 |
| **ECE202** | Network Analysis | ECE | 2 | 2 | 8.00% | 2 | 8.00% | 66.08 |
| **ECE301** | Analog Circuits | ECE | 3 | 2 | 8.00% | 2 | 8.00% | 63.96 |
| **ECE302** | Digital Electronics | ECE | 3 | 2 | 8.00% | 2 | 8.00% | 66.56 |
| **IT503** | Network Security | IT | 5 | 2 | 8.00% | 2 | 8.00% | 63.88 |

### Top-Performing Students & Tie Handling (`q3_subject_toppers_dense_rank.csv`)
Using `DENSE_RANK() OVER (PARTITION BY subject_id ORDER BY total_marks DESC)` (excluding absent records), tied top scorers share **Rank 1** without skipping ranks:
- **CSE101 (Engineering Mathematics I):** `BT25CSE024` (Priya Chatterjee) — **100.0** marks (`77.78%` attendance)
- **CSE102 (Programming in C):** `BT25CSE011` (Reyansh Chatterjee) — **100.0** marks (`73.08%` attendance)
- **CSE103 (Basic Electrical Engineering) — 3-way Rank 1 Tie:** `BT25CSE001` (Khushi Saxena), `BT25CSE002` (Sakshi Joshi), `BT25CSE003` (Dev Das) — **89.0** marks each
- **CSE104 (Engineering Physics) — 3-way Rank 1 Tie:** `BT25CSE001` (Khushi Saxena), `BT25CSE002` (Sakshi Joshi), `BT25CSE008` (Vivaan Pandey) — **98.0** marks each

---

## 3. Attendance Analysis & Low-Attendance Defaulters (`< 75%`)
- **Total Defaulter Records (`< 75%`):** **694** out of **2,400** (`28.92%` of all subject enrollments).
- **Unique Students Affected:** **290** out of **600** students (`48.33%`) have `< 75%` attendance in at least one subject.
- **Department Breakdown of Defaulters (`q2_low_attendance_defaulters.csv`):**
  - **CSE:** `200` defaulter records (`79` unique students)
  - **ECE:** `186` defaulter records (`81` unique students)
  - **IT:** `163` defaulter records (`70` unique students)
  - **ME:** `145` defaulter records (`60` unique students)

### Attendance Bands vs. Exam Marks (`q4_attendance_band_vs_marks.csv`)
| Attendance Band | Record Count | Avg Attendance % | Avg Marks | Pass Rate % |
| :--- | ---: | ---: | ---: | ---: |
| **1. Critical (`<60%`)** | 97 | 54.77% | **55.71** | 94.85% |
| **2. Defaulter (`60%–74.99%`)** | 597 | 68.48% | **62.89** | 96.15% |
| **3. Regular (`75%–89.99%`)** | 1,113 | 81.90% | **70.88** | 97.39% |
| **4. High (`>=90%`)** | 593 | 95.56% | **78.73** | 97.47% |

---

## 4. Semester-Wise Performance Trends (`q5_semester_trend_lag.csv`)
| Semester | Avg Marks | Score Change (`LAG`) | Avg Attendance % | Pass Rate % |
| :--- | ---: | ---: | ---: | ---: |
| **Semester 1** | 70.95 | — | 81.26% | 97.25% |
| **Semester 2** | 70.54 | -0.41 | 81.72% | 96.50% |
| **Semester 3** | **68.94** | **-1.60** | **78.31%** | 96.75% |
| **Semester 4** | 69.80 | +0.86 | 81.31% | 96.75% |
| **Semester 5** | 69.75 | -0.05 | 81.15% | 96.50% |
| **Semester 6** | **71.33** | **+1.58** | 81.27% | **98.25%** |

---

## 5. Key Findings
1. **Strong Positive Attendance–Marks Link:** Non-absent students show a Pearson correlation of **r = 0.4999** between attendance % and exam marks. Students with `>=90%` attendance score **23.02 marks higher** on average (`78.73` vs `55.71`) than students below `60%` attendance.
2. **High Academic Pass Rate vs. Detention Risk:** While `97.0%` of records pass academically (`>= 40` marks), **694** records (`290` unique students) fall below the mandatory `75%` attendance threshold—meaning strict detention rules (`sp_calculate_student_grades`) would detain a large cohort despite passing marks.
3. **Semester 3 Dip:** Semester 3 records the lowest average attendance (`78.31%`) and lowest average marks (`68.94`, a `-1.60` drop from Semester 2) before recovering in Semester 6 (`71.33` marks, `98.25%` pass rate).
4. **ECE401 Outlier:** `ECE401 - Communication Systems` has the highest failure rate (**20.00%**, `5/25` failed) and absenteeism (**16.00%**, `4/25` absent).

---

## 6. Recommendations
1. **Mid-Semester Early-Warning Alerts:** Flag students trending between `75%` and `80%` attendance—especially in **CSE** (`79` defaulters) and **ECE** (`81` defaulters)—for advisor counseling before final detention lock.
2. **Targeted Academic Support for High-Fail Courses:** Conduct extra problem-solving tutorials and mid-term reviews for **ECE401 (Communication Systems)** and Semester 3 core subjects.
3. **Source Data Validation:** Enforce department code dropdowns (`CSE`, `ECE`, `ME`, `IT`) and `[0, 100]` numeric mark bounds at ERP entry to eliminate the `102` casing errors and `24` out-of-range marks observed in raw data.

---

## 7. Conclusion
The combined SQL, Python, and Power BI analysis confirms that attendance is the single strongest behavioral driver of exam performance (`r = 0.4999`). Deploying this dashboard enables faculty and HODs to move from reactive end-of-semester failure lists to proactive mid-semester student support.
