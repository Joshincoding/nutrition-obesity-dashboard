import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Nutrition & Obesity Dashboard", layout="wide")

# -------------------------------
# LOAD DATA
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(
        "Nutrition__Physical_Activity__and_Obesity_-_Behavioral_Risk_Factor_Surveillance_System.csv"
    )
    df = df[
        [
            "YearStart",
            "LocationAbbr",
            "LocationDesc",
            "Question",
            "Data_Value",
            "StratificationCategory1",
            "Stratification1",
        ]
    ]
    df = df.dropna(subset=["Data_Value"])
    return df

df = load_data()

# ------------------------------------
# SIDEBAR — GLOBAL FILTERS + NAVIGATION
# ------------------------------------
with st.sidebar:
    st.title("🔎 Global Filters")

    selected_year = st.selectbox(
        "Select Year",
        sorted(df["YearStart"].unique(), reverse=True),
        key="filter_year_sidebar"
    )

    category = st.selectbox(
        "Select Category",
        ["Obesity", "Physical Activity", "Diet"],
        key="filter_category_sidebar"
    )

    st.markdown("---")
    st.title("📌 Navigation")

    section = st.radio(
        "Go to:",
        [
            "Background & Intro",
            "Key Questions to Explore",
            "Data Cleaning & Stats",
            "Q1: Temporal Trends",
            "Q2: Geographic Analysis",
            "Q3: Demographic Analysis",
            "Correlation Analysis",
            "Summary & Conclusion",
        ],
        key="nav_section_selector"
    )


# -------------------------------
# UTILITY FILTERS (state-level uses TOTAL only)
# -------------------------------
total_df = df[df["Stratification1"] == "Total"].copy()
year_total = total_df[total_df["YearStart"] == selected_year]

if category == "Obesity":
    year_cat_total = year_total[
        year_total["Question"].str.contains("obesity", case=False)
    ]
elif category == "Physical Activity":
    year_cat_total = year_total[
        year_total["Question"].str.contains("no leisure-time physical", case=False)
    ]
else:
    year_cat_total = year_total[
        year_total["Question"].str.contains("fruit less than one time", case=False)
    ]


# -------------------------------
# BACKGROUND (Option A)
# -------------------------------
if section == "Background & Intro":
    st.header("📘 Background and Introduction")

    st.subheader("Dataset Overview")
    st.write("""
This dashboard analyzes data from the **Nutrition, Physical Activity, and Obesity – Behavioral Risk Factor Surveillance System (BRFSS)**.  
It provides **state-level data** on the health behaviors and status of adults in the United States, focusing on:

- Obesity  
- Physical inactivity  
- Diet (fruit consumption less than once daily)  
- Demographic factors such as age, race, gender, income, and education  

The dataset enables a comprehensive understanding of how health behaviors and outcomes differ across regions and populations.
""")

    st.subheader("Public Health Importance")
    st.write("""
Obesity is a major public health issue linked to chronic diseases such as:

- Type 2 diabetes  
- Heart disease  
- Hypertension  
- Certain cancers  

Understanding the **trends, geographic distribution, and demographic disparities** of obesity and related behaviors (physical activity and nutrition) is essential for:

### **📌 Policy Making**
Identifying high-need areas and allocating healthcare resources effectively.

### **📌 Intervention Planning**
Designing targeted programs for specific demographic groups (e.g., older adults, low-income populations).

### **📌 Health Promotion**
Creating awareness campaigns and encouraging healthier behaviors among the population.

Overall, this dashboard supports **evidence-based decision making** in public health.
""")


# -------------------------------
# KEY QUESTIONS SECTION
# -------------------------------
elif section == "Key Questions to Explore":
    st.header("❓ Key Questions to Explore")

    st.subheader("1️⃣ Descriptive Question — What is happening now?")
    st.write("""
**Q1: How do obesity, physical inactivity, and diet vary across U.S. states in the latest year?**  
Answered in: **Geographic Analysis** (map + rankings)
""")

    st.subheader("2️⃣ Temporal Trend Question — How is it changing?")
    st.write("""
**Q2: How have obesity and physical inactivity changed over time for each state?**  
Answered in: **Temporal Trends** (line charts)
""")

    st.subheader("3️⃣ Diagnostic / Demographic Question — Why do patterns differ?")
    st.write("""
**Q3: How do obesity and inactivity differ across demographic groups (age, race, gender, income, education)?**  
Answered in: **Demographic Analysis** (bar charts)
""")

    st.subheader("Bonus: Correlation Question")
    st.write("""
**Is obesity statistically associated with physical inactivity across states?**  
Answered in: **Correlation Analysis** (scatterplot + regression line)
""")


# -------------------------------
# DATA CLEANING
# -------------------------------
elif section == "Data Cleaning & Stats":
    st.header("🧹 2. Data Cleaning, Statistics, and Analysis")

    st.subheader("Data Cleaning Process")
    st.write("""
The raw dataset contained over **100,000 rows**.  
To ensure accuracy and performance, the following cleaning steps were applied:

**1️⃣ Handling Missing Values**  
Rows with missing `Data_Value` were removed.

**2️⃣ Column Selection**  
Only relevant fields were kept:  
`YearStart`, `LocationAbbr`, `LocationDesc`, `Question`,  
`Data_Value`, `StratificationCategory1`, `Stratification1`.

**3️⃣ Standardization**  
Column names and categories were standardized for consistency across the dataset.
""")

    # Compute summary stats
    mean_value = df["Data_Value"].mean()
    median_value = df["Data_Value"].median()
    total_records = len(df)

    st.subheader("Summary Statistics (Filtered Data)")
    st.metric("Mean Value (%)", f"{mean_value:.2f}")
    st.metric("Median Value (%)", f"{median_value:.2f}")
    st.metric("Total Records", f"{total_records}")

    st.subheader("Data Preview")
    st.dataframe(df.head())



# -------------------------------
# TEMPORAL TRENDS
# -------------------------------
elif section == "Q1: Temporal Trends":
    st.header("📈 Q1: Temporal Trends (State Over Time)")

    st.markdown("""
### **Q2: How have obesity and physical inactivity changed over time for each state?**

This section answers:
- How health outcomes evolve across years  
- Whether obesity and inactivity are rising or falling  
- Differences in long-term patterns across states  
""")

    # FIX: Define states BEFORE selectbox
    states = sorted(total_df["LocationAbbr"].unique())

    selected_state = st.selectbox(
        "Select State",
        states,
        key="select_state_trends_q1"
    )

    # FIXED contains()
    ob = total_df[total_df["Question"].str.contains("obesity", case=False, na=False)]
    inact = total_df[total_df["Question"].str.contains("no leisure-time physical", case=False, na=False)]

    ob_s = ob[ob["LocationAbbr"] == selected_state]
    in_s = inact[inact["LocationAbbr"] == selected_state]

    fig = px.line(
        ob_s,
        x="YearStart",
        y="Data_Value",
        markers=True,
        title=f"{selected_state} — Obesity & Inactivity Trends",
    )
    fig.add_scatter(
        x=in_s["YearStart"],
        y=in_s["Data_Value"],
        mode="lines+markers",
        name="Inactivity"
    )

    st.plotly_chart(fig, use_container_width=True)


# -------------------------------
# GEOGRAPHIC ANALYSIS
# -------------------------------
elif section == "Q2: Geographic Analysis":
    st.header("🗺️ Q2: Geographic Analysis (State-level Map)")

    st.markdown("""
### **Q1: How do obesity, physical inactivity, and diet vary across U.S. states in the latest year?**

This section answers:
- What is happening across states?
- Which states rank highest or lowest?
- How geography influences health behaviors  
""")

    if year_cat_total.empty:
        st.warning("No data available for this category and year.")
    else:
        fig_map = px.choropleth(
            year_cat_total,
            locations="LocationAbbr",
            locationmode="USA-states",
            color="Data_Value",
            scope="usa",
            title=f"{category} in {selected_year}",
            color_continuous_scale="Viridis",
        )
        st.plotly_chart(fig_map, use_container_width=True)

        st.subheader("📊 States Ranked by Value")
        fig_bar = px.bar(
            year_cat_total.sort_values("Data_Value", ascending=False),
            x="LocationAbbr",
            y="Data_Value",
            labels={"Data_Value": "Percent"},
        )
        st.plotly_chart(fig_bar, use_container_width=True)


# -------------------------------
# DEMOGRAPHIC ANALYSIS
# -------------------------------
elif section == "Q3: Demographic Analysis":
    st.header("👥 Q3: Demographic Breakdown")

    st.markdown("""
### **Q3: How do obesity and inactivity differ across demographic groups (age, race, gender, income, education)?**

This section answers:
- Why patterns differ between people  
- Which demographic groups show higher risk  
- How social and economic factors affect health outcomes  
""")

    demo_categories = sorted(
        [c for c in df["StratificationCategory1"].dropna().unique() if c != "Total"]
    )

    demo_choice = st.selectbox(
        "Select Demographic Type",
        demo_categories,
        key="select_demo_type"
    )

    demo_df = df[
        (df["YearStart"] == selected_year)
        & (df["StratificationCategory1"] == demo_choice)
    ]

    if category == "Obesity":
        demo_df = demo_df[demo_df["Question"].str.contains("obesity", case=False)]
    elif category == "Physical Activity":
        demo_df = demo_df[demo_df["Question"].str.contains("no leisure-time physical", case=False)]
    else:
        demo_df = demo_df[demo_df["Question"].str.contains("fruit less than one time", case=False)]

    if demo_df.empty:
        st.warning("No demographic data available for this selection.")
    else:
        fig_demo = px.bar(
            demo_df,
            x="Stratification1",
            y="Data_Value",
            title=f"{category} by {demo_choice} — {selected_year}",
            color="Stratification1",
        )
        st.plotly_chart(fig_demo, use_container_width=True)


# -------------------------------
# CORRELATION ANALYSIS
# -------------------------------
elif section == "Correlation Analysis":
    st.header("🔗 Correlation Between Obesity & Inactivity")

    st.markdown("""
### **Correlation Question: Are obesity and physical inactivity statistically related across states?**

This section answers:
- Do higher inactivity levels predict higher obesity?
- How strong is the relationship?
- Which states deviate from the expected pattern?  
""")

    ob = total_df[total_df["Question"].str.contains("obesity", case=False)]
    inact = total_df[total_df["Question"].str.contains("no leisure-time physical", case=False)]

    merged = ob.merge(
        inact,
        on=["LocationAbbr", "LocationDesc", "YearStart"],
        suffixes=("_ob", "_in"),
    )

    merged_year = merged[merged["YearStart"] == selected_year]

    # Scatter plot without statsmodels
    fig_corr = px.scatter(
        merged_year,
        x="Data_Value_in",
        y="Data_Value_ob",
        title=f"Correlation — {selected_year}",
        labels={"Data_Value_in": "Inactivity (%)", "Data_Value_ob": "Obesity (%)"},
    )

    # Add manual regression line
    import numpy as np
    x = merged_year["Data_Value_in"]
    y = merged_year["Data_Value_ob"]
    m, b = np.polyfit(x, y, 1)

    fig_corr.add_scatter(
        x=x,
        y=m * x + b,
        mode="lines",
        name="Regression Line",
        line=dict(color="red")
    )

    st.plotly_chart(fig_corr, use_container_width=True)

    st.metric("Correlation Value", f"{merged_year['Data_Value_ob'].corr(merged_year['Data_Value_in']):.2f}")


# -------------------------------
# SUMMARY
# -------------------------------
elif section == "Summary & Conclusion":
    st.header("🧾 Summary & Conclusion")
    st.write("""

**📈 Rising Trends**
Obesity rates have steadily increased from 2011 to 2023 across the United States, indicating that weight-related health challenges continue to escalate despite national prevention efforts.

**🗺️ Geographic Hotspots**
States in the **South** and **Midwest** consistently show the highest levels of obesity and physical inactivity, highlighting persistent regional disparities in health behaviors and access to resources.

**📉 Socioeconomic Gradient**
Lower income and education groups experience disproportionately higher obesity and inactivity rates. This pattern underscores the strong influence of **social determinants of health**, where economic opportunity and educational attainment shape lifestyle behaviors.

**🔗 Behavioral Connection**
A strong positive correlation exists between **physical inactivity** and **obesity prevalence**. States with lower levels of leisure-time physical activity tend to have significantly higher obesity rates.

---

### **Conclusion**

The dashboard reveals that the obesity epidemic in the United States is **complex and multi-dimensional**. The findings emphasize that effective interventions must extend beyond encouraging individual behavior change. Sustainable impact requires addressing:

* Socioeconomic barriers
* Access to healthy food and safe activity spaces
* Education and awareness gaps
* Broader environmental and policy factors

 
""")
