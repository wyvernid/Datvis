"""
Modul utilitas bersama untuk Dashboard Interaktif Bencana Indonesia (2010-2024).
Menyediakan pemuat data ter-cache, tema CSS profesional, filter global konsisten,
palet warna konsisten per jenis bencana, skala peta berkontras tinggi, serta
pencantuman sumber data di setiap grafik.
"""

from pathlib import Path
import pandas as pd
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT_DIR / "data_clean"

# Palet warna TETAP dan KONSISTEN per jenis bencana di seluruh halaman & notebook
DISASTER_COLORS = {
    "BANJIR": "#1D4ED8",                      # Biru
    "CUACA EKSTREM": "#0284C7",               # Biru langit
    "TANAH LONGSOR": "#D97706",               # Oranye tanah
    "KEBAKARAN HUTAN DAN LAHAN": "#DC2626",   # Merah
    "KEKERINGAN": "#CA8A04",                  # Kuning emas gelap
    "GELOMBANG PASANG DAN ABRASI": "#0D9488", # Teal / tosca
    "GEMPABUMI": "#78350F",                   # Coklat
    "ERUPSI GUNUNG API": "#9333EA",           # Ungu
    "TSUNAMI": "#1E293B",                     # Hitam arang
}

# Skala sekuensial kontras tinggi untuk peta (tidak menyatu dengan daratan terang)
HIGH_CONTRAST_MAP_SCALE = ["#F97316", "#EA580C", "#DC2626", "#991B1B", "#450A0A"]

SOURCE_TEXT = "Sumber: Portal Data BNPB (data.bnpb.go.id)"
BAR_COLOR = "#1D4ED8"
HIGHLIGHT_COLOR = "#DC2626"
MUTED_COLOR = "#94A3B8"


@st.cache_data
def load_data():
    """Memuat seluruh dataset master bersih dari folder data_clean."""
    df_jenis = pd.read_csv(CLEAN_DIR / "master_bencana_jenis_tahun_2010_2024.csv")
    df_prov = pd.read_csv(CLEAN_DIR / "master_kejadian_provinsi_2010_2024.csv")
    df_kab = pd.read_csv(CLEAN_DIR / "master_kejadian_kabupaten_2010_2024.csv")
    df_prov24 = pd.read_csv(CLEAN_DIR / "master_provinsi_jenis_2024.csv")
    return df_jenis, df_prov, df_kab, df_prov24


def inject_custom_css():
    """Menerapkan tema visual profesional (Executive Navy & Clean Slate)."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F4F6FA;
            color: #0F172A;
        }
        section[data-testid="stSidebar"] {
            background-color: #0F233D;
            color: #F8FAFC;
        }
        section[data-testid="stSidebar"] * {
            color: #E2E8F0;
        }
        section[data-testid="stSidebar"] .stSelectbox label,
        section[data-testid="stSidebar"] .stMultiSelect label,
        section[data-testid="stSidebar"] .stSlider label {
            color: #CBD5E1 !important;
            font-weight: 600;
            font-size: 0.86rem;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="tag"] {
            color: #0F172A !important;
        }
        .page-header {
            background: linear-gradient(135deg, #0F233D 0%, #1E3A5F 100%);
            padding: 1.35rem 1.75rem;
            border-radius: 12px;
            color: #FFFFFF;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 14px rgba(15, 35, 61, 0.12);
        }
        .page-header h1 {
            margin: 0;
            font-size: 1.55rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.01em;
        }
        .page-header p {
            margin: 0.35rem 0 0 0;
            font-size: 0.92rem;
            color: #CBD5E1;
        }
        .kpi-card {
            background-color: #FFFFFF;
            border-radius: 10px;
            padding: 1rem 1.15rem;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #1D4ED8;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            height: 100%;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748B;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.2;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #475569;
            margin-top: 0.35rem;
        }
        .section-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F233D;
            margin: 0.75rem 0 0.5rem 0;
            padding-left: 0.6rem;
            border-left: 4px solid #1D4ED8;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #E2E8F0;
            padding: 4px;
            border-radius: 8px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 6px;
            padding: 0.45rem 1rem;
            font-weight: 600;
            color: #334155;
        }
        .stTabs [aria-selected="true"] {
            background-color: #FFFFFF !important;
            color: #0F233D !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str):
    """Menampilkan header banner halaman yang rapi."""
    st.markdown(
        f"""
        <div class="page-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtitle: str, accent: str = "#1D4ED8"):
    """Menampilkan satu kartu KPI dengan warna aksen."""
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top-color: {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig, height: int = 400, show_legend: bool = True):
    """Menyeragamkan tampilan grafik Plotly."""
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Segoe UI, Inter, sans-serif", size=12, color="#1E293B"),
        title_font=dict(size=15, color="#0F233D"),
        margin=dict(l=20, r=20, t=52, b=35),
        showlegend=show_legend,
        hoverlabel=dict(bgcolor="#0F233D", font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#F1F5F9", linecolor="#CBD5E1")
    return fig


def _reset_filters(min_year: int, max_year: int, all_types: list[str]):
    """Callback untuk mereset filter global sebelum widget diinstansiasi ulang."""
    st.session_state["year_range"] = (min_year, max_year)
    st.session_state["selected_types"] = list(all_types)
    st.session_state["exclude_karhutla_2012"] = False


def filter_prov_2024(df_prov24: pd.DataFrame, selected_types: list[str]) -> pd.DataFrame:
    """Memfilter dataset dampak provinsi tahun 2024 menurut jenis bencana terpilih."""
    if not selected_types:
        return df_prov24.copy()
    return df_prov24[df_prov24["Jenis_Bencana"].isin(selected_types)].copy()


def render_sidebar_filters(df_jenis: pd.DataFrame, df_prov: pd.DataFrame, df_kab: pd.DataFrame):
    """Menampilkan filter global di sidebar dan mengembalikan dataframe terfilter."""
    st.sidebar.markdown("### Filter Analisis")
    st.sidebar.divider()

    min_year = int(df_jenis["Tahun"].min())
    max_year = int(df_jenis["Tahun"].max())
    all_types = sorted(df_jenis["Jenis_Bencana"].unique())

    if "year_range" not in st.session_state:
        st.session_state["year_range"] = (min_year, max_year)
    if "selected_types" not in st.session_state:
        st.session_state["selected_types"] = list(all_types)
    if "exclude_karhutla_2012" not in st.session_state:
        st.session_state["exclude_karhutla_2012"] = False

    year_range = st.sidebar.slider(
        "Rentang Tahun Analisis",
        min_value=min_year,
        max_value=max_year,
        key="year_range",
    )

    selected_types = st.sidebar.multiselect(
        "Filter Jenis Bencana",
        options=all_types,
        key="selected_types",
    )
    if not selected_types:
        selected_types = all_types

    exclude_karhutla_2012 = st.sidebar.checkbox(
        "Kecualikan anomali Karhutla 2012 (44,04 jt Ha)",
        key="exclude_karhutla_2012",
        help=(
            "Pada sumber BNPB tahun 2012 tercatat 44.041.216,5 Ha dari 49 kejadian "
            "(99,3% total Karhutla). Aktifkan untuk meninjau kerusakan lahan tanpa lonjakan tersebut."
        ),
    )

    st.sidebar.button(
        "Reset Filter Global",
        use_container_width=True,
        on_click=_reset_filters,
        args=(min_year, max_year, all_types),
    )

    df_j_filt = df_jenis[
        (df_jenis["Tahun"].between(year_range[0], year_range[1]))
        & (df_jenis["Jenis_Bencana"].isin(selected_types))
    ].copy()
    if exclude_karhutla_2012:
        mask_2012 = (df_j_filt["Tahun"] == 2012) & (df_j_filt["Jenis_Bencana"] == "KEBAKARAN HUTAN DAN LAHAN")
        if mask_2012.any():
            df_j_filt.loc[mask_2012, "Luas_Lahan_Hutan_Rusak_Ha"] = 0.0
            df_j_filt["Total_Luas_Lahan_Rusak_Ha"] = (
                df_j_filt["Luas_Sawah_Rusak_Ha"] + df_j_filt["Luas_Lahan_Hutan_Rusak_Ha"]
            )

    df_p_filt = df_prov[df_prov["Tahun"].between(year_range[0], year_range[1])].copy()
    df_k_filt = df_kab[df_kab["Tahun"].between(year_range[0], year_range[1])].copy()

    return year_range, selected_types, df_j_filt, df_p_filt, df_k_filt
