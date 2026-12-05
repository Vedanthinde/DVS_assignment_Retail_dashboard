git commit -m "Initial commit - RetailIQ Dashboard"
# =====================================================================
# RETAILIQ - RETAIL BUSINESS INTELLIGENCE DASHBOARD
# BITS PILANI DIGITAL
# DATA VISUALIZATION AND STORYTELLING
# STREAMLIT COMMUNITY CLOUD DEPLOYMENT
# =====================================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path

# =====================================================================
# 1. PAGE CONFIGURATION
# =====================================================================

st.set_page_config(
    page_title="RetailIQ | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================================
# 2. COLORS
# =====================================================================

NAVY = "#153344"
DARK_NAVY = "#102A3A"
GOLD = "#C9A45C"
CREAM = "#F7F6F2"
WHITE = "#FFFFFF"
BLUE = "#477F9F"
TEAL = "#4E998F"
RED = "#CE7771"
PURPLE = "#8274A8"

PALETTE = [
    BLUE, TEAL, GOLD, PURPLE, RED,
    "#7997AD", "#9AAB82"
]

# =====================================================================
# 3. CSS DESIGN
# =====================================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap'
);

.stApp {
    background: #F7F6F2;
    color: #193747;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2rem;
    max-width: 1550px;
}

h1, h2, h3 {
    color: #153344;
    font-family: 'Manrope', sans-serif;
}

[data-testid="stSidebar"] {
    background: #153344;
    border-right: 3px solid #C9A45C;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #153344;
}

[data-testid="stSidebar"] hr {
    border-color: #496170;
}

.hero {
    background: linear-gradient(
        115deg,
        #153344 0%,
        #1B4051 60%,
        #234D5E 100%
    );
    border-bottom: 5px solid #C9A45C;
    border-radius: 14px;
    padding: 32px 38px;
    margin-bottom: 32px;
}

.hero .eyebrow {
    color: #E1C58B;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 700;
}

.hero h1 {
    color: white !important;
    font-size: 38px;
    margin-top: 15px;
    margin-bottom: 12px;
}

.hero h3 {
    color: white !important;
    font-size: 21px;
    font-weight: 500;
}

.hero p {
    color: #D5E0E5;
    font-size: 14px;
}

.hero .author {
    border-top: 1px solid #527080;
    padding-top: 15px;
    margin-top: 20px;
    color: #E1C58B;
    font-size: 12px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E5E3DD;
    border-top: 4px solid #C9A45C;
    border-radius: 13px;
    padding: 20px 17px;
    min-height: 115px;
    box-shadow: 0 3px 12px rgba(21,51,68,0.06);
}

[data-testid="stMetricLabel"] {
    color: #596C75;
    font-weight: 600;
    font-size: 14px;
}

[data-testid="stMetricValue"] {
    color: #153344;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
}

.section-heading {
    color: #153344;
    font-family: 'Manrope', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin-top: 12px;
}

.section-subtitle {
    color: #849097;
    font-size: 13px;
    margin-bottom: 20px;
}

.insight-card {
    background: white;
    border-left: 4px solid #C9A45C;
    border-radius: 9px;
    padding: 16px;
    margin-bottom: 13px;
    box-shadow: 0 2px 8px rgba(21,51,68,0.04);
}

.insight-card strong {
    color: #153344;
}

.footer {
    border-top: 1px solid #D9D7D0;
    padding-top: 18px;
    margin-top: 35px;
    color: #77858C;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)

# =====================================================================
# 4. LOAD TASK 2 CLEANED DATASET
# =====================================================================

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "BITS_Retail_Cleaned_Integrated.csv"

if not CSV_PATH.exists():
    st.error(
        "Cleaned dataset not found. "
        "Please upload BITS_Retail_Cleaned_Integrated.csv "
        "in the same GitHub repository as app.py."
    )
    st.stop()


@st.cache_data
def load_data(file_path, modified_time):

    data = pd.read_csv(
        file_path,
        encoding="utf-8-sig"
    )

    required_columns = [
        "Order_ID",
        "Order_Date",
        "Region",
        "Category",
        "Subcategory",
        "Customer_Segment",
        "Quantity",
        "Sales",
        "Profit",
        "Discount_Percent"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    data["Order_Date"] = pd.to_datetime(
        data["Order_Date"],
        errors="coerce"
    )

    for col in [
        "Sales",
        "Profit",
        "Quantity",
        "Discount_Percent"
    ]:
        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    data = data.dropna(
        subset=[
            "Order_ID",
            "Order_Date",
            "Sales",
            "Profit"
        ]
    ).copy()

    data["Year"] = data["Order_Date"].dt.year
    data["Month"] = data["Order_Date"].dt.month
    data["Month_Name"] = data["Order_Date"].dt.month_name()
    data["Quarter"] = data["Order_Date"].dt.quarter

    data["Year_Month"] = (
        data["Order_Date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    data["Profit_Margin"] = np.where(
        data["Sales"] != 0,
        data["Profit"] / data["Sales"] * 100,
        np.nan
    )

    data["Loss_Making"] = data["Profit"] < 0

    for col in [
        "Region",
        "Category",
        "Subcategory",
        "Customer_Segment"
    ]:
        data[col] = (
            data[col]
            .fillna("Unknown")
            .astype(str)
        )

    return data


try:
    df = load_data(
        str(CSV_PATH),
        CSV_PATH.stat().st_mtime
    )

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

if df.empty:
    st.error("No valid transactions found in the dataset.")
    st.stop()

# =====================================================================
# 5. HELPER FUNCTIONS
# =====================================================================

def money(value):
    return f"₹{value:,.0f}"


def crore(value):
    return f"₹{value / 10000000:.2f} Cr"


def lakh(value):
    return f"₹{value / 100000:.2f} L"


def calculate_margin(data):

    sales = data["Sales"].sum()

    if sales == 0:
        return 0

    return data["Profit"].sum() / sales * 100


def styled_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        height=height,

        font=dict(
            family="DM Sans",
            color=NAVY,
            size=12
        ),

        title=dict(
            font=dict(
                family="Manrope",
                size=17,
                color=NAVY
            ),
            x=0.02
        ),

        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,

        margin=dict(
            l=35,
            r=25,
            t=65,
            b=40
        ),

        hoverlabel=dict(
            bgcolor=WHITE,
            font_color=NAVY
        ),

        legend=dict(
            orientation="h",
            y=1.08,
            x=1,
            xanchor="right"
        )
    )

    return fig


# =====================================================================
# 6. SIDEBAR NAVIGATION
# =====================================================================

st.sidebar.markdown("""
<div style="padding-top:35px;padding-bottom:12px;">
<h1 style="color:white;font-size:27px;margin:0;">
RetailIQ
</h1>
<p style="color:#AFC1CA;font-size:13px;">
Retail Performance Intelligence
</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### Navigation")

pages = [
    "Executive Overview",
    "Sales & Seasonality",
    "Regional Analysis",
    "Product Portfolio",
    "Discount Strategy",
    "Strategic Recommendations"
]

page = st.sidebar.radio(
    "Navigation",
    pages,
    index=0,
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Global Filters")

years = sorted(df["Year"].dropna().unique().tolist())
regions = sorted(df["Region"].unique().tolist())
categories = sorted(df["Category"].unique().tolist())
segments = sorted(df["Customer_Segment"].unique().tolist())


def sidebar_filter(label, key, values):

    options = ["All"] + list(values)

    return st.sidebar.selectbox(
        label,
        options,
        key=key
    )


if st.sidebar.button(
    "↺ Reset All Filters",
    use_container_width=True
):

    for key in [
        "year_filter",
        "region_filter",
        "category_filter",
        "segment_filter"
    ]:
        st.session_state[key] = "All"

    st.rerun()


selected_year = sidebar_filter(
    "Year",
    "year_filter",
    years
)

selected_region = sidebar_filter(
    "Region",
    "region_filter",
    regions
)

selected_category = sidebar_filter(
    "Product Category",
    "category_filter",
    categories
)

selected_segment = sidebar_filter(
    "Customer Segment",
    "segment_filter",
    segments
)

# =====================================================================
# 7. GLOBAL FILTER APPLICATION
# =====================================================================

filtered = df.copy()

if selected_year != "All":
    filtered = filtered[
        filtered["Year"] == selected_year
    ]

if selected_region != "All":
    filtered = filtered[
        filtered["Region"] == selected_region
    ]

if selected_category != "All":
    filtered = filtered[
        filtered["Category"] == selected_category
    ]

if selected_segment != "All":
    filtered = filtered[
        filtered["Customer_Segment"] == selected_segment
    ]

if filtered.empty:
    st.warning(
        "No transactions match the selected filters."
    )
    st.stop()

filter_description = (
    f"Year: {selected_year} | "
    f"Region: {selected_region} | "
    f"Category: {selected_category} | "
    f"Segment: {selected_segment}"
)

# =====================================================================
# 8. HERO HEADER
# =====================================================================

st.markdown("""
<div class="hero">

<div class="eyebrow">
RETAIL INTELLIGENCE • 2024–2026
</div>

<h1>RetailIQ</h1>

<h3>From Raw Data to Business Decisions</h3>

<p>
Strategic Business Intelligence & Financial Performance Analytics
</p>

<div class="author">
<strong>Project:</strong>
Retail Business Performance Analysis
<br>
<strong>Institution:</strong>
BITS Pilani Digital | MSc Data Science & Artificial Intelligence
<br>
<strong>Course:</strong>
Data Visualization and Storytelling
</div>

</div>
""", unsafe_allow_html=True)

# =====================================================================
# 9. KPI CALCULATIONS
# =====================================================================

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()

profit_margin = calculate_margin(filtered)

total_orders = filtered["Order_ID"].nunique()

loss_orders = filtered.loc[
    filtered["Loss_Making"],
    "Order_ID"
].nunique()

average_discount = filtered["Discount_Percent"].mean()

# =====================================================================
# 10. PAGE 1 - EXECUTIVE OVERVIEW
# =====================================================================

if page == "Executive Overview":

    st.markdown(
        '<div class="section-heading">Executive Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">Active filters: '
        f'{filter_description}</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Net Sales", crore(total_sales))
    c2.metric("Total Profit", lakh(total_profit))
    c3.metric("Profit Margin", f"{profit_margin:.2f}%")
    c4.metric("Total Orders", f"{total_orders:,}")

    st.markdown("---")
    st.markdown("### Business Performance at a Glance")

    annual = filtered.groupby(
        "Year",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            annual,
            x="Year",
            y="Sales",
            title="Annual Sales Performance",
            color_discrete_sequence=[GOLD]
        )

        fig.update_xaxes(type="category")
        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    with col2:

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=annual["Year"].astype(str),
                y=annual["Sales"],
                name="Sales",
                marker_color=BLUE
            )
        )

        fig.add_trace(
            go.Bar(
                x=annual["Year"].astype(str),
                y=annual["Profit"],
                name="Profit",
                marker_color=TEAL
            )
        )

        fig.update_layout(
            title="Sales vs Profit",
            barmode="group",
            yaxis_tickprefix="₹",
            yaxis_tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    st.markdown("### Product Category Contribution")

    category = filtered.groupby(
        "Category",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            category,
            names="Category",
            values="Sales",
            hole=0.5,
            title="Sales Share by Category",
            color_discrete_sequence=PALETTE
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            category,
            x="Category",
            y="Profit",
            title="Profit by Category",
            color_discrete_sequence=[TEAL]
        )

        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    st.markdown("### Additional Business Indicators")

    a, b, c = st.columns(3)

    a.metric("Loss-Making Orders", f"{loss_orders:,}")

    b.metric(
        "Loss-Making Order Share",
        f"{loss_orders / total_orders * 100:.2f}%"
        if total_orders else "0%"
    )

    c.metric(
        "Average Discount",
        f"{average_discount:.2f}%"
    )

# =====================================================================
# 11. PAGE 2 - SALES & SEASONALITY
# =====================================================================

elif page == "Sales & Seasonality":

    st.markdown(
        '<div class="section-heading">Sales & Seasonality</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{filter_description}</div>',
        unsafe_allow_html=True
    )

    monthly = filtered.groupby(
        "Year_Month",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    monthly["Year"] = (
        monthly["Year_Month"].dt.year.astype(str)
    )

    fig = px.line(
        monthly,
        x="Year_Month",
        y="Sales",
        color="Year",
        markers=True,
        title="Monthly Sales Trend",
        color_discrete_sequence=PALETTE
    )

    fig.update_xaxes(
        title="Month",
        dtick="M2",
        tickformat="%b %Y"
    )

    fig.update_yaxes(
        title="Sales (INR)",
        tickprefix="₹",
        tickformat="~s"
    )

    st.plotly_chart(
        styled_chart(fig, 470),
        use_container_width=True
    )

    annual = filtered.groupby(
        "Year",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    annual["Sales_Growth"] = (
        annual["Sales"].pct_change() * 100
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            annual,
            x="Year",
            y="Sales",
            title="Annual Sales Comparison",
            color_discrete_sequence=[GOLD]
        )

        fig.update_xaxes(type="category")
        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    with col2:

        seasonality = filtered.groupby(
            ["Year", "Month"],
            as_index=False
        ).agg(
            Monthly_Sales=("Sales", "sum")
        )

        avg_month = seasonality.groupby(
            "Month",
            as_index=False
        ).agg(
            Average_Sales=("Monthly_Sales", "mean")
        )

        avg_month["Month_Name"] = pd.to_datetime(
            avg_month["Month"],
            format="%m"
        ).dt.month_name()

        avg_month = avg_month.sort_values("Month")

        fig = px.bar(
            avg_month,
            x="Month_Name",
            y="Average_Sales",
            title="Average Sales by Calendar Month",
            color_discrete_sequence=[BLUE]
        )

        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    st.markdown("### Year-on-Year Performance")

    st.dataframe(
        annual.style.format({
            "Sales": "₹{:,.2f}",
            "Profit": "₹{:,.2f}",
            "Sales_Growth": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

# =====================================================================
# 12. PAGE 3 - REGIONAL ANALYSIS
# =====================================================================

elif page == "Regional Analysis":

    st.markdown(
        '<div class="section-heading">Regional Analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{filter_description}</div>',
        unsafe_allow_html=True
    )

    regional = filtered.groupby(
        "Region",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order_ID", "nunique")
    )

    regional["Profit_Margin"] = np.where(
        regional["Sales"] != 0,
        regional["Profit"] / regional["Sales"] * 100,
        0
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            regional.sort_values("Sales"),
            x="Sales",
            y="Region",
            orientation="h",
            title="Sales by Region",
            color_discrete_sequence=[BLUE]
        )

        fig.update_xaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            regional.sort_values("Profit"),
            x="Profit",
            y="Region",
            orientation="h",
            title="Profit by Region",
            color_discrete_sequence=[TEAL]
        )

        fig.update_xaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    fig = px.scatter(
        regional,
        x="Sales",
        y="Profit",
        size="Orders",
        color="Region",
        text="Region",
        title="Regional Sales vs Profitability",
        color_discrete_sequence=PALETTE
    )

    fig.update_traces(
        textposition="top center"
    )

    fig.update_xaxes(
        tickprefix="₹",
        tickformat="~s"
    )

    fig.update_yaxes(
        tickprefix="₹",
        tickformat="~s",
        zeroline=True
    )

    st.plotly_chart(
        styled_chart(fig, 450),
        use_container_width=True
    )

    st.markdown("### Regional Performance Scorecard")

    st.dataframe(
        regional.sort_values(
            "Sales",
            ascending=False
        ).style.format({
            "Sales": "₹{:,.2f}",
            "Profit": "₹{:,.2f}",
            "Profit_Margin": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    if not regional.empty:

        best = regional.loc[
            regional["Sales"].idxmax()
        ]

        worst = regional.loc[
            regional["Sales"].idxmin()
        ]

        st.info(
            f"Highest sales region: {best['Region']} "
            f"({money(best['Sales'])}). "
            f"Lowest sales region: {worst['Region']} "
            f"({money(worst['Sales'])})."
        )

# =====================================================================
# 13. PAGE 4 - PRODUCT PORTFOLIO
# =====================================================================

elif page == "Product Portfolio":

    st.markdown(
        '<div class="section-heading">Product Portfolio</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{filter_description}</div>',
        unsafe_allow_html=True
    )

    category = filtered.groupby(
        "Category",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum")
    )

    category["Profit_Margin"] = np.where(
        category["Sales"] != 0,
        category["Profit"] / category["Sales"] * 100,
        0
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            category,
            names="Category",
            values="Sales",
            hole=0.48,
            title="Category Sales Contribution",
            color_discrete_sequence=PALETTE
        )

        fig.update_traces(
            textinfo="percent+label"
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            category,
            x="Category",
            y="Profit",
            color="Category",
            title="Profit by Category",
            color_discrete_sequence=PALETTE
        )

        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s",
            zeroline=True
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

    st.markdown("### Subcategory Performance")

    subcategory = filtered.groupby(
        ["Category", "Subcategory"],
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum")
    )

    subcategory["Profit_Margin"] = np.where(
        subcategory["Sales"] != 0,
        subcategory["Profit"] / subcategory["Sales"] * 100,
        0
    )

    fig = px.bar(
        subcategory.sort_values("Sales"),
        x="Sales",
        y="Subcategory",
        color="Category",
        orientation="h",
        title="Sales by Subcategory",
        color_discrete_sequence=PALETTE,
        hover_data=["Profit", "Profit_Margin"]
    )

    fig.update_xaxes(
        tickprefix="₹",
        tickformat="~s"
    )

    st.plotly_chart(
        styled_chart(fig, 570),
        use_container_width=True
    )

    fig = px.scatter(
        subcategory,
        x="Sales",
        y="Profit",
        size="Quantity",
        color="Category",
        hover_name="Subcategory",
        title="Subcategory Sales vs Profit",
        color_discrete_sequence=PALETTE
    )

    fig.update_xaxes(
        tickprefix="₹",
        tickformat="~s"
    )

    fig.update_yaxes(
        tickprefix="₹",
        tickformat="~s",
        zeroline=True
    )

    st.plotly_chart(
        styled_chart(fig, 440),
        use_container_width=True
    )

    st.dataframe(
        subcategory.sort_values(
            "Sales",
            ascending=False
        ).style.format({
            "Sales": "₹{:,.2f}",
            "Profit": "₹{:,.2f}",
            "Profit_Margin": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

# =====================================================================
# 14. PAGE 5 - DISCOUNT STRATEGY
# =====================================================================

elif page == "Discount Strategy":

    st.markdown(
        '<div class="section-heading">Discount Strategy</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{filter_description}</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.scatter(
            filtered,
            x="Discount_Percent",
            y="Sales",
            color="Category",
            size="Quantity",
            title="Discount vs Sales",
            hover_data=["Profit", "Region"],
            color_discrete_sequence=PALETTE
        )

        fig.update_xaxes(
            title="Discount Percentage",
            ticksuffix="%"
        )

        fig.update_yaxes(
            tickprefix="₹",
            tickformat="~s"
        )

        st.plotly_chart(
            styled_chart(fig, 430),
            use_container_width=True
        )

    with col2:

        fig = px.scatter(
            filtered,
            x="Discount_Percent",
            y="Profit_Margin",
            color="Category",
            title="Discount vs Profit Margin",
            hover_data=["Sales", "Profit"],
            color_discrete_sequence=PALETTE
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=RED
        )

        fig.update_xaxes(
            title="Discount Percentage",
            ticksuffix="%"
        )

        fig.update_yaxes(
            title="Profit Margin",
            ticksuffix="%"
        )

        st.plotly_chart(
            styled_chart(fig, 430),
            use_container_width=True
        )

    st.markdown("### Profitability by Discount Band")

    discount_data = filtered.copy()

    discount_data["Discount_Band"] = np.select(
        [
            discount_data["Discount_Percent"] == 0,
            discount_data["Discount_Percent"] <= 10,
            discount_data["Discount_Percent"] <= 20,
            discount_data["Discount_Percent"] <= 30,
            discount_data["Discount_Percent"] <= 50
        ],
        [
            "0%",
            ">0–10%",
            ">10–20%",
            ">20–30%",
            ">30–50%"
        ],
        default=">50%"
    )

    summary = discount_data.groupby(
        "Discount_Band",
        as_index=False
    ).agg(
        Transactions=("Order_ID", "count"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    summary["Profit_Margin"] = np.where(
        summary["Sales"] != 0,
        summary["Profit"] / summary["Sales"] * 100,
        np.nan
    )

    band_order = [
        "0%", ">0–10%", ">10–20%",
        ">20–30%", ">30–50%", ">50%"
    ]

    summary["Discount_Band"] = pd.Categorical(
        summary["Discount_Band"],
        categories=band_order,
        ordered=True
    )

    summary = summary.sort_values("Discount_Band")

    fig = px.bar(
        summary,
        x="Discount_Band",
        y="Profit_Margin",
        title="Profit Margin by Discount Level",
        color_discrete_sequence=[GOLD],
        text="Profit_Margin"
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color=RED
    )

    fig.update_traces(
        texttemplate="%{y:.2f}%",
        textposition="outside"
    )

    fig.update_yaxes(
        ticksuffix="%"
    )

    st.plotly_chart(
        styled_chart(fig, 420),
        use_container_width=True
    )

    st.markdown("### Discount Correlation Analysis")

    r1 = filtered["Discount_Percent"].corr(
        filtered["Sales"]
    )

    r2 = filtered["Discount_Percent"].corr(
        filtered["Profit"]
    )

    r3 = filtered["Discount_Percent"].corr(
        filtered["Profit_Margin"]
    )

    a, b, c = st.columns(3)

    a.metric(
        "Discount vs Sales",
        "N/A" if pd.isna(r1) else f"{r1:.3f}"
    )

    b.metric(
        "Discount vs Profit",
        "N/A" if pd.isna(r2) else f"{r2:.3f}"
    )

    c.metric(
        "Discount vs Margin",
        "N/A" if pd.isna(r3) else f"{r3:.3f}"
    )

    st.dataframe(
        summary.style.format({
            "Sales": "₹{:,.2f}",
            "Profit": "₹{:,.2f}",
            "Profit_Margin": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Correlation indicates association, not causation. "
        "Discount levels may also be influenced by product, "
        "customer and regional characteristics."
    )

# =====================================================================
# 15. PAGE 6 - STRATEGIC RECOMMENDATIONS
# =====================================================================

elif page == "Strategic Recommendations":

    st.markdown(
        '<div class="section-heading">Strategic Recommendations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{filter_description}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "Management insights calculated from the selected "
        "transaction data."
    )

    regional = filtered.groupby(
        "Region",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    regional["Margin"] = np.where(
        regional["Sales"] != 0,
        regional["Profit"] / regional["Sales"] * 100,
        0
    )

    category = filtered.groupby(
        "Category",
        as_index=False
    ).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )

    # Finding 1
    st.markdown("### Priority 1 – Regional Profitability")

    if not regional.empty:

        high_sales = regional.loc[
            regional["Sales"].idxmax()
        ]

        low_margin = regional.loc[
            regional["Margin"].idxmin()
        ]

        st.markdown(
            f"""
            <div class="insight-card">
            <strong>Finding:</strong>
            {high_sales['Region']} has the highest sales,
            at {money(high_sales['Sales'])}.
            {low_margin['Region']} has the lowest regional
            profit margin, at {low_margin['Margin']:.2f}%.
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            "**Recommendation:** Review pricing, discounting, "
            "product mix and fulfilment costs in lower-margin "
            "regions before changing regional sales targets."
        )

    st.markdown("---")

    # Finding 2
    st.markdown("### Priority 2 – Product Portfolio and Discounts")

    if not category.empty:

        top_sales = category.loc[
            category["Sales"].idxmax()
        ]

        low_profit = category.loc[
            category["Profit"].idxmin()
        ]

        st.markdown(
            f"""
            <div class="insight-card">
            <strong>Finding:</strong>
            {top_sales['Category']} has the highest category
            sales at {money(top_sales['Sales'])}.
            {low_profit['Category']} has the lowest total
            category profit at {money(low_profit['Profit'])}.
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            "**Recommendation:** Review low-profit subcategories "
            "and evaluate discount levels against contribution "
            "margins. Pilot revised discount limits before "
            "implementing a broader pricing policy."
        )

    st.markdown("---")

    st.subheader("Management Evidence Summary")

    st.dataframe(
        category.style.format({
            "Sales": "₹{:,.2f}",
            "Profit": "₹{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "These are preliminary management proposals based on "
        "descriptive analysis. Validate costs, customer behaviour "
        "and operational constraints before implementation. "
        "Results change when filters change."
    )

# =====================================================================
# 16. DATA EXPLORER - AVAILABLE ON EVERY PAGE
# =====================================================================

with st.expander("📋 View filtered transaction data"):

    columns = [
        "Order_ID",
        "Order_Date",
        "Region",
        "Category",
        "Subcategory",
        "Customer_Segment",
        "Quantity",
        "Sales",
        "Profit",
        "Profit_Margin",
        "Discount_Percent"
    ]

    columns = [
        col for col in columns
        if col in filtered.columns
    ]

    st.dataframe(
        filtered[columns],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Download filtered transactions",
        data=filtered[columns].to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="RetailIQ_Filtered_Data.csv",
        mime="text/csv"
    )

# =====================================================================
# 17. FOOTER
# =====================================================================

st.markdown("""
<div class="footer">

<strong>RetailIQ | Retail Business Intelligence Dashboard</strong>

<br><br>

Data Source: BITS Retail integrated transaction dataset
and master data prepared during Task 2.

<br>

Prepared for BITS Pilani Digital –
Data Visualization and Storytelling.

<br>

Profit Margin = Total Profit / Total Net Sales × 100.

<br>

Analysis is descriptive and does not establish causation.

</div>
""", unsafe_allow_html=True)

# =====================================================================
# END OF RETAILIQ APP
# =====================================================================
