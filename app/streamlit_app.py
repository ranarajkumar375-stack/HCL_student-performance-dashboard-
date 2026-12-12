"""Interactive Student Performance & Attendance Dashboard (Streamlit).

Run instructions:
    1. Activate virtual environment: .venv\\Scripts\\activate
    2. Install Streamlit (if not installed): pip install streamlit altair
    3. Launch dashboard from project root: streamlit run app/streamlit_app.py
"""

from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Student Performance & Attendance Dashboard",
    page_icon="🎓",
    layout="wide",
)

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load star-schema CSVs from data/clean/ and join for interactive slicing."""
    dim_student = pd.read_csv(CLEAN_DIR / "dim_student.csv")
    dim_subject = pd.read_csv(CLEAN_DIR / "dim_subject.csv")
    dim_semester = pd.read_csv(CLEAN_DIR / "dim_semester.csv")
    fact = pd.read_csv(CLEAN_DIR / "fact_student_performance.csv")

    df = (
        fact.merge(dim_student[["student_id", "student_name", "batch_year", "gender"]], on="student_id", how="left")
        .merge(dim_subject[["subject_id", "subject_name", "credits"]], on="subject_id", how="left")
        .merge(dim_semester[["semester", "semester_label", "academic_year"]], on="semester", how="left")
    )
    return df


df = load_data()

st.title("🎓 Student Performance & Attendance Dashboard")
st.markdown("Monitor pass rates, `<75%` attendance defaulters, attendance–marks correlation, and tie-aware subject toppers.")

# --- Sidebar Filters ---
st.sidebar.header("Filters")

dept_options = sorted(df["department"].unique().tolist())
selected_depts = st.sidebar.multiselect("Department", dept_options, default=dept_options)

sem_options = sorted(df["semester"].unique().tolist())
selected_sems = st.sidebar.multiselect("Semester", sem_options, default=sem_options)

subj_pool = df[df["department"].isin(selected_depts) & df["semester"].isin(selected_sems)]
subj_options = sorted(
    subj_pool[["subject_id", "subject_name"]]
    .drop_duplicates()
    .apply(lambda r: f"{r['subject_id']} - {r['subject_name']}", axis=1)
    .tolist()
)
selected_subj_labels = st.sidebar.multiselect("Subject (optional)", subj_options, default=[])

att_options = sorted(df["attendance_status"].unique().tolist())
selected_att_status = st.sidebar.multiselect("Attendance Status", att_options, default=att_options)

# Apply filters
filtered = df[
    df["department"].isin(selected_depts)
    & df["semester"].isin(selected_sems)
    & df["attendance_status"].isin(selected_att_status)
].copy()

if selected_subj_labels:
    selected_subj_ids = [lbl.split(" - ", 1)[0] for lbl in selected_subj_labels]
    filtered = filtered[filtered["subject_id"].isin(selected_subj_ids)].copy()

if filtered.empty:
    st.warning("No records match the current filter selection. Adjust the sidebar filters to view data.")
    st.stop()

# --- 4 KPI Metric Cards ---
total_students = int(filtered["student_id"].nunique())
pass_rate_pct = float((filtered["pass_status"] == "Pass").mean() * 100)
avg_att_pct = float(filtered["attendance_pct"].mean())
defaulter_records = int((filtered["attendance_pct"] < 75.0).sum())
defaulter_students = int(filtered.loc[filtered["attendance_pct"] < 75.0, "student_id"].nunique())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Students", f"{total_students:,}", f"{len(filtered):,} exam records")
k2.metric("Pass Rate %", f"{pass_rate_pct:.2f}%")
k3.metric("Avg Attendance %", f"{avg_att_pct:.2f}%")
k4.metric("Low-Attendance Defaulters (<75%)", f"{defaulter_records:,}", f"{defaulter_students:,} unique students")

st.divider()

# --- Interactive Charts (Row 1) ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("1. Pass Rate by Subject")
    subj_perf = (
        filtered.groupby(["subject_id", "subject_name", "department"], as_index=False)
        .agg(
            enrolled=("student_id", "count"),
            pass_rate_pct=("pass_status", lambda s: round(float((s == "Pass").mean() * 100), 2)),
            avg_marks=("total_marks", lambda s: round(float(s.mean()), 2)),
        )
        .sort_values("pass_rate_pct", ascending=True)
    )
    bar_chart = (
        alt.Chart(subj_perf)
        .mark_bar()
        .encode(
            x=alt.X("pass_rate_pct:Q", title="Pass Rate (%)", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("subject_id:N", sort=subj_perf["subject_id"].tolist(), title="Subject"),
            color=alt.Color("department:N", title="Department"),
            tooltip=["subject_id", "subject_name", "department", "enrolled", "pass_rate_pct", "avg_marks"],
        )
        .properties(height=380)
        .interactive()
    )
    st.altair_chart(bar_chart, use_container_width=True)

with col_right:
    st.subheader("2. Attendance % vs. Marks")
    scatter_df = filtered[filtered["is_absent"] == 0]
    scatter = (
        alt.Chart(scatter_df)
        .mark_circle(size=45, opacity=0.6)
        .encode(
            x=alt.X("attendance_pct:Q", title="Attendance (%)", scale=alt.Scale(domain=[30, 102])),
            y=alt.Y("total_marks:Q", title="Total Marks (out of 100)", scale=alt.Scale(domain=[0, 105])),
            color=alt.Color(
                "attendance_status:N",
                scale=alt.Scale(domain=["Eligible >=75%", "Defaulter <75%"], range=["#2ca02c", "#d62728"]),
                title="Attendance Status",
            ),
            tooltip=["student_id", "student_name", "subject_id", "attendance_pct", "total_marks", "grade"],
        )
        .properties(height=380)
        .interactive()
    )
    threshold_line = alt.Chart(pd.DataFrame({"x": [75]})).mark_rule(strokeDash=[5, 5], color="#333333").encode(x="x:Q")
    st.altair_chart(scatter + threshold_line, use_container_width=True)

st.divider()

# --- Chart / View 3: Subject Toppers Table with DENSE_RANK ties ---
st.subheader("3. Subject Toppers (DENSE_RANK with Ties)")
top_n_rank = st.slider("Show top N ranks per subject", min_value=1, max_value=5, value=3)

present_filtered = filtered[filtered["is_absent"] == 0].copy()
if present_filtered.empty:
    st.info("No non-absent records available to rank in the current filter.")
else:
    present_filtered["subject_rank"] = (
        present_filtered.groupby("subject_id")["total_marks"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )
    toppers = (
        present_filtered[present_filtered["subject_rank"] <= top_n_rank]
        .sort_values(["department", "semester", "subject_id", "subject_rank", "student_id"])
        [[
            "department", "semester", "subject_id", "subject_name",
            "subject_rank", "student_id", "student_name", "total_marks", "attendance_pct", "grade",
        ]]
    )
    st.dataframe(toppers, use_container_width=True, hide_index=True)

st.caption(
    "Data Source: Synthetic B.Tech Academic Dataset (600 students, 96 subjects, 2,400 records) "
    "generated via src/01_generate_data.py (seed 948271) and cleaned via src/02_clean_data.py in data/clean/."
)
