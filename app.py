
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student At-Risk Analysis",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# 2. APPLICATION TITLE
# ==========================================

st.title("🎓 Student At-Risk Analysis System")

st.write(
    "An interactive application for identifying "
    "students who may need academic support."
)

# ==========================================
# 3. LOAD AND PREPARE DATASET
# ==========================================

@st.cache_data
def load_default_data():
    return pd.read_csv("student_risk_profiles.csv")


def prepare_data(data):

    data = data.copy()

    required_columns = [
        "Student_ID",
        "Department",
        "Attendance (%)",
        "math_score",
        "reading_score",
        "writing_score",
        "science_score"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    subjects = [
        "math_score",
        "reading_score",
        "writing_score",
        "science_score"
    ]

    for col in subjects + ["Attendance (%)"]:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data["Risk_Subject_Count"] = (
        data[subjects] < 50
    ).sum(axis=1)

    def classify_risk(count):
        if count <= 1:
            return "Low Risk"
        elif count == 2:
            return "Medium Risk"
        else:
            return "High Risk"

    data["Overall_Risk"] = (
        data["Risk_Subject_Count"].apply(classify_risk)
    )

    def find_weak_subjects(row):
        weak = [
            subject.replace("_score", "").title()
            for subject in subjects
            if pd.notna(row[subject]) and row[subject] < 50
        ]

        return ", ".join(weak) if weak else "None"

    data["Risk_Subjects"] = data.apply(
        find_weak_subjects, axis=1
    )

    return data


# ==========================================
# 4. SIDEBAR - DATASET UPLOAD
# ==========================================

st.sidebar.header("⚙️ Application Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload Student Dataset (CSV)",
    type=["csv"]
)

try:

    if uploaded_file is not None:

        uploaded_df = pd.read_csv(uploaded_file)
        df = prepare_data(uploaded_df)

        st.sidebar.success("Uploaded dataset loaded!")

    else:

        df = prepare_data(load_default_data())

        st.sidebar.info("Using default student dataset.")

except Exception as error:

    st.error(f"Dataset Error: {error}")
    st.stop()


# ==========================================
# 5. DASHBOARD OVERVIEW
# ==========================================

total = len(df)

high = (df["Overall_Risk"] == "High Risk").sum()
medium = (df["Overall_Risk"] == "Medium Risk").sum()
low = (df["Overall_Risk"] == "Low Risk").sum()

st.header("📊 Student Overview")

cards = f"""
<div style="display:flex;gap:15px;flex-wrap:wrap;">

<div style="background:#26364A;padding:20px;border-radius:12px;flex:1;min-width:150px;color:white;">
<h3>Total Students</h3>
<h1>{total:,}</h1>
</div>

<div style="background:#632F36;padding:20px;border-radius:12px;flex:1;min-width:150px;color:white;">
<h3>High Risk</h3>
<h1>{high:,}</h1>
</div>

<div style="background:#665126;padding:20px;border-radius:12px;flex:1;min-width:150px;color:white;">
<h3>Medium Risk</h3>
<h1>{medium:,}</h1>
</div>

<div style="background:#20533D;padding:20px;border-radius:12px;flex:1;min-width:150px;color:white;">
<h3>Low Risk</h3>
<h1>{low:,}</h1>
</div>

</div>
"""

st.html(cards)

st.success("Dataset loaded successfully!")


# ==========================================
# 6. SUBJECT-WISE RISK ANALYSIS
# ==========================================

st.header("📚 Subject-wise Risk Analysis")

subjects = {
    "Mathematics": "math_score",
    "Reading": "reading_score",
    "Writing": "writing_score",
    "Science": "science_score"
}

subject_results = []

for name, column in subjects.items():

    count = (df[column] < 50).sum()
    percentage = count / len(df) * 100

    subject_results.append({
        "Subject": name,
        "At-Risk Students": count,
        "Percentage (%)": round(percentage, 2)
    })

subject_df = pd.DataFrame(subject_results)

st.html(
    subject_df.to_html(index=False)
)


# ==========================================
# 7. DEPARTMENT-WISE RISK ANALYSIS
# ==========================================

st.header("🏢 Department-wise Risk Analysis")

department_risk = pd.crosstab(
    df["Department"],
    df["Overall_Risk"]
)

risk_order = ["High Risk", "Medium Risk", "Low Risk"]

department_risk = department_risk.reindex(
    columns=risk_order,
    fill_value=0
)

st.html(
    department_risk.to_html()
)


# ==========================================
# 8. RISK DISTRIBUTION CHART
# ==========================================

st.header("📈 Overall Risk Distribution")

risk_counts = df["Overall_Risk"].value_counts()

fig, ax = plt.subplots(figsize=(7, 4))

risk_counts.reindex(
    risk_order, fill_value=0
).plot(
    kind="bar",
    ax=ax
)

ax.set_title("Number of Students in Each Risk Category")
ax.set_xlabel("Risk Category")
ax.set_ylabel("Number of Students")
ax.tick_params(axis="x", rotation=0)

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# ==========================================
# 9. DEPARTMENT COMPARISON CHART
# ==========================================

st.header("📊 Department Comparison")

fig, ax = plt.subplots(figsize=(9, 5))

department_risk.plot(
    kind="bar",
    ax=ax
)

ax.set_title("Risk Distribution Across Departments")
ax.set_xlabel("Department")
ax.set_ylabel("Number of Students")

plt.xticks(rotation=0)
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# ==========================================
# 10. ATTENDANCE ANALYSIS
# ==========================================

st.header("📅 Attendance Analysis")

attendance_df = df.copy()

attendance_df["Attendance_Category"] = pd.cut(
    attendance_df["Attendance (%)"],
    bins=[-1, 60, 75, 90, 100],
    labels=["Below 60%", "60–75%", "75–90%", "Above 90%"]
)

attendance_risk = pd.crosstab(
    attendance_df["Attendance_Category"],
    attendance_df["Overall_Risk"]
)

st.html(attendance_risk.to_html())

fig, ax = plt.subplots(figsize=(9, 4))

attendance_risk.reindex(
    columns=risk_order, fill_value=0
).plot(
    kind="bar",
    ax=ax
)

ax.set_title("Attendance Category vs Student Risk")
ax.set_xlabel("Attendance Category")
ax.set_ylabel("Number of Students")

plt.xticks(rotation=0)
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# ==========================================
# 11. FILTER STUDENTS
# ==========================================

st.header("🔎 Filter Student Records")

col1, col2 = st.columns(2)

with col1:

    departments = ["All"] + sorted(
        df["Department"].dropna().unique().tolist()
    )

    selected_department = st.selectbox(
        "Select Department",
        departments
    )

with col2:

    risks = ["All"] + risk_order

    selected_risk = st.selectbox(
        "Select Risk Category",
        risks
    )

filtered_df = df.copy()

if selected_department != "All":

    filtered_df = filtered_df[
        filtered_df["Department"] == selected_department
    ]

if selected_risk != "All":

    filtered_df = filtered_df[
        filtered_df["Overall_Risk"] == selected_risk
    ]

st.write("Matching Students:", len(filtered_df))

display_columns = [
    "Student_ID",
    "Department",
    "Attendance (%)",
    "math_score",
    "reading_score",
    "writing_score",
    "science_score",
    "Overall_Risk"
]

st.html(
    filtered_df[display_columns].head(100).to_html(index=False)
)


# ==========================================
# 12. INDIVIDUAL STUDENT SEARCH
# ==========================================

st.header("🔍 Individual Student Risk Profile")

student_id = st.text_input(
    "Enter Student ID (Example: S1005)"
)

if student_id:

    student = df[
        df["Student_ID"].astype(str).str.upper()
        == student_id.strip().upper()
    ]

    if not student.empty:

        record = student.iloc[0]

        st.success("Student found!")

        st.subheader("Student Information")

        st.html(
            student.to_html(index=False)
        )

        st.subheader("Academic Risk Assessment")

        st.write(
            "Overall Risk:",
            record["Overall_Risk"]
        )

        st.write(
            "Number of At-Risk Subjects:",
            record["Risk_Subject_Count"]
        )

        if record["Risk_Subjects"] != "None":

            st.warning(
                "Subjects requiring attention: "
                + str(record["Risk_Subjects"])
            )

        else:

            st.success(
                "No subjects are below the risk threshold."
            )

    else:

        st.error("Student ID not found.")


# ==========================================
# 13. DOWNLOAD ANALYSIS RESULTS
# ==========================================

st.header("📥 Download Analysis Results")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Complete Student Risk Analysis",
    data=csv_data,
    file_name="student_risk_analysis_results.csv",
    mime="text/csv"
)


# ==========================================
# 14. FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Student At-Risk Analysis System | "
    "Academic Risk Identification and Analysis"
)
