# =====================================================================
# RETAILIQ - RETAIL BUSINESS INTELLIGENCE DASHBOARD
# BITS PILANI DIGITAL | DATA VISUALIZATION & STORYTELLING | TASK 3
# Streamlit Community Cloud entry point: app.py
# =====================================================================

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------- PAGE SETUP -----------------------------
st.set_page_config(
    page_title="RetailIQ | Retail Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#153344"
GOLD = "#C9A45C"
BLUE = "#477F9F"
TEAL = "#4E998F"
PURPLE = "#8274A8"
RED = "#CE7771"
PALETTE = [BLUE, TEAL, GOLD, PURPLE, RED, "#7997AD", "#9AAB82"]

st.markdown(
    """
    <style>
    .stApp { background: #F7F6F2; color: #193747; }
    [data-testid="stSidebar"] { background: #153344; }
    [data-testid="stSidebar"] * { color: #FFFFFF; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #153344; }
    .hero {
        background: linear-gradient(115deg,#153344,#234D5E);
        border-bottom: 5px solid #C9A45C; border-radius: 14px;
        padding: 28px 34px; margin-bottom: 22px;
    }
    .hero .eyebrow { color:#E1C58B; font-size:12px; letter-spacing:2px; font-weight:700; }
    .hero h1 { color:white !important; margin:10px 0 4px 0; font-size:38px; }
    .hero p { color:#D5E0E5; margin:4px 0; }
    .hero .author { color:#E1C58B; font-size:12px; margin-top:15px; }
    [data-testid="stMetric"] {
        background:white; border:1px solid #E5E3DD; border-top:4px solid #C9A45C;
        border-radius:12px; padding:14px;
    }
    .section-subtitle { color:#77858C; font-size:13px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------- DATA LOADING ---------------------------
BASE_DIR = Path(__file__).resolve().parent
CSV_CANDIDATES = [
    BASE_DIR / "BITS_Retail_Cleaned_Integrated.csv",
    BASE_DIR / "BITS_Retail_Cleaned_Integrated (1).csv",
    BASE_DIR / "retail_cleaned.csv",
    BASE_DIR / "data.csv",
]


def find_column(frame, candidates):
    """Return the first matching column, ignoring case and spaces."""
    lookup = {str(col).strip().lower().replace(" ", "_"): col for col in frame.columns}
    for candidate in candidates:
        key = candidate.strip().lower().replace(" ", "_")
        if key in lookup:
            return lookup[key]
    return None


def standardize_data(raw):
    """Map common column-name variants to the dashboard's standard schema."""
    if raw is None or raw.empty:
        raise ValueError("The uploaded CSV has no rows.")

    aliases = {
        "Order_ID": ["Order_ID", "Order ID", "OrderID", "order_number", "Invoice_ID", "Transaction_ID"],
        "Order_Date": ["Order_Date", "Order Date", "Date", "OrderDate", "Transaction_Date"],
        "Region": ["Region", "Market", "State", "Area", "Territory"],
        "Category": ["Category", "Product_Category", "Product Category"],
        "Subcategory": ["Subcategory", "Sub_Category", "Sub Category", "Product"],
        "Customer_Segment": ["Customer_Segment", "Customer Segment", "Segment"],
        "Quantity": ["Quantity", "Qty", "Units", "Units_Sold"],
        "Sales": ["Sales", "Revenue", "Net_Sales", "Net Sales", "Amount", "Total_Sales"],
        "Profit": ["Profit", "Net_Profit", "Net Profit", "Gross_Profit"],
        "Discount_Percent": ["Discount_Percent", "Discount Percent", "Discount", "Discount_Rate"],
    }

    data = pd.DataFrame(index=raw.index)
    for target, candidates in aliases.items():
        source = find_column(raw, candidates)
