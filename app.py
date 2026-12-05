"""
Retail Sales & Profitability Insights
BITS Pilani Digital | Data Visualization & Storytelling

Interactive dashboard for the cleaned 2024–2026 retail dataset.
Run locally with: streamlit run app.py

Pages:
1. Executive Overview
2. Sales & Seasonality
3. Regional Sales & Profitability
4. Product Portfolio
5. Discount Strategy & Profitability
6. Business Insights & Strategic Recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from io import BytesIO

# ============================================================
# RETAIL SALES & PROFITABILITY INSIGHTS | BITS PILANI DIGITAL ASSIGNMENT
# Assignment: Data Visualization & Storytelling
# Data source: BITS_Retail_Cleaned_Integrated.csv
# ============================================================

st.set_page_config(
    page_title="RetailScope | Retail Performance Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------- THEME -----------------------------

# Burgundy & Champagne: refined, premium and presentation-ready.
INK = "#321526"
INK_DARK = "#581C35"
BURGUNDY = "#581C35"
WINE = "#8B2942"
CHAMPAGNE = "#D6B77A"
GOLD = CHAMPAGNE
BLUE = "#8B2942"       # burgundy for sales
GREEN = "#25836D"      # green for profit
RED = "#C96B62"        # coral red for losses
PURPLE = "#9B7A9E"     # muted mauve for secondary series
PALETTE = [BLUE, GREEN, CHAMPAGNE, PURPLE, RED, "#B89A9A"]

PROFIT_SCALE = [
    [0.0, "#C96B62"],
    [0.5, "#FAF7F2"],
    [1.0, "#25836D"]
]
SEQUENTIAL_SCALE = [
    [0.0, "#FAF7F2"],
    [0.5, "#DCC9B5"],
    [1.0, "#8B2942"]
]

st.markdown(
    """
    <style>
    :root {
        --page-bg: #FAF7F2;
        --surface: #FFFFFF;
        --ink: #321526;
        --muted: #887783;
        --line: #E9E0D9;
        --accent: #D6B77A;
    }
    .stApp, [data-testid="stAppViewContainer"] {
        background: #FAF7F2;
        color: #321526;
    }
    .main .block-container {
        width: 100%; max-width: 1680px;
        padding: 1.5rem 2.2rem 3.3rem 2.2rem;
        overflow: visible;
    }
    [data-testid="stSidebar"] {
        background: #581C35;
        border-right: 1px solid #713049;
    }
    [data-testid="stSidebar"] > div:first-child {
        background: #581C35; height: 100vh;
        overflow-y: auto !important; overflow-x: hidden !important;
        scrollbar-width: thin; scrollbar-color: #D6B77A #4A1B2D;
    }
    [data-testid="stSidebar"] * { color: #FFFDFC; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #321526; }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] {
        background: rgba(255,255,255,0.055);
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 12px; padding: 9px;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label { color: #EADDE1; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 9px; padding: 6px 8px; margin: 2px 0;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(198,164,106,0.15);
    }
    html, body, [data-testid="stAppViewContainer"] {
        scrollbar-width: thin; scrollbar-color: #C6B08C #E9E0D9;
        scroll-behavior: smooth;
    }
    ::-webkit-scrollbar { width: 13px; height: 13px; }
    ::-webkit-scrollbar-track { background: #E9E0D9; border-radius: 10px; }
    ::-webkit-scrollbar-thumb {
        background: #C6B08C; border: 3px solid #E9E0D9;
        border-radius: 10px; min-height: 38px;
    }
    ::-webkit-scrollbar-thumb:hover { background: #D6B77A; }
    [data-testid="stSidebar"] ::-webkit-scrollbar-track { background: #4A1B2D; }
    [data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
        background: #D6B77A; border: 3px solid #4A1B2D; border-radius: 10px;
    }
    h1, h2, h3, h4 { color: #321526; letter-spacing: -0.025em; }
    h1 { font-weight: 780 !important; }
    h2, h3 { font-weight: 700 !important; }
    p, li { color: #594653; line-height: 1.6; }
    [data-testid="stCaptionContainer"] { color: #887783; font-size: 0.88rem; }
    [data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #E9E0D9;
        border-top: 4px solid #D6B77A; border-radius: 15px;
        padding: 17px 19px; box-shadow: 0 7px 22px rgba(32,35,41,0.055);
        min-height: 112px;
    }
    [data-testid="stMetricLabel"] { color: #887783; font-weight: 650; }
    [data-testid="stMetricValue"] { color: #321526; font-weight: 780; }
    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF; border: 1px solid #E9E0D9;
        border-radius: 15px; padding: 10px;
        box-shadow: 0 6px 20px rgba(32,35,41,0.045); max-width: 100%;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid #E9E0D9; border-radius: 12px;
        max-width: 100%; background: #FFFFFF;
    }
    hr { border-color: #E9E0D9; margin: 1.45rem 0; }
    button[kind="secondary"], .stDownloadButton button {
        border-radius: 10px; border: 1px solid #D8D1C4;
    }
    .stButton button[kind="primary"] {
        background: #8B2942; border-color: #8B2942;
    }
    [data-testid="stHorizontalBlock"], [data-testid="column"] { min-width: 0; }
    [data-testid="stAlert"] { border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True
)

# -------------------------- DATA LOADING --------------------------

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Region", "Quantity",
    "Product_Name", "Category", "Subcategory",
    "Customer_Segment", "Gross_Sales", "Discount_Amount",
    "Sales", "Product_Cost", "Total_Cost", "Profit",
    "Profit_Margin", "Discount_Percent", "Year", "Month",
    "Month_Name", "Quarter", "Year_Month", "Loss_Making"
]

@st.cache_data(show_spinner=False)
def load_csv_bytes(file_bytes):
    return pd.read_csv(BytesIO(file_bytes))

@st.cache_data(show_spinner=False)
def load_local_csv(file_path, modified_time):
    return pd.read_csv(file_path)

def prepare_data(raw):
    data = raw.copy()
    data.columns = data.columns.astype(str).str.strip()

    missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]
    if missing:
        raise ValueError(
            "The uploaded file is not the expected Task 2 integrated dataset. "
            "Missing columns: " + ", ".join(missing)
        )

    numeric_columns = [
        "Quantity", "Gross_Sales", "Discount_Amount", "Sales",
        "Product_Cost", "Total_Cost", "Profit", "Profit_Margin",
        "Discount_Percent", "Year", "Month", "Quarter",
        "Unit_Price", "Unit_Cost", "Shipping_Cost", "Discount_Pct"
    ]
    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    data["Order_Date"] = pd.to_datetime(data["Order_Date"], errors="coerce")
    if data["Order_Date"].isna().any():
        raise ValueError("Order_Date contains values that could not be parsed.")

    required_numeric = ["Quantity", "Sales", "Profit", "Total_Cost"]
    if data[required_numeric].isna().any().any():
        raise ValueError(
            "Required financial fields contain missing or non-numeric values. "
            "Please use the cleaned Task 2 dataset."
        )

    # Use the Task 2 prepared time fields, checking them against Order_Date.
    data["Year"] = data["Year"].astype(int)
    data["Month"] = data["Month"].astype(int)
    data["Quarter"] = data["Quarter"].astype(int)

    # Derive aggregate-safe measures from transaction-level values.
    data["Loss_Making"] = data["Profit"] < 0
    data["Discount_Band"] = pd.cut(
        data["Discount_Percent"],
        bins=[-0.001, 10, 20, 30, 40, np.inf],
        labels=["0–10%", ">10–20%", ">20–30%", ">30–40%", ">40%"],
        include_lowest=True,
        right=True
    )

    # Stable calendar labels for monthly and quarterly visuals.
    data["Month_Label"] = data["Month"].map({
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
        5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
        9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    })

    # Recompute row-level margin from the supplied net sales and profit,
    # avoiding reliance on a potentially differently formatted field.
    data["Profit_Margin_Calc"] = np.where(
        data["Sales"].ne(0),
        data["Profit"] / data["Sales"] * 100,
        np.nan
    )

    return data

# Prefer the uploaded file, otherwise read a CSV stored beside app.py.
st.sidebar.markdown(
    f"""
    <div style="padding:12px 0 10px 0;">
      <div style="font-size:11px;letter-spacing:2px;font-weight:800;color:#D6B77A;">
        BITS DIGITAL · 2026
      </div>
      <h1 style="color:#FFF9F5;font-size:27px;margin:5px 0 2px 0;">RetailScope</h1>
      <p style="color:#DCE9E2;font-size:13px;margin:0;">Performance &amp; Decision Analytics</p>
      <p style="color:#DCE9E2;font-size:11px;margin:5px 0 0 0;">Developed by Vedant Hinde</p>
      <div style="height:3px;background:linear-gradient(90deg,#D6B77A,#25836D,#8B2942);
      border-radius:5px;margin-top:16px;"></div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.subheader("Data Source")
uploaded = st.sidebar.file_uploader(
    "Upload cleaned Task 2 CSV",
    type=["csv"],
    help="Upload BITS_Retail_Cleaned_Integrated.csv. Alternatively, commit it beside app.py in GitHub."
)

default_path = Path(__file__).parent / "BITS_Retail_Cleaned_Integrated.csv"
alternate_path = Path(__file__).parent / "dashboard_data.csv"

try:
    if uploaded is not None:
        raw_data = load_csv_bytes(uploaded.getvalue())
        source_name = uploaded.name
    elif default_path.exists():
        raw_data = load_local_csv(str(default_path), default_path.stat().st_mtime)
        source_name = default_path.name
    elif alternate_path.exists():
        raw_data = load_local_csv(str(alternate_path), alternate_path.stat().st_mtime)
        source_name = alternate_path.name
    else:
        st.title("Retail Sales & Profitability Insights")
        st.info(
            "Upload your cleaned integrated Task 2 CSV in the sidebar, "
            "or add BITS_Retail_Cleaned_Integrated.csv to the same GitHub "
            "repository as app.py."
        )
        st.stop()

    df = prepare_data(raw_data)

except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

# -------------------------- HELPERS -----------------------------

def money(value):
    value = float(value or 0)
    if abs(value) >= 10_000_000:
        return f"₹{value / 10_000_000:,.2f} Cr"
    if abs(value) >= 100_000:
        return f"₹{value / 100_000:,.2f} L"
    return f"₹{value:,.2f}"

def pct(value):
    return f"{value:.2f}%" if pd.notna(value) else "N/A"

def chart_style(fig, height=365):
    """Apply the Burgundy & Champagne visual system to every chart."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(family="Aptos, Arial, sans-serif", size=12, color="#594653"),
        title=dict(
            x=0.035, y=0.985, xanchor="left", yanchor="top",
            font=dict(size=16, color="#321526")
        ),
        margin=dict(l=82, r=58, t=96, b=78),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.035, x=0.025,
            title_text="", bgcolor="rgba(250,247,242,0.96)",
            borderwidth=0, font=dict(size=11, color="#887783"),
            itemwidth=75
        ),
        colorway=PALETTE,
        hoverlabel=dict(
            bgcolor="#321526", bordercolor="#D6B77A",
            font=dict(color="#FFFFFF", size=12)
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        bargap=0.32,
        hovermode="closest",
        uniformtext_minsize=9,
        uniformtext_mode="hide"
    )
    fig.update_xaxes(
        showgrid=False, zeroline=False, automargin=True,
        linecolor="#E9E0D9", tickfont=dict(color="#887783", size=10),
        title_font=dict(color="#594653", size=11),
        ticklabeloverflow="allow"
    )
    fig.update_yaxes(
        gridcolor="#EEEAE2", gridwidth=1, zeroline=False, automargin=True,
        tickfont=dict(color="#887783", size=10),
        title_font=dict(color="#594653", size=11),
        ticklabeloverflow="allow"
    )
    fig.update_layout(legend_title_text="")
    return fig


def show_kpis(data):
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    margin = profit / sales * 100 if sales else 0
    orders = data["Order_ID"].nunique()
    quantity = data["Quantity"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Net Sales", money(sales))
    c2.metric("Total Profit", money(profit))
    c3.metric("Profit Margin", pct(margin))
    c4.metric("Orders", f"{orders:,}")
    c5.metric("Units Sold", f"{quantity:,.0f}")


def display_table(frame, **kwargs):
    """Render tables with two decimal places for measured numeric values."""
    view = frame.copy()
    integer_like = {"Year", "Month", "Quarter", "Orders", "Quantity",
                    "Units", "Order_Count", "Transactions"}
    formatters = {}
    for column in view.select_dtypes(include=["number"]).columns:
        if column in integer_like:
            formatters[column] = "{:,.0f}"
        else:
            formatters[column] = "{:,.2f}"
    return st.dataframe(
        view.style.format(formatters, na_rep="—"),
        use_container_width=True, hide_index=True, **kwargs
    )

def download_csv(data, filename):
    st.download_button(
        "Download CSV",
        data=data.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv"
    )

def safe_group(data, group_col):
    result = (
        data.groupby(group_col, dropna=False, as_index=False)
        .agg(
            Net_Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
            Orders=("Order_ID", "nunique")
        )
    )
    result["Profit_Margin"] = np.where(
        result["Net_Sales"] != 0,
        result["Profit"] / result["Net_Sales"] * 100,
        np.nan
    )
    return result

# -------------------------- SIDEBAR FILTERS -------------------------

st.sidebar.subheader("Navigation")
pages = [
    "Performance Pulse",
    "Growth & Seasonality",
    "Regional Scorecard",
    "Portfolio Mix",
    "Promotion Economics",
    "Decisions & Action Plan"
]
page = st.sidebar.radio("Choose a section", pages, label_visibility="collapsed")

st.sidebar.divider()
st.sidebar.subheader("Global Filters")

# Dropdown filters mirror the reference dashboard.
years = sorted(df["Year"].dropna().unique().tolist())
regions = sorted(df["Region"].dropna().astype(str).unique().tolist())
categories = sorted(df["Category"].dropna().astype(str).unique().tolist())
segments = sorted(df["Customer_Segment"].dropna().astype(str).unique().tolist())

FILTER_DEFAULT = "All"

def reset_global_filters():
    """Reset every global filter to All before Streamlit reruns the app."""
    st.session_state["filter_year"] = FILTER_DEFAULT
    st.session_state["filter_region"] = FILTER_DEFAULT
    st.session_state["filter_category"] = FILTER_DEFAULT
    st.session_state["filter_segment"] = FILTER_DEFAULT

st.sidebar.button(
    "↺  Reset All Filters",
    key="reset_all_filters",
    on_click=reset_global_filters,
    use_container_width=True
)

selected_year = st.sidebar.selectbox(
    "Year",
    options=["All"] + years,
    key="filter_year"
)
selected_region = st.sidebar.selectbox(
    "Region",
    options=["All"] + regions,
    key="filter_region"
)
selected_category = st.sidebar.selectbox(
    "Product Category",
    options=["All"] + categories,
    key="filter_category"
)
selected_segment = st.sidebar.selectbox(
    "Customer Segment",
    options=["All"] + segments,
    key="filter_segment"
)

# Apply only the filters selected by the user; All retains every value.
filtered = df.copy()
if selected_year != "All":
    filtered = filtered[filtered["Year"] == int(selected_year)]
if selected_region != "All":
    filtered = filtered[filtered["Region"].astype(str) == str(selected_region)]
if selected_category != "All":
    filtered = filtered[filtered["Category"].astype(str) == str(selected_category)]
if selected_segment != "All":
    filtered = filtered[filtered["Customer_Segment"].astype(str) == str(selected_segment)]

st.sidebar.divider()
st.sidebar.caption(f"Showing {len(filtered):,} of {len(df):,} transactions")
st.sidebar.caption("BITS Pilani Digital | Assignment 1")

# ----------------------------- HEADER -----------------------------

st.markdown(
    """
    <div style="background:linear-gradient(118deg,#581C35 0%,#713049 58%,#8B2942 100%);
      padding:30px 34px 27px 34px;border-radius:18px;border:1px solid rgba(255,255,255,0.16);
      box-shadow:0 12px 30px rgba(24,59,53,0.13);color:#FFF9F5;margin-bottom:20px;
      position:relative;overflow:hidden;">
      <div style="font-size:11px;color:#F0DDB8;font-weight:800;letter-spacing:2.3px;">
        DATA VISUALIZATION &amp; STORYTELLING · RETAIL PERFORMANCE
      </div>
      <div style="display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;">
        <div>
          <h1 style="color:#FFF9F5;font-size:39px;line-height:1.12;margin:10px 0 7px 0;">RetailScope</h1>
          <div style="color:#FFF9F5;font-size:18px;font-weight:550;">From retail performance to better business decisions</div>
          <p style="color:#E7F0EA;margin:10px 0 0 0;">An interactive review of sales, profitability, product mix and promotional effectiveness</p>
        </div>
        <div style="background:rgba(255,249,245,0.11);border:1px solid rgba(255,249,245,0.25);
          border-radius:13px;padding:13px 17px;min-width:160px;">
          <div style="font-size:10px;color:#F0DDB8;letter-spacing:1.5px;font-weight:800;">ANALYSIS WINDOW</div>
          <div style="font-size:23px;font-weight:750;color:#FFF9F5;margin-top:4px;">2024 — 2026</div>
          <div style="font-size:11px;color:#E7F0EA;">Retail transaction dataset</div>
        </div>
      </div>
      <div style="height:4px;background:linear-gradient(90deg,#D6B77A 0%,#C7A6A0 52%,#25836D 100%);
        border-radius:5px;margin-top:22px;"></div>
    </div>
    """,
    unsafe_allow_html=True
)

active_filter_labels = []
if selected_year != "All":
    active_filter_labels.append(f"Year: {selected_year}")
if selected_region != "All":
    active_filter_labels.append(f"Region: {selected_region}")
if selected_category != "All":
    active_filter_labels.append(f"Category: {selected_category}")
if selected_segment != "All":
    active_filter_labels.append(f"Segment: {selected_segment}")
active_filter_text = " | ".join(active_filter_labels) if active_filter_labels else "All transactions"

st.caption(
    f"Active filters: {active_filter_text} | "
    f"{len(filtered):,} of {len(df):,} transactions | Data source: {source_name}"
)

with st.expander("How to read this dashboard", expanded=False):
    st.markdown(
        """
        - **Net Sales** represents sales after discounts, as recorded in the integrated dataset.
        - **Profit** and **Profit Margin** show the profitability outcome using the supplied cost fields.
        - **Regional and product comparisons** help identify where revenue is generated and where margins differ.
        - **Discount analysis** describes observed relationships; it does not prove that discounts caused a profit change.
        - Use the global filters in the sidebar to keep comparisons consistent across all six sections.
        """
    )

if filtered.empty:
    st.warning("No records match the selected filters. Select at least one value in each filter.")
    st.stop()

# ============================================================
# PAGE 1 - EXECUTIVE OVERVIEW
# ============================================================

if page == "Performance Pulse":
    st.title("Performance Pulse")
    st.caption("A decision-focused snapshot of revenue, profitability, regional performance and product contribution.")
    show_kpis(filtered)

    annual = (
        filtered.groupby("Year", as_index=False)
        .agg(Net_Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Year")
    )
    monthly = (
        filtered.assign(Month_Start=filtered["Order_Date"].dt.to_period("M").dt.to_timestamp())
        .groupby("Month_Start", as_index=False)
        .agg(Net_Sales=("Sales", "sum"))
        .sort_values("Month_Start")
    )
    regional = safe_group(filtered, "Region").sort_values("Net_Sales", ascending=False)
    category = safe_group(filtered, "Category").sort_values("Net_Sales", ascending=False)

    st.header("Business Performance at a Glance")
    left, right = st.columns(2, gap="large")
    with left:
        fig = px.bar(
            annual, x="Year", y=["Net_Sales", "Profit"], barmode="group",
            color_discrete_sequence=[BLUE, GREEN],
            labels={"value": "Amount (₹)", "variable": "Measure"},
            title="Annual Sales and Profit"
        )
        fig.update_yaxes(title="Amount (₹)", tickformat=",.2f")
        st.plotly_chart(chart_style(fig, 365), use_container_width=True)
    with right:
        fig = px.line(
            monthly, x="Month_Start", y="Net_Sales", markers=True,
            color_discrete_sequence=[BLUE], title="Monthly Net Sales Trend"
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=6))
        fig.update_yaxes(title="Net Sales (₹)", tickformat=",.2f")
        fig.update_xaxes(title="Month", tickformat="%b<br>%Y", dtick="M6")
        st.plotly_chart(chart_style(fig, 365), use_container_width=True)

    left, right = st.columns(2, gap="large")
    with left:
        fig = px.bar(
            regional.sort_values("Net_Sales"), x="Net_Sales", y="Region",
            orientation="h", color_discrete_sequence=[BLUE], text="Net_Sales",
            title="Regional Financial Performance"
        )
        fig.update_traces(texttemplate="₹%{text:,.2f}", textposition="inside",
                          insidetextanchor="end", cliponaxis=True)
        fig.update_xaxes(title="Net Sales (₹)", tickformat=",.2f")
        st.plotly_chart(chart_style(fig, 350), use_container_width=True)
    with right:
        # Plot in ₹ millions so every category is readable on the same scale.
        # Two-decimal labels retain precision and remain visible for small categories.
        category_plot = category.sort_values("Net_Sales", ascending=True).copy()
        category_plot["Net_Sales_M"] = category_plot["Net_Sales"] / 1_000_000
        category_plot["Sales_Label"] = category_plot["Net_Sales_M"].map(
            lambda value: f"₹{value:,.2f}M"
        )
        category_colors = {
            "Technology": "#581C35",
            "Furniture": "#D6B77A",
            "Office Supplies": "#25836D"
        }
        fig = px.bar(
            category_plot, x="Net_Sales_M", y="Category",
            orientation="h", color="Category",
            color_discrete_map=category_colors,
            text="Sales_Label", title="Product Category Sales Contribution"
        )
        max_sales_m = float(category_plot["Net_Sales_M"].max()) if not category_plot.empty else 1
        fig.update_traces(
            texttemplate="%{text}", textposition="outside",
            cliponaxis=False, showlegend=False,
            textfont=dict(size=12, color=INK)
        )
        fig.update_xaxes(
            title="Net Sales (₹ millions)",
            tickformat=",.2f", ticksuffix="M",
            range=[0, max_sales_m * 1.22],
            showgrid=True, gridcolor="#EFE7DF", zeroline=False
        )
        fig.update_yaxes(title="Product category", automargin=True)
        fig.update_layout(
            margin=dict(l=20, r=55, t=78, b=62),
            bargap=0.38
        )
        st.plotly_chart(chart_style(fig, 350), use_container_width=True)

    st.header("Management Insights")
    loss_count = int(filtered["Loss_Making"].sum())
    loss_rate = loss_count / len(filtered) * 100 if len(filtered) else 0
    top_region = regional.iloc[0] if not regional.empty else None
    top_category = category.iloc[0] if not category.empty else None
    sales_total = filtered["Sales"].sum()
    region_message = (
        f"{top_region['Region']} leads regional revenue with {money(top_region['Net_Sales'])} in net sales."
        if top_region is not None else "Regional revenue is unavailable."
    )
    category_share = (
        top_category["Net_Sales"] / sales_total * 100
        if top_category is not None and sales_total else 0
    )
    category_message = (
        f"{top_category['Category']} contributes {category_share:.1f}% of selected net sales."
        if top_category is not None else "Category contribution is unavailable."
    )
    insight_cards = [
        ("Revenue leadership", region_message),
        ("Product concentration", category_message),
        ("Financial risk", f"{loss_rate:.2f}% of selected transactions are loss-making.")
    ]
    for col, (heading, message) in zip(st.columns(3, gap="medium"), insight_cards):
        with col:
            st.markdown(
                f"""<div style="background:#EEF3EE;border-left:4px solid #8B2942;
                border-radius:10px;padding:16px 17px;min-height:112px;">
                <div style="font-size:12px;font-weight:700;color:#8B2942;">{heading}</div>
                <div style="font-size:13px;color:#594653;margin-top:9px;line-height:1.55;">{message}</div>
                </div>""",
                unsafe_allow_html=True
            )

    st.divider()
    st.subheader("Financial Summary")
    sales = filtered["Sales"].sum()
    profit = filtered["Profit"].sum()
    financial = pd.DataFrame({
        "Measure": ["Gross Sales", "Discount Amount", "Net Sales", "Product Cost",
                    "Shipping Cost", "Total Cost", "Profit", "Profit Margin"],
        "Value": [money(filtered["Gross_Sales"].sum()),
                  money(filtered["Discount_Amount"].sum()), money(sales),
                  money(filtered["Product_Cost"].sum()),
                  money(filtered["Shipping_Cost"].sum()),
                  money(filtered["Total_Cost"].sum()), money(profit),
                  pct(profit / sales * 100 if sales else np.nan)]
    })
    display_table(financial)

# ============================================================
# PAGE 2 - SALES & SEASONALITY
# ============================================================

elif page == "Growth & Seasonality":
    st.title("Growth & Seasonality")
    st.caption("How have sales evolved from 2024 to 2026, and which months show stronger or weaker demand?")
    show_kpis(filtered)

    annual = (
        filtered.groupby("Year", as_index=False)
        .agg(Net_Sales=("Sales", "sum"), Profit=("Profit", "sum"),
             Orders=("Order_ID", "nunique"))
        .sort_values("Year")
    )
    annual["Profit_Margin"] = np.where(
        annual["Net_Sales"].ne(0),
        annual["Profit"] / annual["Net_Sales"] * 100, np.nan
    )
    annual["YoY_Growth_Pct"] = annual["Net_Sales"].pct_change() * 100

    st.header("How have sales and profitability changed year over year?")
    left, right = st.columns(2, gap="large")
    with left:
        fig = px.bar(
            annual, x="Year", y=["Net_Sales", "Profit"], barmode="group",
            color_discrete_sequence=[BLUE, GREEN],
            labels={"value": "Amount (₹)", "variable": "Measure"},
            title="Annual Financial Performance"
        )
        fig.update_yaxes(title="Amount (₹)", tickformat=",.2f")
        st.plotly_chart(chart_style(fig, 365), use_container_width=True)
    with right:
        fig = px.line(
            annual, x="Year", y="Profit_Margin", markers=True,
            color_discrete_sequence=[GREEN], title="Annual Profit Margin"
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=9))
        fig.update_yaxes(title="Profit Margin (%)", ticksuffix="%")
        st.plotly_chart(chart_style(fig, 355), use_container_width=True)

    st.header("How do sales move across the months?")
    monthly = (
        filtered.assign(Month_Start=filtered["Order_Date"].dt.to_period("M").dt.to_timestamp())
        .groupby("Month_Start", as_index=False)
        .agg(Net_Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Month_Start")
    )
    fig = px.line(
        monthly, x="Month_Start", y="Net_Sales", markers=True,
        color_discrete_sequence=[BLUE], title="Monthly Net Sales Trend"
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    fig.update_yaxes(title="Net Sales (₹)", tickprefix="₹", tickformat=",.2f")
    fig.update_xaxes(title="Month", tickformat="%b<br>%Y", dtick="M3")
    st.plotly_chart(chart_style(fig, 410), use_container_width=True)

    st.header("Which months show recurring seasonal patterns?")
    heat = filtered.pivot_table(
        index="Year", columns="Month", values="Sales",
        aggfunc="sum", fill_value=0
    ).reindex(columns=list(range(1, 13)), fill_value=0)
    heat.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig = px.imshow(
        heat / 100000, text_auto=".1f", aspect="auto",
        color_continuous_scale=SEQUENTIAL_SCALE,
        labels={"x": "Month", "y": "Year", "color": "Sales (₹ Lakh)"},
        title="Monthly Sales Seasonality"
    )
    fig.update_layout(
        coloraxis_colorbar=dict(title="Sales<br>(₹ Lakh)", thickness=14),
        showlegend=False, margin=dict(l=65, r=55, t=72, b=55)
    )
    st.plotly_chart(chart_style(fig, 330), use_container_width=True)

    st.subheader("Supporting Annual Readings")
    annual_display = annual.copy()
    annual_display["Net_Sales"] = annual_display["Net_Sales"] / 100000
    annual_display["Profit"] = annual_display["Profit"] / 100000
    annual_display = annual_display.rename(columns={
        "Net_Sales": "Sales (₹ Lakh)", "Profit": "Profit (₹ Lakh)",
        "Profit_Margin": "Margin (%)", "YoY_Growth_Pct": "YoY Growth (%)"
    })
    display_table(annual_display.round(2))
    download_csv(annual_display, "Retail_Annual_Sales_Readings.csv")
    st.info(
        "Seasonality is descriptive. The dataset covers three calendar years, "
        "so recurring patterns should be treated as indicative rather than conclusive."
    )

# ============================================================
# PAGE 3 - REGIONAL ANALYSIS
# ============================================================

elif page == "Regional Scorecard":
    st.title("Regional Scorecard")
    st.caption("Which regions generate revenue, and which convert that revenue into profit most efficiently?")
    show_kpis(filtered)

    regional = safe_group(filtered, "Region").sort_values("Net_Sales", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(
            regional, x="Region", y="Net_Sales",
            color_discrete_sequence=[BLUE], title="Net Sales by Region"
        )
        fig.update_yaxes(title="Net Sales (₹)", tickformat=",.2f")
        st.plotly_chart(chart_style(fig), use_container_width=True)
    with col2:
        fig = px.bar(
            regional.sort_values("Profit", ascending=False),
            x="Region", y="Profit",
            color_discrete_sequence=[GREEN], title="Profit by Region"
        )
        fig.update_yaxes(title="Profit (₹)", tickformat=",.2f")
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Profit Margin by Region")
    fig = px.bar(
        regional.sort_values("Profit_Margin"),
        x="Profit_Margin", y="Region", orientation="h",
        text="Profit_Margin", color="Profit_Margin",
        color_continuous_scale=PROFIT_SCALE,
        title="Regional Profit Margin (%)"
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="inside",
                      insidetextanchor="middle", cliponaxis=True)
    st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Regional Sales vs Profit")
    fig = px.scatter(
        regional, x="Net_Sales", y="Profit", size="Quantity",
        color="Region", hover_name="Region",
        title="Regional Sales and Profit Relationship"
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Regional Performance Table")
    display_table(regional)
    download_csv(regional, "Retail_Regional_Performance.csv")

# ============================================================
# PAGE 4 - PRODUCT PORTFOLIO
# ============================================================

elif page == "Portfolio Mix":
    st.title("Portfolio Mix")
    st.caption("Which product groups contribute most to revenue and profit, and where are the portfolio gaps?")
    show_kpis(filtered)

    category = safe_group(filtered, "Category").sort_values("Net_Sales", ascending=False)
    st.header("Category Performance")

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(
            category, x="Category", y="Net_Sales",
            color_discrete_sequence=[BLUE], title="Net Sales by Category"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)
    with col2:
        fig = px.bar(
            category, x="Category", y="Profit",
            color_discrete_sequence=[GREEN], title="Profit by Category"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Category Profit Margin")
    fig = px.bar(
        category, x="Category", y="Profit_Margin",
        color="Profit_Margin", color_continuous_scale=PROFIT_SCALE,
        title="Profit Margin by Category (%)"
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Subcategory Profitability")
    subcategory = safe_group(filtered, "Subcategory").sort_values("Profit")
    fig = px.bar(
        subcategory, x="Profit", y="Subcategory", orientation="h",
        color="Profit", color_continuous_scale=PROFIT_SCALE,
        title="Profit by Product Subcategory"
    )
    fig.update_xaxes(title="Profit (₹)", tickformat=",.2f")
    fig.update_layout(margin=dict(l=105, r=48, t=82, b=65))
    st.plotly_chart(chart_style(fig, 410), use_container_width=True)

    st.subheader("Product Category and Subcategory Tables")
    tab1, tab2 = st.tabs(["Category", "Subcategory"])
    with tab1:
        display_table(category)
        download_csv(category, "Retail_Category_Performance.csv")
    with tab2:
        display_table(subcategory)
        download_csv(subcategory, "Retail_Subcategory_Performance.csv")

    st.divider()
    st.subheader("Customer Segment Contribution")
    segment = safe_group(filtered, "Customer_Segment")
    fig = px.bar(
        segment, x="Customer_Segment", y="Net_Sales",
        color="Profit_Margin", color_continuous_scale=PROFIT_SCALE,
        title="Net Sales by Customer Segment"
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

# ============================================================
# PAGE 5 - DISCOUNT STRATEGY
# ============================================================

elif page == "Promotion Economics":
    st.title("Promotion Economics")
    st.caption("Do higher discounts correspond with lower margins or a greater share of loss-making transactions?")
    show_kpis(filtered)

    discount = (
        filtered.groupby("Discount_Band", observed=False, as_index=False)
        .agg(
            Transactions=("Order_ID", "nunique"),
            Net_Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Loss_Transactions=("Loss_Making", "sum"),
            Average_Discount=("Discount_Percent", "mean")
        )
    )
    discount["Profit_Margin"] = np.where(
        discount["Net_Sales"].ne(0),
        discount["Profit"] / discount["Net_Sales"] * 100,
        np.nan
    )
    discount = discount.dropna(subset=["Discount_Band"])

    st.header("Sales and Profit by Discount Band")
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(
            discount, x="Discount_Band", y="Net_Sales",
            color_discrete_sequence=[BLUE], title="Net Sales by Discount Band"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)
    with col2:
        fig = px.bar(
            discount, x="Discount_Band", y="Profit",
            color_discrete_sequence=[GREEN], title="Profit by Discount Band"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Profit Margin by Discount Band")
    fig = px.bar(
        discount, x="Discount_Band", y="Profit_Margin",
        text="Profit_Margin", color="Profit_Margin",
        color_continuous_scale=PROFIT_SCALE,
        title="Profit Margin by Discount Band (%)"
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    st.plotly_chart(chart_style(fig), use_container_width=True)

    st.divider()
    st.header("Discount vs Transaction Profit")
    fig = px.scatter(
        filtered, x="Discount_Percent", y="Profit",
        color="Category", hover_data=["Order_ID", "Sales", "Quantity"],
        title="Transaction-Level Discount vs Profit"
    )
    fig.add_hline(
        y=0, line_dash="dash", line_color=RED,
        annotation_text="Zero-profit reference"
    )
    fig.update_xaxes(title="Discount (%)")
    fig.update_yaxes(title="Transaction Profit (INR)")
    st.plotly_chart(chart_style(fig, height=440), use_container_width=True)

    st.subheader("Loss-Making Transactions by Discount Band")
    loss = (
        filtered.groupby("Discount_Band", observed=False, as_index=False)
        .agg(
            Loss_Transactions=("Loss_Making", "sum"),
            Total_Transactions=("Order_ID", "nunique")
        )
    )
    loss = loss[loss["Total_Transactions"] > 0].copy()
    loss["Loss_Percentage"] = (
        loss["Loss_Transactions"] / loss["Total_Transactions"] * 100
    )
    fig = px.bar(
        loss, x="Discount_Band", y="Loss_Percentage",
        text="Loss_Percentage", color_discrete_sequence=[RED],
        title="Share of Loss-Making Transactions by Discount Band (%)"
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    st.plotly_chart(chart_style(fig), use_container_width=True)

    st.subheader("Discount Analysis Table")
    display_table(discount)
    download_csv(discount, "Retail_Discount_Analysis.csv")

    st.info(
        "These visuals show associations in the observed transactions. "
        "They do not prove that discounts alone caused a change in sales or profit."
    )

# ============================================================
# PAGE 6 - STORYTELLING & RECOMMENDATIONS
# ============================================================

elif page == "Decisions & Action Plan":
    st.title("Decisions & Action Plan")
    st.caption("What should management prioritise based on the strongest evidence in the selected data?")
    show_kpis(filtered)

    st.header("Evidence-Based Business Insights")
    insights = []

    # Insight 1: annual sales movement
    annual = (
        filtered.groupby("Year", as_index=False)
        .agg(Net_Sales=("Sales", "sum"))
        .sort_values("Year")
    )
    if len(annual) >= 2:
        first = annual.iloc[0]
        last = annual.iloc[-1]
        if first["Net_Sales"] != 0:
            growth = (last["Net_Sales"] / first["Net_Sales"] - 1) * 100
            movement = "increased" if growth > 0 else "decreased" if growth < 0 else "was unchanged"
            insights.append((
                "Sales trend",
                f"Net sales {movement} by {abs(growth):.2f}% from "
                f"{int(first['Year'])} to {int(last['Year'])}.",
                "This indicates a change in overall sales performance. "
                "Management should review demand, product mix and pricing "
                "alongside the annual totals."
            ))

    # Insight 2: region sales and margin comparison
    regional = safe_group(filtered, "Region")
    if not regional.empty:
        top_sales = regional.loc[regional["Net_Sales"].idxmax()]
        valid_margin = regional.dropna(subset=["Profit_Margin"])
        if not valid_margin.empty:
            top_margin = valid_margin.loc[valid_margin["Profit_Margin"].idxmax()]
            low_margin = valid_margin.loc[valid_margin["Profit_Margin"].idxmin()]
            insights.append((
                "Regional performance",
                f"{top_sales['Region']} generated the highest net sales "
                f"({money(top_sales['Net_Sales'])}). The highest margin was "
                f"{top_margin['Region']} ({top_margin['Profit_Margin']:.2f}%), "
                f"while the lowest was {low_margin['Region']} "
                f"({low_margin['Profit_Margin']:.2f}%).",
                "The region with the highest sales need not have the highest "
                "profit margin. Management should compare regional costs, "
                "discounts and product mix."
            ))

    # Insight 3: category mix
    category = safe_group(filtered, "Category")
    if not category.empty:
        top_cat_sales = category.loc[category["Net_Sales"].idxmax()]
        low_cat_profit = category.loc[category["Profit"].idxmin()]
        insights.append((
            "Product portfolio",
            f"{top_cat_sales['Category']} contributed the highest net sales "
            f"({money(top_cat_sales['Net_Sales'])}). "
            f"{low_cat_profit['Category']} had the lowest category profit "
            f"({money(low_cat_profit['Profit'])}).",
            "Sales contribution and profit contribution should be reviewed "
            "together before changing product assortment or promotional focus."
        ))

    # Insight 4: discount band profitability
    discount = (
        filtered.groupby("Discount_Band", observed=False, as_index=False)
        .agg(Net_Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    discount["Profit_Margin"] = np.where(
        discount["Net_Sales"].ne(0),
        discount["Profit"] / discount["Net_Sales"] * 100,
        np.nan
    )
    discount = discount.dropna(subset=["Discount_Band", "Profit_Margin"])
    if not discount.empty:
        best_band = discount.loc[discount["Profit_Margin"].idxmax()]
        low_band = discount.loc[discount["Profit_Margin"].idxmin()]
        insights.append((
            "Discount and profitability",
            f"The {best_band['Discount_Band']} discount band had the highest "
            f"margin ({best_band['Profit_Margin']:.2f}%), while the "
            f"{low_band['Discount_Band']} band had the lowest "
            f"({low_band['Profit_Margin']:.2f}%).",
            "This pattern supports reviewing discount levels against "
            "profitability. It does not establish that discounting caused "
            "the margin differences."
        ))

    # Insight 5: loss-making share
    loss_count = int(filtered["Loss_Making"].sum())
    loss_pct = loss_count / len(filtered) * 100 if len(filtered) else 0
    insights.append((
        "Loss-making transactions",
        f"{loss_count:,} of {len(filtered):,} transactions "
        f"({loss_pct:.2f}%) generated negative profit.",
        "Management should examine the product, region, discount and cost "
        "characteristics of loss-making transactions."
    ))

    for i, (title, evidence, implication) in enumerate(insights, start=1):
        with st.container(border=True):
            st.subheader(f"Insight {i}: {title}")
            st.write("**Evidence:** " + evidence)
            st.write("**Business implication:** " + implication)

    st.divider()
    st.header("Two Management Recommendations")

    # Recommendation 1: weakest region by aggregate margin
    if not regional.empty:
        region_margin = regional.dropna(subset=["Profit_Margin"])
        if not region_margin.empty:
            weakest_region = region_margin.loc[region_margin["Profit_Margin"].idxmin()]
            with st.container(border=True):
                st.subheader("1. Conduct a regional profitability review")
                st.write(
                    f"**Evidence:** {weakest_region['Region']} has the lowest "
                    f"observed regional profit margin "
                    f"({weakest_region['Profit_Margin']:.2f}%)."
                )
                st.write(
                    "**Action:** Review the region's discount levels, product "
                    "mix, shipping costs and pricing before making operational changes."
                )
                st.write(
                    "**Expected benefit:** Identify specific cost or pricing "
                    "opportunities that may improve regional profitability."
                )

    # Recommendation 2: weakest discount band by margin
    if not discount.empty:
        weakest_band = discount.loc[discount["Profit_Margin"].idxmin()]
        with st.container(border=True):
            st.subheader("2. Introduce profitability checks for discounts")
            st.write(
                f"**Evidence:** The {weakest_band['Discount_Band']} discount "
                f"band has the lowest observed margin "
                f"({weakest_band['Profit_Margin']:.2f}%)."
            )
            st.write(
                "**Action:** Review approval thresholds for larger discounts "
                "and require a margin check for transactions above the chosen threshold."
            )
            st.write(
                "**Expected benefit:** Reduce potentially unprofitable discounting "
                "while monitoring sales volume and customer demand."
            )

    st.caption(
        "Recommendations are proposals based on descriptive analysis. "
        "Validate transaction costs and test policy changes before implementation."
    )

    st.divider()
    st.header("Analysis Limitations")
    st.markdown(
        """
        - Findings are based on the supplied 2024–2026 transaction dataset.
        - Annual totals should be interpreted alongside the number of transactions
          and date coverage in each year.
        - Discount-profit associations are descriptive and do not establish causation.
        - IQR-flagged observations were retained in the supplied Task 2 dataset;
          unusual values may require business review.
        - Profitability depends on the cost and shipping-cost assumptions supplied
          in the integrated dataset.
        """
    )

# ----------------------------- FOOTER -----------------------------

st.divider()
st.subheader("Export Filtered Data")
download_csv(filtered, "Retail_Filtered_Transactions.csv")
st.caption(
    "Retail Sales & Profitability Insights | BITS Pilani Digital | Data Visualization & Storytelling "
    "| Developed by Vedant Hinde | Source: Task 2 cleaned and integrated retail dataset."
)
