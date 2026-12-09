"""
Halaman 1: Overview
Menampilkan ringkasan KPI nasional, tren kejadian bencana 2010-2024 (line/area),
perbandingan jenis bencana (bar/pie dengan warna konsisten per jenis bencana),
serta tren dampak korban dan kerusakan (line).
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils import (
    BAR_COLOR,
    DISASTER_COLORS,
    HIGHLIGHT_COLOR,
    MUTED_COLOR,
    load_data,
    render_kpi_card,
    render_page_header,
    render_sidebar_filters,
    style_plotly,
)


df_jenis, df_prov, df_kab, _ = load_data()
year_range, selected_types, df_j_filt, _, _ = render_sidebar_filters(df_jenis, df_prov, df_kab)

render_page_header(
    "Overview Bencana di Indonesia (2010–2024)",
    f"Periode {year_range[0]}–{year_range[1]} | {len(selected_types)} jenis bencana terpilih",
)

# ── Baris 1: 5 KPI Cards ──────────────────────────────────────────────────────
total_kejadian = int(df_j_filt["Jumlah_Kejadian"].sum())
total_meninggal_hilang = int(df_j_filt["Korban_Meninggal"].sum() + df_j_filt["Korban_Hilang"].sum())
total_mengungsi = int(df_j_filt["Korban_Mengungsi"].sum())
total_bangunan = int(df_j_filt["Total_Bangunan_Rusak"].sum())
total_rumah = int(df_j_filt["Rumah_Rusak"].sum())
total_lahan = float(df_j_filt["Total_Luas_Lahan_Rusak_Ha"].sum())
n_years = max(1, year_range[1] - year_range[0] + 1)

periode_str = f"{year_range[0]}–{year_range[1]}"
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    render_kpi_card(
        f"Total Kejadian ({periode_str})",
        f"{total_kejadian:,}",
        f"Rata-rata {total_kejadian / n_years:,.0f} kejadian/tahun",
        accent="#1D4ED8",
    )
with k2:
    render_kpi_card(
        f"Meninggal & Hilang ({periode_str})",
        f"{total_meninggal_hilang:,}",
        f"{int(df_j_filt['Korban_Meninggal'].sum()):,} meninggal | {int(df_j_filt['Korban_Hilang'].sum()):,} hilang",
        accent="#DC2626",
    )
with k3:
    render_kpi_card(
        f"Mengungsi ({periode_str})",
        f"{total_mengungsi:,}",
        f"Terdampak: {int(df_j_filt['Korban_Terdampak'].sum()):,} (tidak dijumlahkan)",
        accent="#0D9488",
    )
with k4:
    render_kpi_card(
        f"Bangunan Rusak ({periode_str})",
        f"{total_bangunan:,} unit",
        f"Rumah: {total_rumah:,} | Fasum: {total_bangunan - total_rumah:,}",
        accent="#78350F",
    )
with k5:
    lahan_sub = f"Sawah: {df_j_filt['Luas_Sawah_Rusak_Ha'].sum():,.0f} Ha"
    if st.session_state.get("exclude_karhutla_2012", False):
        lahan_sub += " (tanpa Karhutla 2012)"
    render_kpi_card(
        f"Lahan & Sawah ({periode_str})",
        f"{total_lahan:,.0f} Ha",
        lahan_sub,
        accent="#D97706",
    )

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ── Baris 2: Tren Kejadian & Komposisi Jenis Bencana ──────────────────────────
col_left, col_right = st.columns([1.45, 1])

with col_left:
    with st.container(border=True):
        c_head, c_ctrl = st.columns([2, 1])
        c_head.markdown("<div class='section-title'>Tren Kejadian Bencana per Tahun</div>", unsafe_allow_html=True)
        trend_mode = c_ctrl.radio(
            "Mode Tren",
            ["Tahunan", "Kumulatif"],
            horizontal=True,
            label_visibility="collapsed",
        )

        yearly = df_j_filt.groupby("Tahun", as_index=False)["Jumlah_Kejadian"].sum().sort_values("Tahun")
        y_col = "Jumlah_Kejadian"
        if trend_mode == "Kumulatif":
            yearly["Kumulatif"] = yearly["Jumlah_Kejadian"].cumsum()
            y_col = "Kumulatif"

        # Tren waktu -> Line chart; akumulasi -> Area chart
        is_cum = trend_mode == "Kumulatif"
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=yearly["Tahun"],
                y=yearly[y_col],
                mode="lines+markers" if not is_cum else "lines",
                line=dict(color=BAR_COLOR, width=3),
                marker=dict(size=8, color=BAR_COLOR, line=dict(width=2, color="#FFFFFF")),
                fill="tozeroy" if is_cum else None,
                fillcolor="rgba(29, 78, 216, 0.15)" if is_cum else None,
                name=trend_mode,
                hovertemplate="Tahun %{x}<br>Kejadian: %{y:,}<extra></extra>",
            )
        )
        if not is_cum and len(yearly) > 1 and yearly["Jumlah_Kejadian"].max() > 0:
            avg_val = yearly["Jumlah_Kejadian"].mean()
            fig_trend.add_hline(
                y=avg_val,
                line_dash="dash",
                line_color="#64748B",
                annotation_text=f"Rata-rata: {avg_val:,.0f}",
                annotation_position="top left",
            )
            top_row = yearly.loc[yearly["Jumlah_Kejadian"].idxmax()]
            fig_trend.add_annotation(
                x=top_row["Tahun"], y=top_row["Jumlah_Kejadian"],
                text=f"Puncak {int(top_row['Tahun'])}: {int(top_row['Jumlah_Kejadian']):,}",
                showarrow=True, arrowhead=2, ay=-35, font=dict(size=11, color=HIGHLIGHT_COLOR),
            )
        fig_trend.update_xaxes(dtick=1, title_text="Tahun")
        fig_trend.update_yaxes(
            title_text="Kejadian Tahunan (kejadian/tahun)" if not is_cum else f"Akumulasi Sejak {year_range[0]} (kejadian)",
            rangemode="tozero",
        )
        fig_trend.update_layout(
            title=(
                f"Tren Kejadian Tahunan ({year_range[0]}–{year_range[1]})"
                if not is_cum
                else f"Tren Akumulasi Kumulatif ({year_range[0]} s.d. Tahun Terpilih)"
            )
        )
        style_plotly(fig_trend, height=390, show_legend=False)
        st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    with st.container(border=True):
        c_head2, c_ctrl2 = st.columns([1.4, 1.2])
        c_head2.markdown("<div class='section-title'>Komposisi Jenis Bencana</div>", unsafe_allow_html=True)
        comp_mode = c_ctrl2.radio(
            "Bentuk Grafik",
            ["Horizontal Bar", "Pie (Top 4)"],
            horizontal=True,
            label_visibility="collapsed",
        )

        comp = (
            df_j_filt.groupby("Jenis_Bencana", as_index=False)["Jumlah_Kejadian"]
            .sum()
            .sort_values("Jumlah_Kejadian", ascending=True)
        )
        if comp_mode == "Horizontal Bar":
            # Warna konsisten per jenis bencana (Banjir=Biru, Gempa=Coklat, Karhutla=Merah, dst.)
            fig_comp = px.bar(
                comp,
                x="Jumlah_Kejadian",
                y="Jenis_Bencana",
                orientation="h",
                text_auto=",",
                color="Jenis_Bencana",
                color_discrete_map=DISASTER_COLORS,
                title="Jumlah Kejadian per Jenis Bencana",
                labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Jenis_Bencana": ""},
            )
            style_plotly(fig_comp, height=390, show_legend=False)
        else:
            # Pie hanya untuk <= 5 kategori -> 4 teratas + 'Lainnya'
            ranked = comp.sort_values("Jumlah_Kejadian", ascending=False)
            pie_df = ranked.head(4).copy()
            rest = ranked["Jumlah_Kejadian"].iloc[4:].sum()
            if rest > 0:
                pie_df = pd.concat(
                    [pie_df, pd.DataFrame({"Jenis_Bencana": ["LAINNYA (gabungan)"], "Jumlah_Kejadian": [rest]})],
                    ignore_index=True,
                )
            cmap = {**DISASTER_COLORS, "LAINNYA (gabungan)": MUTED_COLOR}
            fig_comp = px.pie(
                pie_df,
                values="Jumlah_Kejadian",
                names="Jenis_Bencana",
                color="Jenis_Bencana",
                color_discrete_map=cmap,
                title="Proporsi Kejadian: 4 Jenis Teratas + Lainnya",
            )
            fig_comp.update_traces(textposition="inside", textinfo="percent", sort=False)
            style_plotly(fig_comp, height=390, show_legend=True)
            fig_comp.update_layout(legend=dict(orientation="h", y=-0.02, font=dict(size=10)))
        st.plotly_chart(fig_comp, use_container_width=True)

# ── Baris 3: Tren Tahunan Dampak Korban & Kerusakan Rumah ─────────────────────
with st.container(border=True):
    c_sub1, c_sub2 = st.columns([2, 1.2])
    c_sub1.markdown(
        "<div class='section-title'>Dinamika Tahunan Dampak Manusia & Kerusakan Infrastruktur</div>",
        unsafe_allow_html=True,
    )
    impact_metric = c_sub2.selectbox(
        "Pilih Indikator Dampak Panel Kanan:",
        ["Rumah_Rusak", "Total_Fasilitas_Umum_Rusak", "Korban_Mengungsi", "Total_Luas_Lahan_Rusak_Ha"],
        format_func=lambda x: x.replace("_", " "),
        label_visibility="collapsed",
    )

    yearly_imp = df_j_filt.groupby("Tahun", as_index=False)[
        ["Korban_Meninggal", "Korban_Hilang", "Korban_Luka", "Korban_Mengungsi", "Rumah_Rusak", "Total_Fasilitas_Umum_Rusak", "Total_Luas_Lahan_Rusak_Ha"]
    ].sum()
    yearly_imp["Meninggal_Hilang"] = yearly_imp["Korban_Meninggal"] + yearly_imp["Korban_Hilang"]

    ca, cb = st.columns(2)
    with ca:
        fig_v = px.line(
            yearly_imp,
            x="Tahun",
            y="Meninggal_Hilang",
            markers=True,
            title="Korban Meninggal & Hilang per Tahun (Jiwa)",
            labels={"Meninggal_Hilang": "Korban (jiwa)", "Tahun": "Tahun"},
            color_discrete_sequence=[HIGHLIGHT_COLOR],
        )
        fig_v.update_xaxes(dtick=1)
        fig_v.update_yaxes(rangemode="tozero")
        style_plotly(fig_v, height=330, show_legend=False)
        st.plotly_chart(fig_v, use_container_width=True)

    with cb:
        unit_lbl = "Ha" if "Ha" in impact_metric else ("jiwa" if "Korban" in impact_metric else "unit")
        fig_r = px.line(
            yearly_imp,
            x="Tahun",
            y=impact_metric,
            markers=True,
            title=f"{impact_metric.replace('_', ' ')} per Tahun ({unit_lbl})",
            labels={impact_metric: f"{impact_metric.replace('_', ' ')} ({unit_lbl})", "Tahun": "Tahun"},
            color_discrete_sequence=[BAR_COLOR],
        )
        fig_r.update_xaxes(dtick=1)
        fig_r.update_yaxes(rangemode="tozero")
        style_plotly(fig_r, height=330, show_legend=False)
        st.plotly_chart(fig_r, use_container_width=True)
