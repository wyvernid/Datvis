"""
Entrypoint Utama Dashboard Interaktif UAS Data Visualisasi.
Menggunakan st.navigation untuk memisahkan 3 halaman dashboard ke file terpisah:
1. pages/1_Overview.py
2. pages/2_Analysis.py
3. pages/3_Geographic_Detail.py

Menjalankan secara lokal:
    python -m streamlit run dashboard/app.py
"""

import streamlit as st
from utils import inject_custom_css


st.set_page_config(
    page_title="Dashboard Bencana Indonesia 2010-2024 | BNPB",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

pages = [
    st.Page("pages/1_Overview.py", title="Overview", default=True),
    st.Page("pages/2_Analysis.py", title="Analysis"),
    st.Page("pages/3_Geographic_Detail.py", title="Geographic & Detail"),
]

pg = st.navigation(pages)
pg.run()
