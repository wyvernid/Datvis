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
    filter_prov_2024,
    load_data,
    render_kpi_card,
    render_page_header,
    render_sidebar_filters,
    style_plotly,
)


df_jenis, df_prov, df_kab, df_prov24 = load_data()
year_range, selected_types, df_j_filt, df_p_filt, df_k_filt = render_sidebar_filters(df_jenis, df_prov, df_kab)
df_p24_filt = filter_prov_2024(df_prov24, selected_types)
has_2024 = year_range[0] <= 2024 <= year_range[1]

render_page_header(
    "Persebaran Geografis & Detail Wilayah",
    f"Periode {year_range[0]}–{year_range[1]} | 38 provinsi dan 510 kabupaten/kota",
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
        map_title = f"Peta Sebaran Titik Lokasi Representatif Kabupaten/Kota ({year_range[0]}–{year_range[1]})"
    elif map_mode == "Provinsi (2010–2024)":
        map_df = df_p_filt.groupby(
            ["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
        )["Jumlah_Kejadian"].sum()
        hover_col = "Nama_Provinsi"
        hover_extra = {"Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False}
        val_col = "Jumlah_Kejadian"
        max_sz = 38
        map_title = f"Peta Sebaran Titik Lokasi Representatif Provinsi ({year_range[0]}–{year_range[1]})"
    elif map_mode == "Dampak Provinsi (2024)":
        if not has_2024:
            st.warning(
                "Rentang tahun pada filter sidebar tidak mencakup tahun 2024. "
                "Mode ini tetap menampilkan data dampak provinsi tahun 2024 (tetap) sesuai jenis bencana terpilih."
            )
        map_df = df_p24_filt.groupby(
            ["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
        )[metric_24].sum()
        hover_col = "Nama_Provinsi"
        hover_extra = {metric_24: ":,", "Latitude": False, "Longitude": False}
        val_col = metric_24
        max_sz = 38
        type_suffix = selected_types[0] if len(selected_types) == 1 else f"{len(selected_types)} jenis"
        map_title = f"Peta Titik Lokasi Representatif: {metric_24.replace('_', ' ')} Provinsi 2024 ({type_suffix})"
    else:
        map_df = df_p_filt[df_p_filt["Jumlah_Kejadian"] > 0].sort_values("Tahun").copy()
        hover_col = "Nama_Provinsi"
        hover_extra = {"Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False}
        val_col = "Jumlah_Kejadian"
        max_sz = 38
        map_title = f"Animasi Peta Titik Lokasi Representatif Provinsi per Tahun ({year_range[0]}–{year_range[1]})"

    total_regions = len(map_df) if map_mode != "Animasi Provinsi per Tahun" else map_df["Nama_Provinsi"].nunique()
    if map_mode != "Animasi Provinsi per Tahun":
        map_df = map_df[map_df[val_col] > 0].copy()

    if map_df.empty:
        st.info("Tidak ada data wilayah dengan nilai lebih dari 0 untuk kombinasi filter saat ini.")
    else:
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
                range_color=(0, float(map_df[val_col].max())),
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
        fig_map.update_layout(margin=dict(l=0, r=0, t=48, b=20))
        min_v = int(map_df[val_col].min())
        med_v = int(map_df[val_col].median())
        max_v = int(map_df[val_col].max())
        zero_omitted = max(0, total_regions - len(map_df)) if map_mode != "Animasi Provinsi per Tahun" else 0
        st.plotly_chart(fig_map, use_container_width=True)
        st.markdown(
            f"""
            <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px;
                        background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:8px 14px; font-size:0.82rem; color:#334155;">
                <div style="display:flex; align-items:center; gap:14px;">
                    <strong>Legenda Ukuran Titik:</strong>
                    <span style="display:inline-flex; align-items:center; gap:5px;">
                        <svg width="14" height="14"><circle cx="7" cy="7" r="4" fill="#F97316" fill-opacity="0.82" stroke="#0F172A" stroke-width="1"/></svg>
                        {min_v:,}
                    </span>
                    <span style="display:inline-flex; align-items:center; gap:5px;">
                        <svg width="22" height="22"><circle cx="11" cy="11" r="8" fill="#DC2626" fill-opacity="0.82" stroke="#0F172A" stroke-width="1"/></svg>
                        {med_v:,}
                    </span>
                    <span style="display:inline-flex; align-items:center; gap:5px;">
                        <svg width="30" height="30"><circle cx="15" cy="15" r="13" fill="#450A0A" fill-opacity="0.82" stroke="#0F172A" stroke-width="1"/></svg>
                        {max_v:,}
                    </span>
                    <span style="color:#64748B;">(Nilai 0 disembunyikan: {zero_omitted} wilayah)</span>
                </div>
                <div style="color:#475569;">Titik koordinat representatif (bukan batas wilayah administrasi).</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

# ── Bagian 2: Drill-Down Detail Provinsi -> Kabupaten/Kota ────────────────────
st.markdown("<div class='section-title'>Drill-Down Detail Wilayah: Provinsi ke Kabupaten/Kota</div>", unsafe_allow_html=True)

prov_list = sorted(df_p_filt["Nama_Provinsi"].unique())
default_idx = prov_list.index("JAWA BARAT") if "JAWA BARAT" in prov_list else 0
chosen_prov = st.selectbox("Pilih Provinsi:", prov_list, index=default_idx)

p_sub = df_p_filt[df_p_filt["Nama_Provinsi"] == chosen_prov]
k_sub = df_k_filt[df_k_filt["Nama_Provinsi"] == chosen_prov]
p24_sub = df_p24_filt[df_p24_filt["Nama_Provinsi"] == chosen_prov]

if not has_2024:
    st.warning("Rentang tahun tidak mencakup 2024 — 3 kartu dampak di kanan tetap menggunakan Data tahun 2024 (tetap).")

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
        "Meninggal — Data tahun 2024 (tetap)",
        f"{int(p24_sub['Korban_Meninggal'].sum()):,}",
        f"Hilang: {int(p24_sub['Korban_Hilang'].sum()):,} | Luka: {int(p24_sub['Korban_Luka'].sum()):,}",
        accent="#DC2626",
    )
with pk3:
    render_kpi_card(
        "Mengungsi — Data tahun 2024 (tetap)",
        f"{int(p24_sub['Korban_Mengungsi'].sum()):,}",
        f"Terdampak: {int(p24_sub['Korban_Terdampak'].sum()):,}",
        accent="#0D9488",
    )
with pk4:
    render_kpi_card(
        "Rumah Rusak — Data tahun 2024 (tetap)",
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
            .sort_values(["Jumlah_Kejadian", "Nama_Kabupaten"], ascending=[False, True])
            .reset_index(drop=True)
        )
        k_detail.insert(0, "Peringkat", range(1, len(k_detail) + 1))
        k_detail["Periode_Analisis"] = f"{year_range[0]}–{year_range[1]}"
        fig_kd = px.bar(
            k_detail.head(12).sort_values("Jumlah_Kejadian", ascending=True),
            x="Jumlah_Kejadian",
            y="Nama_Kabupaten",
            orientation="h",
            text_auto=",",
            title=f"Top 12 Kabupaten/Kota di {chosen_prov} ({year_range[0]}–{year_range[1]})",
            color_discrete_sequence=["#D97706"],
            labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Nama_Kabupaten": ""},
        )
        style_plotly(fig_kd, height=360, show_legend=False)
        st.plotly_chart(fig_kd, use_container_width=True)

# ── Bagian 3: Tabel Detail & Pencarian + Unduh CSV ────────────────────────────
with st.container(border=True):
    cs1, cs2 = st.columns([2, 1])
    cs1.markdown(f"**Tabel Rincian Kabupaten/Kota di {chosen_prov} ({year_range[0]}–{year_range[1]})**")
    cs1.caption("Nilai pada tabel merupakan total akumulasi kejadian selama periode tahun terpilih pada filter sidebar.")
    search_kab = cs2.text_input("Cari Nama Kabupaten/Kota:", placeholder="Contoh: BOGOR")

    k_table = k_detail.copy()
    if search_kab.strip():
        k_table = k_table[k_table["Nama_Kabupaten"].str.contains(search_kab.strip().upper(), na=False, regex=False)]

    if k_table.empty:
        st.info(f"Tidak ditemukan kabupaten/kota yang cocok dengan '{search_kab.strip()}' di {chosen_prov} pada periode {year_range[0]}–{year_range[1]}.")
    else:
        st.dataframe(k_table, use_container_width=True, hide_index=True)

    total_tbl_kejadian = int(k_table["Jumlah_Kejadian"].sum()) if not k_table.empty else 0
    csv_bytes = k_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"Unduh Data {chosen_prov} ({total_tbl_kejadian:,} kejadian, {year_range[0]}–{year_range[1]}) [.csv]",
        data=csv_bytes,
        file_name=f"kejadian_{chosen_prov.lower().replace(' ', '_')}_{year_range[0]}_{year_range[1]}_total_{total_tbl_kejadian}.csv",
        mime="text/csv",
        disabled=k_table.empty,
    )
