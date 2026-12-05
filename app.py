import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from io import BytesIO

# ============================================================
# MOSAIC RETAIL STUDIO | Commerce Analytics Dashboard
# BITS Pilani Digital - Data Visualization & Storytelling
# Data source: BITS_Retail_Cleaned_Integrated.csv
# ============================================================

st.set_page_config(
    page_title="Mosaic Retail Studio | Commerce Analytics",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------- THEME -----------------------------

NAVY = "#342B45"
NAVY_DARK = "#292238"
GOLD = "#D8795B"
BLUE = "#5277A3"
GREEN = "#2A8C82"
RED = "#C65D67"
PURPLE = "#8B78A8"
PALETTE = [BLUE, GREEN, GOLD, PURPLE, RED, "#A58A55"]

st.markdown(
    """
    <style>
    .stApp { background: #FBF7F0; }
    [data-testid="stSidebar"] {
        background: #292238;
    }
    [data-testid="stSidebar"] * {
        color: #F8F2EA;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #342B45;
    }
    .main .block-container {
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    h1, h2, h3 { color: #342B45; }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E9E0D6;
        border-top: 3px solid #D8795B;
        border-radius: 15px;
        padding: 15px 17px;
        box-shadow: 0 5px 18px rgba(52,43,69,0.055);
    }
    [data-testid="stMetricLabel"] { color: #6D6472; }
    [data-testid="stMetricValue"] {
        color: #342B45;
        font-weight: 700;
    }
    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #EEE6DD;
        border-radius: 10px;
        padding: 5px;
    }
    hr { border-color: #E5DAD0; }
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
