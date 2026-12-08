"""
Halaman 2: Analysis
Pemilihan grafik mengikuti kerangka materi "Data dan Jenis Grafik" dan
mempertahankan warna konsisten per jenis bencana (DISASTER_COLORS):
- Perbandingan kategori        -> Bar chart
- Tren waktu                   -> Line chart
- Distribusi / sebaran         -> Histogram, Box plot & Binning
- Hubungan dua variabel        -> Scatter plot
- Korelasi banyak variabel     -> Heatmap (matriks korelasi)
"""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from utils import (
    BAR_COLOR,
    DISASTER_COLORS,
    HIGHLIGHT_COLOR,
    load_data,
    render_page_header,
    render_sidebar_filters,
    style_plotly,
)


df_jenis, df_prov, df_kab, df_prov24 = load_data()
year_range, selected_types, df_j_filt, df_p_filt, df_k_filt = render_sidebar_filters(df_jenis, df_prov, df_kab)

render_page_header(
    "Analysis: Pola Kejadian, Korban, Infrastruktur, Sebaran & Korelasi",
    f"Eksplorasi mendalam periode {year_range[0]}–{year_range[1]} dengan pewarnaan jenis bencana yang konsisten.",
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Peringkat & Tren Jenis Bencana",
    "Dampak Korban & Infrastruktur",
    "Peringkat Provinsi & Kabupaten",
    "Distribusi Kabupaten/Kota",
    "Korelasi & Hubungan (Provinsi 2024)",
])

METRIC_LABELS = {
    "Jumlah_Kejadian": "Jumlah Kejadian (kejadian)",
    "Korban_Meninggal": "Korban Meninggal (jiwa)",
    "Korban_Hilang": "Korban Hilang (jiwa)",
    "Korban_Luka": "Korban Luka (jiwa)",
    "Korban_Mengungsi": "Korban Mengungsi (jiwa)",
    "Korban_Terdampak": "Korban Terdampak (jiwa)",
    "Rumah_Rusak": "Rumah Rusak (unit)",
    "Total_Fasilitas_Umum_Rusak": "Fasilitas Umum Rusak (unit)",
}

# ── TAB 1: Bar (peringkat) + Line (tren) dengan warna konsisten DISASTER_COLORS ─
with tab1:
    c1, c2 = st.columns([1, 1.35])
    with c1:
        with st.container(border=True):
            metric_choice = st.selectbox(
                "Pilih Indikator Peringkat:",
                list(METRIC_LABELS.keys()),
                format_func=lambda x: METRIC_LABELS[x],
            )
            agg_type = (
                df_j_filt.groupby("Jenis_Bencana", as_index=False)[metric_choice]
                .sum()
                .sort_values(metric_choice, ascending=True)
            )
            fig_rank = px.bar(
                agg_type,
                x=metric_choice,
                y="Jenis_Bencana",
                orientation="h",
                text_auto=",",
                color="Jenis_Bencana",
                color_discrete_map=DISASTER_COLORS,
                title=f"Peringkat Jenis Bencana: {METRIC_LABELS[metric_choice]}",
                labels={metric_choice: METRIC_LABELS[metric_choice], "Jenis_Bencana": ""},
            )
            style_plotly(fig_rank, height=430, show_legend=False)
            st.plotly_chart(fig_rank, use_container_width=True)

    with c2:
        with st.container(border=True):
            ranked_types = (
                df_j_filt.groupby("Jenis_Bencana")["Jumlah_Kejadian"].sum().sort_values(ascending=False).index.tolist()
            )
            line_types = st.multiselect(
                "Jenis bencana yang dibandingkan (maks. 4 disarankan):",
                options=ranked_types,
                default=ranked_types[:4],
            )
            line_df = df_j_filt[df_j_filt["Jenis_Bencana"].isin(line_types)]
            if line_df.empty:
                st.info("Pilih minimal satu jenis bencana untuk menampilkan tren.")
            else:
                fig_mline = px.line(
                    line_df,
                    x="Tahun",
                    y="Jumlah_Kejadian",
                    color="Jenis_Bencana",
                    markers=True,
                    color_discrete_map=DISASTER_COLORS,
                    title="Perbandingan Tren Tahunan Menurut Jenis Bencana",
                    labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Jenis_Bencana": "Jenis Bencana"},
                )
                fig_mline.update_xaxes(dtick=1)
                fig_mline.update_yaxes(rangemode="tozero")
                style_plotly(fig_mline, height=430, show_legend=True)
                st.plotly_chart(fig_mline, use_container_width=True)

# ── TAB 2: Dampak Korban & Kerusakan Infrastruktur ────────────────────────────
with tab2:
    st.info(
        "Prinsip Akurasi Skala: korban meninggal/hilang (ribuan) dipisahkan dari korban terdampak/mengungsi (jutaan), "
        "serta kerusakan bangunan (satuan unit) dipisahkan dari kerusakan lahan/sawah (satuan Hektar)."
    )

    col_v1, col_v2 = st.columns(2)
    victims_agg = df_j_filt.groupby("Jenis_Bencana", as_index=False)[
        ["Korban_Meninggal", "Korban_Hilang", "Korban_Luka", "Korban_Mengungsi", "Korban_Terdampak"]
    ].sum().sort_values("Korban_Meninggal", ascending=True)

    with col_v1:
        with st.container(border=True):
            v_melt1 = victims_agg.melt(
                id_vars="Jenis_Bencana",
                value_vars=["Korban_Meninggal", "Korban_Hilang"],
                var_name="Kategori",
                value_name="Jiwa",
            )
            v_melt1["Kategori"] = v_melt1["Kategori"].str.replace("Korban_", "")
            fig_v1 = px.bar(
                v_melt1,
                x="Jiwa",
                y="Jenis_Bencana",
                color="Kategori",
                orientation="h",
                title="Korban Meninggal & Hilang (Jiwa)",
                color_discrete_map={"Meninggal": "#DC2626", "Hilang": "#D97706"},
                labels={"Jiwa": "Korban (jiwa)", "Jenis_Bencana": ""},
            )
            style_plotly(fig_v1, height=400, show_legend=True)
            st.plotly_chart(fig_v1, use_container_width=True)

    with col_v2:
        with st.container(border=True):
            v_melt2 = victims_agg.melt(
                id_vars="Jenis_Bencana",
                value_vars=["Korban_Terdampak", "Korban_Mengungsi"],
                var_name="Kategori",
                value_name="Jiwa",
            )
            v_melt2["Kategori"] = v_melt2["Kategori"].str.replace("Korban_", "")
            fig_v2 = px.bar(
                v_melt2,
                x="Jiwa",
                y="Jenis_Bencana",
                color="Kategori",
                barmode="group",
                orientation="h",
                title="Korban Terdampak & Mengungsi (Jiwa)",
                color_discrete_map={"Terdampak": "#1D4ED8", "Mengungsi": "#0D9488"},
                labels={"Jiwa": "Korban (jiwa)", "Jenis_Bencana": ""},
            )
            style_plotly(fig_v2, height=400, show_legend=True)
            st.plotly_chart(fig_v2, use_container_width=True)

    col_i1, col_i2 = st.columns(2)
    with col_i1:
        with st.container(border=True):
            fasum_cols = ["Rumah_Ibadat_Rusak", "Kios_Rusak", "Jembatan_Rusak", "Kantor_Rusak", "Faskes_Rusak"]
            fasum_totals = df_j_filt[fasum_cols].sum().reset_index()
            fasum_totals.columns = ["Jenis_Fasilitas", "Jumlah_Unit"]
            fasum_totals["Jenis_Fasilitas"] = (
                fasum_totals["Jenis_Fasilitas"].str.replace("_Rusak", "").str.replace("_", " ")
            )
            fasum_totals = fasum_totals.sort_values("Jumlah_Unit", ascending=True)

            fig_fas = px.bar(
                fasum_totals,
                x="Jumlah_Unit",
                y="Jenis_Fasilitas",
                orientation="h",
                text_auto=",",
                title="Rincian Fasilitas Umum Rusak (Satuan: Unit)",
                color_discrete_sequence=[BAR_COLOR],
                labels={"Jumlah_Unit": "Jumlah (unit)", "Jenis_Fasilitas": ""},
            )
            style_plotly(fig_fas, height=380, show_legend=False)
            st.plotly_chart(fig_fas, use_container_width=True)

    with col_i2:
        with st.container(border=True):
            lahan = df_j_filt.groupby("Jenis_Bencana", as_index=False)[
                ["Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha"]
            ].sum()
            lahan_melt = lahan.melt(id_vars="Jenis_Bencana", var_name="Kategori_Lahan", value_name="Luas_Ha")
            lahan_melt["Kategori_Lahan"] = lahan_melt["Kategori_Lahan"].map(
                {"Luas_Sawah_Rusak_Ha": "Sawah", "Luas_Lahan_Hutan_Rusak_Ha": "Lahan/Kebun/Hutan"}
            )
            use_log_lahan = st.checkbox(
                "Skala logaritmik (karhutla jauh lebih besar dari jenis lain)", value=False, key="log_lahan"
            )
            fig_lahan = px.bar(
                lahan_melt,
                x="Luas_Ha",
                y="Jenis_Bencana",
                color="Kategori_Lahan",
                orientation="h",
                log_x=use_log_lahan,
                title="Kerusakan Sawah & Lahan/Kebun/Hutan (Satuan: Hektar)"
                + (" - skala log" if use_log_lahan else ""),
                color_discrete_map={"Lahan/Kebun/Hutan": "#15803D", "Sawah": "#CA8A04"},
                labels={"Luas_Ha": "Luas (Ha)", "Jenis_Bencana": "", "Kategori_Lahan": "Kategori"},
            )
            style_plotly(fig_lahan, height=350, show_legend=True)
            st.plotly_chart(fig_lahan, use_container_width=True)

# ── TAB 3: Peringkat Provinsi & Kabupaten/Kota (Bar, maks. 15 kategori) ───────
with tab3:
    st.caption(
        "Catatan: data provinsi dan kabupaten/kota dari BNPB tidak dipisah menurut jenis bencana, "
        "sehingga filter jenis bencana tidak memengaruhi tab ini. Angka adalah jumlah kejadian mentah "
        "(belum dinormalisasi per jumlah penduduk atau luas wilayah)."
    )
    top_n = st.slider("Jumlah Wilayah Teratas yang Ditampilkan (Top N):", min_value=5, max_value=15, value=10)
    col_p, col_k = st.columns(2)

    with col_p:
        with st.container(border=True):
            top_p = (
                df_p_filt.groupby("Nama_Provinsi", as_index=False)["Jumlah_Kejadian"]
                .sum()
                .nlargest(top_n, "Jumlah_Kejadian")
                .sort_values("Jumlah_Kejadian", ascending=True)
            )
            fig_p = px.bar(
                top_p,
                x="Jumlah_Kejadian",
                y="Nama_Provinsi",
                orientation="h",
                text_auto=",",
                title=f"Top {top_n} Provinsi Kejadian Bencana ({year_range[0]}–{year_range[1]})",
                color_discrete_sequence=[BAR_COLOR],
                labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Nama_Provinsi": ""},
            )
            style_plotly(fig_p, height=max(380, top_n * 30), show_legend=False)
            st.plotly_chart(fig_p, use_container_width=True)

    with col_k:
        with st.container(border=True):
            top_k = (
                df_k_filt.groupby(["Nama_Kabupaten", "Nama_Provinsi"], as_index=False)["Jumlah_Kejadian"]
                .sum()
                .nlargest(top_n, "Jumlah_Kejadian")
                .sort_values("Jumlah_Kejadian", ascending=True)
            )
            top_k["Label"] = top_k["Nama_Kabupaten"] + " (" + top_k["Nama_Provinsi"] + ")"
            fig_k = px.bar(
                top_k,
                x="Jumlah_Kejadian",
                y="Label",
                orientation="h",
                text_auto=",",
                title=f"Top {top_n} Kabupaten/Kota Kejadian Bencana ({year_range[0]}–{year_range[1]})",
                color_discrete_sequence=["#D97706"],
                labels={"Jumlah_Kejadian": "Jumlah Kejadian (kejadian)", "Label": ""},
            )
            style_plotly(fig_k, height=max(380, top_n * 30), show_legend=False)
            st.plotly_chart(fig_k, use_container_width=True)

# ── TAB 4: Distribusi (Histogram + Box plot + Binning) ────────────────────────
with tab4:
    st.caption(
        "Pertanyaan: seberapa merata kejadian bencana antar kabupaten/kota? "
        "Histogram menunjukkan bentuk sebaran, box plot membandingkan sebaran antar provinsi."
    )
    kab_total = (
        df_k_filt.groupby(["Kode_Kabupaten", "Nama_Kabupaten", "Nama_Provinsi"], as_index=False)["Jumlah_Kejadian"].sum()
    )
    kab_total = kab_total[kab_total["Jumlah_Kejadian"] > 0]

    if kab_total.empty:
        st.info("Tidak ada data kabupaten/kota pada rentang tahun terpilih.")
    else:
        d1, d2 = st.columns(2)
        with d1:
            with st.container(border=True):
                n_bins = st.slider("Jumlah interval (bin) histogram:", min_value=10, max_value=60, value=30)
                fig_hist = px.histogram(
                    kab_total,
                    x="Jumlah_Kejadian",
                    nbins=n_bins,
                    title=f"Distribusi Total Kejadian per Kabupaten/Kota ({year_range[0]}–{year_range[1]})",
                    labels={"Jumlah_Kejadian": "Total kejadian per kab/kota (kejadian)"},
                    color_discrete_sequence=[BAR_COLOR],
                )
                med = kab_total["Jumlah_Kejadian"].median()
                fig_hist.add_vline(
                    x=med, line_dash="dash", line_color=HIGHLIGHT_COLOR,
                    annotation_text=f"Median: {med:,.0f}", annotation_position="top right",
                )
                fig_hist.update_yaxes(title_text="Jumlah kabupaten/kota")
                fig_hist.update_layout(bargap=0.05)
                style_plotly(fig_hist, height=400, show_legend=False)
                st.plotly_chart(fig_hist, use_container_width=True)

        with d2:
            with st.container(border=True):
                n_prov_box = st.slider("Jumlah provinsi pada box plot (berdasarkan jumlah kab/kota):", 3, 10, 6)
                biggest = (
                    kab_total.groupby("Nama_Provinsi")["Kode_Kabupaten"].nunique().nlargest(n_prov_box).index.tolist()
                )
                box_df = kab_total[kab_total["Nama_Provinsi"].isin(biggest)]
                log_box = st.checkbox("Skala logaritmik sumbu Y", value=True, key="log_box")
                fig_box = px.box(
                    box_df,
                    x="Nama_Provinsi",
                    y="Jumlah_Kejadian",
                    points="outliers",
                    log_y=log_box,
                    hover_name="Nama_Kabupaten",
                    title="Sebaran Total Kejadian per Kab/Kota di Provinsi dengan Kab/Kota Terbanyak",
                    labels={"Jumlah_Kejadian": "Total kejadian (kejadian)", "Nama_Provinsi": ""},
                    color_discrete_sequence=[BAR_COLOR],
                )
                style_plotly(fig_box, height=400, show_legend=False)
                st.plotly_chart(fig_box, use_container_width=True)

        with st.container(border=True):
            bin_edges = [0, 50, 100, 250, 500, np.inf]
            bin_labels = ["1–50", "51–100", "101–250", "251–500", "> 500"]
            kab_total["Kelas"] = pd.cut(kab_total["Jumlah_Kejadian"], bins=bin_edges, labels=bin_labels, include_lowest=True)
            bin_count = kab_total["Kelas"].value_counts().reindex(bin_labels).reset_index()
            bin_count.columns = ["Kelas", "Jumlah_Kab_Kota"]
            top10 = max(1, int(len(kab_total) * 0.10))
            share10 = kab_total.nlargest(top10, "Jumlah_Kejadian")["Jumlah_Kejadian"].sum() / kab_total["Jumlah_Kejadian"].sum()
            fig_bin = px.bar(
                bin_count,
                x="Kelas",
                y="Jumlah_Kab_Kota",
                text_auto=True,
                title="Jumlah Kab/Kota per Kelas Total Kejadian (binning interval tetap)",
                labels={"Kelas": "Total kejadian per kab/kota (kejadian)", "Jumlah_Kab_Kota": "Jumlah kab/kota"},
                color_discrete_sequence=[BAR_COLOR],
            )
            style_plotly(fig_bin, height=330, show_legend=False)
            st.plotly_chart(fig_bin, use_container_width=True)
            st.caption(
                f"10% kab/kota teratas ({top10} wilayah) menyumbang {share10:.0%} dari total kejadian pada rentang tahun terpilih."
            )

# ── TAB 5: Heatmap korelasi + Scatter plot (Provinsi 2024) ────────────────────
with tab5:
    st.caption(
        "Data: 38 provinsi, tahun 2024. 'Fasilitas Umum Rusak' pada dataset provinsi 2024 hanya mencakup "
        "rumah ibadat, kantor, dan jembatan (faskes & kios tidak tersedia pada dataset ini)."
    )
    CORR_COLS = {
        "Jumlah_Kejadian": "Kejadian",
        "Korban_Meninggal": "Meninggal",
        "Korban_Hilang": "Hilang",
        "Korban_Luka": "Luka",
        "Korban_Terdampak": "Terdampak",
        "Korban_Mengungsi": "Mengungsi",
        "Rumah_Rusak": "Rumah Rusak",
        "Total_Fasilitas_Umum_Rusak": "Fasum Rusak",
    }

    all_types_24 = sorted(df_prov24["Jenis_Bencana"].unique())
    jenis_24 = st.selectbox("Filter Jenis Bencana (2024):", ["SEMUA JENIS"] + all_types_24)
    d24 = df_prov24 if jenis_24 == "SEMUA JENIS" else df_prov24[df_prov24["Jenis_Bencana"] == jenis_24]
    d24_agg = d24.groupby("Nama_Provinsi", as_index=False)[list(CORR_COLS.keys())].sum()

    h_col, s_col = st.columns(2)

    with h_col:
        with st.container(border=True):
            corr_method = st.radio(
                "Metode korelasi:",
                ["spearman", "pearson"],
                format_func=lambda m: "Spearman (tahan outlier)" if m == "spearman" else "Pearson (linear)",
                horizontal=True,
            )
            corr = d24_agg[list(CORR_COLS.keys())].rename(columns=CORR_COLS).corr(method=corr_method)
            fig_corr = px.imshow(
                corr,
                text_auto=".2f",
                zmin=-1,
                zmax=1,
                color_continuous_scale="RdYlGn",
                aspect="auto",
                title=f"Matriks Korelasi {corr_method.capitalize()} Antar Indikator (38 Provinsi, 2024)",
                labels=dict(color="Koefisien (r)"),
            )
            style_plotly(fig_corr, height=470, show_legend=True)
            st.plotly_chart(fig_corr, use_container_width=True)
            st.caption("Hijau = korelasi positif, merah = negatif, kuning = lemah. Korelasi tidak membuktikan sebab-akibat.")

    with s_col:
        with st.container(border=True):
            sc1, sc2, sc3 = st.columns([1, 1, 0.8])
            x_var = sc1.selectbox("Sumbu X:", list(CORR_COLS.keys()), index=0, format_func=lambda x: CORR_COLS[x])
            y_opts = [c for c in CORR_COLS if c != x_var]
            y_default = y_opts.index("Rumah_Rusak") if "Rumah_Rusak" in y_opts else 0
            y_var = sc2.selectbox("Sumbu Y:", y_opts, index=y_default, format_func=lambda x: CORR_COLS[x])
            use_log = sc3.checkbox("Skala log (X & Y)", value=True)

            plot_df = d24_agg.copy()
            if use_log:
                plot_df = plot_df[(plot_df[x_var] > 0) & (plot_df[y_var] > 0)].copy()

            r_val = plot_df[x_var].corr(plot_df[y_var], method=corr_method)
            r_txt = f"{r_val:.3f}" if not np.isnan(r_val) else "N/A"
            label_df = plot_df.nlargest(5, y_var)
            plot_df["Label"] = np.where(plot_df["Nama_Provinsi"].isin(label_df["Nama_Provinsi"]), plot_df["Nama_Provinsi"], "")

            scatter_color = DISASTER_COLORS.get(jenis_24, BAR_COLOR) if jenis_24 != "SEMUA JENIS" else BAR_COLOR
            fig_sc = px.scatter(
                plot_df,
                x=x_var,
                y=y_var,
                hover_name="Nama_Provinsi",
                text="Label",
                log_x=use_log,
                log_y=use_log,
                title=f"{CORR_COLS[x_var]} vs {CORR_COLS[y_var]} per Provinsi (2024)",
                labels={x_var: METRIC_LABELS.get(x_var, CORR_COLS[x_var]), y_var: METRIC_LABELS.get(y_var, CORR_COLS[y_var])},
                color_discrete_sequence=[scatter_color],
            )
            fig_sc.update_traces(
                textposition="top center",
                textfont=dict(size=10, color="#0F172A"),
                marker=dict(size=10, opacity=0.85, line=dict(width=1.0, color="#0F172A")),
            )
            style_plotly(fig_sc, height=470, show_legend=False)
            st.plotly_chart(fig_sc, use_container_width=True)
            st.caption(f"Korelasi {corr_method.capitalize()}: r = {r_txt} (n = {len(plot_df)} provinsi).")
