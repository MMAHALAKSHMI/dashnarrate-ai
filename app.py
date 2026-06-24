
import streamlit as st
import pandas as pd
from io import StringIO

st.set_page_config(page_title="DashNarrate AI", page_icon="📊", layout="wide")

st.title("📊 DashNarrate AI")
st.subheader("AI Executive Dashboard Narrator")
st.write(
    "Upload KPI data and get an executive-ready summary, KPI health status, risks, "
    "and recommended actions."
)

SAMPLE_CSV = """KPI,Current,Previous,Target,Unit
SLA Compliance,92,87,95,%
Ticket Backlog,420,510,350,count
Average Resolution Time,18,15,12,hours
Employee Feedback Score,4.1,3.8,4.2,/5
Productivity Index,78,72,80,score
"""

def status_for(row):
    kpi = str(row["KPI"]).lower()
    current = float(row["Current"])
    target = float(row["Target"])

    lower_is_better = any(word in kpi for word in ["backlog", "resolution time", "delay", "cost", "breach"])

    if lower_is_better:
        if current <= target:
            return "Green"
        elif current <= target * 1.20:
            return "Amber"
        else:
            return "Red"
    else:
        if current >= target:
            return "Green"
        elif current >= target * 0.90:
            return "Amber"
        else:
            return "Red"

def trend_for(row):
    kpi = str(row["KPI"]).lower()
    current = float(row["Current"])
    previous = float(row["Previous"])
    unit = row.get("Unit", "")

    change = current - previous
    pct_change = (change / previous * 100) if previous != 0 else 0

    lower_is_better = any(word in kpi for word in ["backlog", "resolution time", "delay", "cost", "breach"])
    if change == 0:
        direction = "remained stable"
        impact = "neutral"
    elif lower_is_better:
        direction = "improved" if change < 0 else "deteriorated"
        impact = "positive" if change < 0 else "negative"
    else:
        direction = "improved" if change > 0 else "deteriorated"
        impact = "positive" if change > 0 else "negative"

    return direction, impact, pct_change

def recommendation_for(row):
    kpi = str(row["KPI"]).lower()
    status = row["Status"]

    if status == "Green":
        return "Maintain current operating rhythm and continue monitoring."
    if "sla" in kpi:
        return "Review near-breach tickets daily, prioritize aging cases, and rebalance workload."
    if "backlog" in kpi:
        return "Temporarily assign additional resources to high-volume queues and clear aged tickets."
    if "resolution" in kpi or "time" in kpi:
        return "Analyze bottleneck stages, improve escalation routing, and reduce dependency delays."
    if "feedback" in kpi:
        return "Review negative feedback themes and create targeted manager-level action plans."
    if "productivity" in kpi:
        return "Identify low-productivity teams, review workload allocation, and automate repetitive tasks."
    return "Investigate root causes and define corrective actions with clear ownership."

def generate_narrative(df):
    red = df[df["Status"] == "Red"]
    amber = df[df["Status"] == "Amber"]
    green = df[df["Status"] == "Green"]

    lines = []
    lines.append("### Executive Summary")

    if len(red) > 0:
        lines.append(
            f"The dashboard indicates **{len(red)} critical KPI(s)** requiring immediate leadership attention. "
            f"The most important concern is **{red.iloc[0]['KPI']}**, which is currently at "
            f"**{red.iloc[0]['Current']}{red.iloc[0]['Unit']}** against a target of "
            f"**{red.iloc[0]['Target']}{red.iloc[0]['Unit']}**."
        )
    elif len(amber) > 0:
        lines.append(
            f"Overall performance is stable, but **{len(amber)} KPI(s)** are in the warning zone. "
            "Leadership should act early to prevent these from becoming critical issues."
        )
    else:
        lines.append(
            "Overall performance is healthy. All tracked KPIs are meeting or exceeding target expectations."
        )

    lines.append("")
    lines.append("### Key KPI Insights")

    for _, row in df.iterrows():
        direction, impact, pct = trend_for(row)
        lines.append(
            f"- **{row['KPI']}** is **{row['Status']}**. It {direction} by **{abs(pct):.1f}%** "
            f"from the previous period. Recommended action: {row['Recommendation']}"
        )

    lines.append("")
    lines.append("### Leadership Action Priority")
    if len(red) > 0:
        lines.append("1. Address Red KPIs within 24–48 hours.")
        lines.append("2. Assign owners for each high-risk metric.")
        lines.append("3. Review daily progress until the KPI returns to Amber or Green.")
    elif len(amber) > 0:
        lines.append("1. Monitor Amber KPIs closely for the next reporting cycle.")
        lines.append("2. Run root-cause analysis before the issue escalates.")
        lines.append("3. Share a short action update with stakeholders.")
    else:
        lines.append("1. Continue current strategy.")
        lines.append("2. Capture best practices from high-performing teams.")
        lines.append("3. Use the current trend as a benchmark for future reviews.")

    return "\n".join(lines)

with st.expander("Need a sample file? Click here"):
    st.download_button(
        "Download sample KPI CSV",
        data=SAMPLE_CSV,
        file_name="sample_kpi_data.csv",
        mime="text/csv"
    )
    st.code(SAMPLE_CSV)

uploaded_file = st.file_uploader("Upload KPI CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    st.info("No file uploaded yet. Using sample KPI data for demo.")
    df = pd.read_csv(StringIO(SAMPLE_CSV))

required_cols = {"KPI", "Current", "Previous", "Target", "Unit"}
if not required_cols.issubset(df.columns):
    st.error("CSV must contain these columns: KPI, Current, Previous, Target, Unit")
    st.stop()

df["Status"] = df.apply(status_for, axis=1)
df["Recommendation"] = df.apply(recommendation_for, axis=1)

col1, col2, col3 = st.columns(3)
col1.metric("Total KPIs", len(df))
col2.metric("Critical KPIs", len(df[df["Status"] == "Red"]))
col3.metric("Warning KPIs", len(df[df["Status"] == "Amber"]))

st.markdown("## KPI Health Dashboard")
st.dataframe(df, use_container_width=True)

st.markdown("## AI-Generated Executive Narrative")
narrative = generate_narrative(df)
st.markdown(narrative)

st.download_button(
    "Download Executive Summary",
    data=narrative,
    file_name="dashnarrate_executive_summary.md",
    mime="text/markdown"
)

st.markdown("---")
st.caption("Prototype built for AI Catalyst: converts dashboard KPI data into executive-ready insights and action recommendations.")
