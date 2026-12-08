"""
Halaman 3: Geographic & Detail
Menyediakan peta persebaran geografis berkontras tinggi (termasuk animasi per tahun),
fitur drill-down dari Provinsi ke Kabupaten/Kota, pencarian aman (regex=False),
serta ekspor CSV.
"""

import plotly.express as px
import streamlit as st
from utils import (
    BAR_COLOR,
    HIGH_CONTRAST_MAP_SCALE,
    load_data,
    render_kpi_card,
    render_page_header,
    render_sidebar_filters,
    style_plotly,
)


df_jenis, df_prov, df_kab, df_prov24 = load_data()
year_range, selected_types, df_j_filt, df_p_filt, df_k_filt = render_sidebar_filters(df_jenis, df_prov, df_kab)

render_page_header(
    "Geographic & Detail: Persebaran Spasial dan Drill-Down Wilayah",
    "Eksplorasi peta sebaran kejadian dan dampak bencana pada 38 provinsi serta 510 kabupaten/kota dengan kontras tinggi.",
)

# ── Bagian 1: Peta Interaktif Berkontras Tinggi ───────────────────────────────
with st.container(border=True):
    cm1, cm2, cm3 = st.columns([1.6, 1.1, 1])
    map_mode = cm1.radio(
        "Level Peta:",
        ["Kabupaten/Kota (2010–2024)", "Provinsi (2010–2024)", "Dampak Provinsi (2024)", "Animasi Provinsi per Tahun"],
        horizontal=True,
    )
    map_style = cm3.selectbox(
        "Gaya Peta:",
        ["Peta Wilayah Kontras (Offline-Ready)", "Peta Jalan/Peta Dasar (Carto)"],
    )

    if map_mode == "Dampak Provinsi (2024)":
        metric_24 = cm2.selectbox(
            "Indikator Dampak 2024:",
            ["Jumlah_Kejadian", "Korban_Meninggal", "Korban_Mengungsi", "Korban_Terdampak", "Rumah_Rusak", "Total_Fasilitas_Umum_Rusak"],
            format_func=lambda x: x.replace("_", " "),
        )
    else:
        metric_24 = "Jumlah_Kejadian"

    if map_mode == "Kabupaten/Kota (2010–2024)":
        map_df = df_k_filt.groupby(
            ["Kode_Kabupaten", "Nama_Kabupaten", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
        )["Jumlah_Kejadian"].sum()
        hover_col = "Nama_Kabupaten"
        hover_extra = {"Nama_Provinsi": True, "Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False}
        val_col = "Jumlah_Kejadian"
        max_sz = 26
        map_title = f"Persebaran Kejadian Bencana Kabupaten/Kota ({year_range[0]}–{year_range[1]})"
    elif map_mode == "Provinsi (2010–2024)":
        map_df = df_p_filt.groupby(
            ["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
        )["Jumlah_Kejadian"].sum()
        hover_col = "Nama_Provinsi"
        hover_extra = {"Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False}
        val_col = "Jumlah_Kejadian"
        max_sz = 38
        map_title = f"Persebaran Kejadian Bencana Provinsi ({year_range[0]}–{year_range[1]})"
    elif map_mode == "Dampak Provinsi (2024)":
        map_df = df_prov24.groupby(
            ["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
        )[metric_24].sum()
        hover_col = "Nama_Provinsi"
        hover_extra = {metric_24: ":,", "Latitude": False, "Longitude": False}
        val_col = metric_24
        max_sz = 38
        map_title = f"Peta {metric_24.replace('_', ' ')} per Provinsi Tahun 2024"
    else:
        map_df = df_p_filt[df_p_filt["Jumlah_Kejadian"] > 0].sort_values("Tahun").copy()
        hover_col = "Nama_Provinsi"
        hover_extra = {"Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False}
        val_col = "Jumlah_Kejadian"
        max_sz = 38
        map_title = f"Animasi Kejadian Bencana per Provinsi per Tahun ({year_range[0]}–{year_range[1]})"

    if map_mode == "Animasi Provinsi per Tahun":
        fig_map = px.scatter_geo(
            map_df,
            lat="Latitude",
            lon="Longitude",
            size=val_col,
            color=val_col,
            hover_name=hover_col,
            hover_data=hover_extra,
            animation_frame="Tahun",
            color_continuous_scale=HIGH_CONTRAST_MAP_SCALE,
            range_color=(0, float(map_df[val_col].max())) if not map_df.empty else None,
            size_max=max_sz,
            title=map_title,
        )
        fig_map.update_geos(
            scope="asia",
            center={"lat": -2.5, "lon": 118.0},
            projection_scale=4.3,
            showcountries=True,
            countrycolor="#64748B",
            showcoastlines=True,
            coastlinecolor="#334155",
            showland=True,
            landcolor="#E2E8F0",
            showocean=True,
            oceancolor="#F8FAFC",
        )
        fig_map.update_traces(marker=dict(opacity=0.82, line=dict(width=1.0, color="#0F172A")))
    elif map_style == "Peta Wilayah Kontras (Offline-Ready)":
        fig_map = px.scatter_geo(
            map_df,
            lat="Latitude",
            lon="Longitude",
            size=val_col,
            color=val_col,
            hover_name=hover_col,
            hover_data=hover_extra,
            color_continuous_scale=HIGH_CONTRAST_MAP_SCALE,
            size_max=max_sz,
            title=map_title,
        )
        fig_map.update_geos(
            scope="asia",
            center={"lat": -2.5, "lon": 118.0},
            projection_scale=4.3,
            showcountries=True,
            countrycolor="#64748B",
            showcoastlines=True,
            coastlinecolor="#334155",
            showland=True,
            landcolor="#E2E8F0",
            showocean=True,
            oceancolor="#F8FAFC",
        )
        fig_map.update_traces(marker=dict(opacity=0.82, line=dict(width=1.0, color="#0F172A")))
    else:
        fig_map = px.scatter_map(
            map_df,
            lat="Latitude",
            lon="Longitude",
            size=val_col,
            color=val_col,
            hover_name=hover_col,
            hover_data=hover_extra,
            color_continuous_scale=HIGH_CONTRAST_MAP_SCALE,
            size_max=max_sz,
            zoom=3.8,
            center={"lat": -2.5, "lon": 118.0},
            map_style="carto-positron",
            title=map_title,
        )
        fig_map.update_traces(marker=dict(opacity=0.85))

    style_plotly(fig_map, height=500, show_legend=True)
    fig_map.update_layout(margin=dict(l=0, r=0, t=48, b=60))
    st.caption(
        "Ukuran dan warna gelembung = jumlah kejadian mentah (belum dinormalisasi per penduduk/luas wilayah). "
        "Filter jenis bencana tidak berlaku pada data wilayah."
    )
    st.plotly_chart(fig_map, use_container_width=True)

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

# ── Bagian 2: Drill-Down Detail Provinsi -> Kabupaten/Kota ────────────────────
st.markdown("<div class='section-title'>Drill-Down Detail Wilayah: Provinsi ke Kabupaten/Kota</div>", unsafe_allow_html=True)

prov_list = sorted(df_p_filt["Nama_Provinsi"].unique())
default_idx = prov_list.index("JAWA BARAT") if "JAWA BARAT" in prov_list else 0
chosen_prov = st.selectbox("Pilih Provinsi:", prov_list, index=default_idx)

p_sub = df_p_filt[df_p_filt["Nama_Provinsi"] == chosen_prov]
k_sub = df_k_filt[df_k_filt["Nama_Provinsi"] == chosen_prov]
p24_sub = df_prov24[df_prov24["Nama_Provinsi"] == chosen_prov]

pk1, pk2, pk3, pk4 = st.columns(4)
with pk1:
    render_kpi_card(
        f"Kejadian ({year_range[0]}–{year_range[1]})",
        f"{int(p_sub['Jumlah_Kejadian'].sum()):,}",
        f"Jumlah Kab/Kota: {k_sub['Kode_Kabupaten'].nunique()}",
        accent="#1D4ED8",
    )
with pk2:
    render_kpi_card(
        "Meninggal (2024)",
        f"{int(p24_sub['Korban_Meninggal'].sum()):,}",
        f"Hilang: {int(p24_sub['Korban_Hilang'].sum()):,} | Luka: {int(p24_sub['Korban_Luka'].sum()):,}",
        accent="#DC2626",
    )
with pk3:
    render_kpi_card(
        "Mengungsi (2024)",
        f"{int(p24_sub['Korban_Mengungsi'].sum()):,}",
        f"Terdampak: {int(p24_sub['Korban_Terdampak'].sum()):,}",
        accent="#0D9488",
    )
with pk4:
    render_kpi_card(
        "Rumah Rusak (2024)",
        f"{int(p24_sub['Rumah_Rusak'].sum()):,}",
        f"Fasum Rusak: {int(p24_sub['Total_Fasilitas_Umum_Rusak'].sum()):,} unit",
        accent="#78350F",
    )

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

col_d1, col_d2 = st.columns(2)
with col_d1:
    with st.container(border=True):
        p_trend = p_sub.groupby("Tahun", as_index=False)["Jumlah_Kejadian"].sum()
        fig_pt = px.line(
            p_trend,
            x="Tahun",
            y="Jumlah_Kejadian",
            markers=True,
            title=f"Tren Kejadian di {chosen_prov} ({year_range[0]}–{year_range[1]})",
            labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)"},
        )
        fig_pt.update_traces(line_color=BAR_COLOR)
        fig_pt.update_xaxes(dtick=1)
        fig_pt.update_yaxes(rangemode="tozero")
        style_plotly(fig_pt, height=360, show_legend=False)
        st.plotly_chart(fig_pt, use_container_width=True)

with col_d2:
    with st.container(border=True):
        k_detail = (
            k_sub.groupby(["Kode_Kabupaten", "Nama_Kabupaten"], as_index=False)["Jumlah_Kejadian"]
            .sum()
            .sort_values("Jumlah_Kejadian", ascending=False)
        )
        fig_kd = px.bar(
            k_detail.head(12).sort_values("Jumlah_Kejadian", ascending=True),
            x="Jumlah_Kejadian",
            y="Nama_Kabupaten",
            orientation="h",
            text_auto=",",
            title=f"Top 12 Kabupaten/Kota di {chosen_prov}",
            color_discrete_sequence=["#D97706"],
            labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Nama_Kabupaten": ""},
        )
        style_plotly(fig_kd, height=360, show_legend=False)
        st.plotly_chart(fig_kd, use_container_width=True)

# ── Bagian 3: Tabel Detail & Pencarian + Unduh CSV ────────────────────────────
with st.container(border=True):
    cs1, cs2 = st.columns([2, 1])
    cs1.markdown(f"**Tabel Rincian Kabupaten/Kota di {chosen_prov} ({year_range[0]}–{year_range[1]})**")
    search_kab = cs2.text_input("Cari Nama Kabupaten/Kota:", placeholder="Contoh: BOGOR")

    k_table = k_detail.copy()
    if search_kab.strip():
        k_table = k_table[k_table["Nama_Kabupaten"].str.contains(search_kab.strip().upper(), na=False, regex=False)]

    st.dataframe(k_table, use_container_width=True, hide_index=True)

    csv_bytes = k_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"Unduh Data {chosen_prov} (.csv)",
        data=csv_bytes,
        file_name=f"kejadian_bencana_{chosen_prov.lower().replace(' ', '_')}.csv",
        mime="text/csv",
    )
