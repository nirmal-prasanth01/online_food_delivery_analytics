# ------------------------
# IMPORTS
# ------------------------
import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
from sqlalchemy import create_engine

# ------------------------
# PAGE CONFIG
# ------------------------
st.set_page_config(
    page_title="Online Food Delivery Dashboard",
    page_icon="🍔",
    layout="wide"
)

# ============================================================
# UI / UX STYLING  (PASTE CSS HERE - ALWAYS AFTER set_page_config)
# ============================================================
st.markdown("""
<style>

.stApp {
    background: linear-gradient(120deg, #fdfbfb 0%, #ebedee 100%);
    font-family: 'Segoe UI', sans-serif;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1f2933);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

h1, h2, h3 {
    color: #111827;
    font-weight: 700;
}

div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #ffffff, #f3f4f6);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0px 8px 25px rgba(0,0,0,0.08);
    border-left: 6px solid #6366f1;
}

.css-1r6slb0, .css-12w0qpk {
    background: white;
    border-radius: 18px;
    padding: 10px;
    box-shadow: 0px 8px 25px rgba(0,0,0,0.08);
}

.stButton>button {
    background: linear-gradient(135deg, #6366f1, #22d3ee);
    color: white;
    border-radius: 12px;
    border: none;
    padding: 10px 18px;
    font-weight: bold;
}

[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}

.stSuccess {
    background: #ecfeff;
    border-left: 6px solid #06b6d4;
}

</style>
""", unsafe_allow_html=True)

# ------------------------
# TITLE
# ------------------------
st.title("🍔 Online Food Delivery Analytics Dashboard")
st.markdown("### Professional Data Science Dashboard | GUVI Project")

# ============================================================
# DATABASE CONNECTION
# ============================================================
engine = create_engine("mysql+pymysql://root:Root%40123@localhost/online_food_delivery_db")

@st.cache_data
def load_data():
    df = pd.read_sql("SELECT * FROM online_food_orders", engine)
    return df

with st.spinner("Loading smart analytics..."):
    df = load_data()

# ============================================================
# DATA FIXING
# ============================================================
df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')

# ============================================================
# SIDEBAR FILTERS
# ============================================================
st.sidebar.header("🎯 Smart Filters")

city_filter = st.sidebar.multiselect(
    "Select City",
    df['City'].unique(),
    default=list(df['City'].unique())
)

day_filter = st.sidebar.multiselect(
    "Select Day Type",
    df['Order_Day'].unique(),
    default=list(df['Order_Day'].unique())
)

filtered_df = df[
    (df['City'].isin(city_filter)) &
    (df['Order_Day'].isin(day_filter))
]

st.sidebar.markdown("---")
st.sidebar.info("Use filters to explore business patterns.")

# ============================================================
# KPI METRICS
# ============================================================
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("📦 Total Orders", filtered_df.shape[0])
c2.metric("💰 Total Revenue", f"₹ {filtered_df['Order_Value'].sum():,.0f}")
c3.metric("🧾 Avg Order Value", f"₹ {filtered_df['Order_Value'].mean():.2f}")
c4.metric("⭐ Avg Rating", f"{filtered_df['Restaurant_Rating'].mean():.2f}")
c5.metric("⏱ Avg Delivery Time", f"{filtered_df['Delivery_Time_Min'].mean():.2f} min")

# ============================================================
# BUSINESS PERFORMANCE
# ============================================================
st.markdown("## 📊 Business Performance")

col1, col2 = st.columns(2)

city_rev = filtered_df.groupby("City")['Order_Value'].sum().reset_index()
fig_city = px.bar(city_rev, x='City', y='Order_Value', color='City',
                  title="💰 Revenue by City",
                  color_discrete_sequence=px.colors.qualitative.Bold)
col1.plotly_chart(fig_city, use_container_width=True)

top_cuisine = filtered_df['Cuisine_Type'].value_counts().head(5).reset_index()
top_cuisine.columns = ['Cuisine', 'Orders']
fig_cuisine = px.bar(top_cuisine, x='Orders', y='Cuisine', orientation='h',
                     title="🍜 Top Cuisine Types",
                     color='Orders', color_continuous_scale='turbo')
col2.plotly_chart(fig_cuisine, use_container_width=True)

# ============================================================
# DELIVERY PERFORMANCE
# ============================================================
st.markdown("## 🚴 Delivery Performance")

c3, c4 = st.columns(2)

plt.figure(figsize=(6,4))
sns.histplot(filtered_df['Delivery_Time_Min'], bins=30, kde=True)
plt.title("Delivery Time Distribution")
c3.pyplot(plt)

fig_scatter = px.scatter(filtered_df, x='Distance_km', y='Delivery_Time_Min',
                          title="📍 Distance vs Delivery Time",
                          opacity=0.5, color='City')
c4.plotly_chart(fig_scatter, use_container_width=True)

# ============================================================
# CUSTOMER INSIGHTS
# ============================================================
st.markdown("## 🧑 Customer Insights")

c5, c6 = st.columns(2)

age_group = filtered_df['Customer_Age_Group'].value_counts().reset_index()
age_group.columns = ['Age Group', 'Orders']
fig_age = px.pie(age_group, names='Age Group', values='Orders', hole=0.55,
                 title="Orders by Age Group",
                 color_discrete_sequence=px.colors.sequential.Agsunset)
c5.plotly_chart(fig_age, use_container_width=True)

plt.figure(figsize=(6,4))
sns.countplot(x='Restaurant_Rating', data=filtered_df)
plt.xticks(rotation=45)
plt.title("Restaurant Rating Distribution")
c6.pyplot(plt)

# ============================================================
# RAW DATA
# ============================================================
st.divider()
with st.expander("📂 View Raw Data"):
    st.dataframe(filtered_df.head(100))

st.success("Dashboard Loaded Successfully")

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown("<center>🚀 Designed & Developed by <b>Nirmal Prasanth K</b> | GUVI Final Project</center>",
            unsafe_allow_html=True)