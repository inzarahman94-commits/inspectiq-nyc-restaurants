import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="InspectIQ - NYC Restaurant Health Insights", layout="wide")

st.title("🍽️ InspectIQ: Data-Driven Insights for NYC Restaurant Health Compliance")
st.markdown("""
**Helping restaurant owners and managers reduce health code violations, avoid fines, and protect their reputation.**  
Powered by official NYC DOHMH Restaurant Inspection Results data.
""")

# Load aggregated data
@st.cache_data
def load_data():
    grade_boro = pd.read_csv("grade_by_boro.csv", index_col=0)
    top_viol = pd.read_csv("top_critical_violations.csv")
    top_cuisine = pd.read_csv("top_violations_by_cuisine.csv")
    top_combo = pd.read_csv("top_violations_by_boro_cuisine.csv")
    
    # Load stats as a dictionary and convert numeric values safely
    stats_series = pd.read_csv("overall_stats.csv", index_col=0).squeeze()
    stats = {}
    for key, val in stats_series.items():
        try:
            stats[key] = float(val)
        except (ValueError, TypeError):
            stats[key] = val
    
    return grade_boro, top_viol, top_cuisine, top_combo, stats

grade_boro, top_viol, top_cuisine, top_combo, stats = load_data()

# Sidebar
st.sidebar.header("Navigation")
section = st.sidebar.radio("Go to", ["Dashboard", "Risk Assessment Tool", "About"])

if section == "Dashboard":
    st.header("Analytical Dashboard: Understanding the Problem")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Inspection Records (2020+)", f"{int(stats['total_inspections_rows']):,}")
    col2.metric("Unique Restaurants", f"{int(stats['unique_restaurants']):,}")
    col3.metric("% Critical Violations", f"{stats['pct_critical']:.1f}%")
    col4.metric("% A-Grade Rows", f"{stats['pct_A_grade_rows']:.1f}%")
    
    st.subheader("Grade Distribution by Borough")
    fig_grade = px.bar(grade_boro.reset_index(), x="BORO", y=["A", "B", "C", "Not Graded"],
                       title="Percentage of Inspection Records by Grade and Borough",
                       labels={"value": "Percentage", "variable": "Grade"},
                       barmode="group")
    st.plotly_chart(fig_grade, use_container_width=True)
    
    st.subheader("Most Common Critical Violations Citywide")
    fig_viol = px.bar(top_viol.head(10), x="Count", y="Violation", orientation="h",
                      title="Top 10 Critical Violations",
                      labels={"Violation": "Violation Description"})
    fig_viol.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_viol, use_container_width=True)
    
    st.info("""
    **Key Insights:**
    - Temperature control (hot/cold holding) and sanitation of food contact surfaces are the most frequent critical issues.
    - Pest evidence (mice, flies) remains a major problem across the city.
    - Approximately half of records lack a final grade (pending adjudication or no violations cited in some cases).
    - These patterns justify targeted training and monitoring tools for restaurant operators.
    """)

elif section == "Risk Assessment Tool":
    st.header("Functional Pilot: Personalized Risk Assessment & Recommendations")
    st.markdown("""
    Select your restaurant's borough and cuisine type to see the most common critical violations for similar establishments 
    and receive actionable recommendations to improve inspection outcomes.
    """)
    
    boroughs = sorted(top_combo["BORO"].unique())
    cuisines = sorted(top_combo["CUISINE DESCRIPTION"].unique())
    
    col1, col2 = st.columns(2)
    selected_boro = col1.selectbox("Select Borough", boroughs)
    selected_cuisine = col2.selectbox("Select Cuisine Type", cuisines)
    
    if st.button("Generate Insights"):
        filtered = top_combo[
            (top_combo["BORO"] == selected_boro) & 
            (top_combo["CUISINE DESCRIPTION"] == selected_cuisine)
        ].sort_values("Count", ascending=False)
        
        if filtered.empty:
            st.warning("Limited data for this combination. Showing citywide top issues for this cuisine instead.")
            filtered = top_cuisine[top_cuisine["CUISINE DESCRIPTION"] == selected_cuisine].sort_values("Count", ascending=False)
        
        if not filtered.empty:
            st.subheader(f"Top Critical Violations for {selected_cuisine} in {selected_boro}")
            for i, row in filtered.head(5).iterrows():
                st.markdown(f"**{row['VIOLATION DESCRIPTION']}**  \nOccurrences in similar restaurants: {row['Count']}")
            
            st.subheader("Recommended Actions")
            recommendations = {
                "temperature": "Implement daily temperature logs for all refrigerators, freezers, and hot-holding units. Train staff on proper cooling and reheating procedures. Invest in calibrated thermometers.",
                "sanit": "Establish a strict cleaning schedule for all food contact surfaces. Use proper sanitizer concentrations and test strips. Assign responsibility to specific staff members.",
                "pest": "Schedule regular professional pest control. Seal entry points, maintain cleanliness in storage areas, and eliminate food debris promptly. Document all pest control activities.",
                "certificate": "Ensure at least one certified Food Protection Certificate holder is present during all hours of operation. Consider certifying multiple staff members.",
                "hand": "Verify handwashing stations are fully stocked and accessible. Post clear signage and conduct regular training on proper handwashing technique.",
                "default": "Conduct regular self-inspections using the NYC DOHMH checklist. Focus on the most common issues above and document corrective actions."
            }
            
            recs_shown = set()
            for desc in filtered["VIOLATION DESCRIPTION"].head(3):
                desc_lower = str(desc).lower()
                if any(k in desc_lower for k in ["temp", "held", "cooling", "hot", "cold"]):
                    key = "temperature"
                elif any(k in desc_lower for k in ["wash", "sanit", "surface", "clean"]):
                    key = "sanit"
                elif any(k in desc_lower for k in ["mice", "flies", "pest", "roach"]):
                    key = "pest"
                elif "certificate" in desc_lower or "fpc" in desc_lower:
                    key = "certificate"
                elif "hand" in desc_lower:
                    key = "hand"
                else:
                    key = "default"
                
                if key not in recs_shown:
                    st.success(recommendations[key])
                    recs_shown.add(key)
            
            if not recs_shown:
                st.success(recommendations["default"])
            
            st.caption("Recommendations are based on patterns in official NYC inspection data. Always consult current DOHMH guidelines and consider professional food safety training.")
        else:
            st.error("No data available for the selected combination.")

else:  # About
    st.header("About InspectIQ")
    st.markdown("""
    ### Business Problem
    New York City restaurants face significant financial and reputational risks from health code violations. 
    Critical violations can lead to fines, temporary closures, lower letter grades (visible to the public), and loss of customers.
    
    Many small and independent restaurant owners lack easy access to data-driven insights about the most common pitfalls 
    in their specific cuisine type and neighborhood.
    
    ### Solution
    InspectIQ provides:
    1. An analytical dashboard revealing citywide and borough-level patterns in inspection outcomes.
    2. A personalized risk assessment tool that identifies the highest-risk violation categories for a given cuisine and borough, 
       along with practical recommendations.
    
    ### Data Source
    Official **DOHMH New York City Restaurant Inspection Results** dataset from NYC Open Data  
    (https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)  
    Analysis covers inspections from 2020 onward.
    
    ### How to Use
    - Use the **Dashboard** to understand the broader landscape of restaurant health compliance in NYC.
    - Use the **Risk Assessment Tool** to generate targeted recommendations for your establishment or a prospective location.
    
    This is a functional pilot developed as a student project to demonstrate the application of data analytics to a real business problem.
    """)

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit • Data from NYC Open Data")
