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
