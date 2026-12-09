"""
Data Preparation & Merging Pipeline
Proyek UAS Data Visualisasi:
Analisis Kejadian dan Dampak Bencana di Indonesia (2010-2024)
Sumber Data: Portal Data BNPB (https://data.bnpb.go.id/dataset/data-bencana-indonesia)
"""

from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "dataset"
CLEAN_DIR = ROOT_DIR / "data_clean"
INDIV_DIR = CLEAN_DIR / "individual_csv"

YEARS = [str(y) for y in range(2010, 2025)]

# 14 dataset BNPB 2010-2024 yang memiliki kunci identik: (JENIS BENCANA, Tahun)
DATASETS_2010_2024 = {
    "Jumlah_Kejadian": "jumlah-kejadian-bencana-menurut-jenis-bencana-tahun-2010-2024.xlsx",
    "Korban_Meninggal": "jumlah-korban-meninggal-dunia-akibat-bencana-tahun-2010-2024.xlsx",
    "Korban_Hilang": "jumlah-korban-hilang-akibat-bencana-tahun-2010-2024.xlsx",
    "Korban_Luka": "jumlah-korban-luka-akibat-bencana-tahun-2010-2024.xlsx",
    "Korban_Terdampak": "jumlah-korban-terdampak-akibat-bencana-tahun-2010-2024.xlsx",
    "Korban_Mengungsi": "jumlah-korban-mengungsi-akibat-bencana-tahun-2010-2024.xlsx",
    "Rumah_Rusak": "jumlah-rumah-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Rumah_Ibadat_Rusak": "jumlah-rumah-ibadat-yang-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Faskes_Rusak": "jumlah-fasilitas-pelayanan-kesehatan-yang-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Kantor_Rusak": "jumlah-kantor-yang-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Kios_Rusak": "jumlah-kios-atau-toko-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Jembatan_Rusak": "jumlah-jembatan-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Luas_Sawah_Rusak_Ha": "luas-sawah-yang-rusak-akibat-bencana-tahun-2010-2024.xlsx",
    "Luas_Lahan_Hutan_Rusak_Ha": "luas-lahan-kebun-dan-hutan-yang-rusak-akibat-bencana-tahun-2010-2024.xlsx",
}

# 10 dataset unik Provinsi x Jenis Bencana Tahun 2024
DATASETS_PROV_2024 = {
    "Jumlah_Kejadian": "jumlah-kejadian-bencana-menurut-provinsi-2024.xlsx",
    "Korban_Meninggal": "jumlah-korban-meninggal-dunia-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Korban_Hilang": "jumlah-korban-hilang-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Korban_Luka": "jumlah-korban-luka-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Korban_Terdampak": "jumlah-korban-terdampak-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Korban_Mengungsi": "jumlah-korban-mengungsi-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Rumah_Rusak": "jumlah-rumah-rusak-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Rumah_Ibadat_Rusak": "jumlah-rumah-ibadat-yang-rusak-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Kantor_Rusak": "jumlah-kantor-yang-rusak-akibat-bencana-menurut-provinsi-2024.xlsx",
    "Jembatan_Rusak": "jumlah-jembatan-rusak-akibat-bencana-menurut-provinsi-2024.xlsx",
}

DISASTER_TYPES = [
    "BANJIR",
    "CUACA EKSTREM",
    "ERUPSI GUNUNG API",
    "GELOMBANG PASANG DAN ABRASI",
    "GEMPABUMI",
    "KEBAKARAN HUTAN DAN LAHAN",
    "KEKERINGAN",
    "TANAH LONGSOR",
    "TSUNAMI",
]


def read_bnpb_sheet2(filepath: Path) -> pd.DataFrame:
    """Membaca sheet ke-2 (data utama) dari file Excel BNPB dengan melewati baris judul."""
    df = pd.read_excel(filepath, sheet_name=1, header=1)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def build_master_jenis_tahun() -> pd.DataFrame:
    """Menggabungkan 14 dataset BNPB 2010-2024 menurut Jenis Bencana dan Tahun."""
    merged = None
    for metric_name, filename in DATASETS_2010_2024.items():
        path = RAW_DIR / filename
        df = read_bnpb_sheet2(path)
        df = df.dropna(subset=["JENIS BENCANA"]).copy()
        df["JENIS BENCANA"] = df["JENIS BENCANA"].astype(str).str.strip().str.upper()

        year_cols = [c for c in df.columns if c in YEARS]
        # Simpan versi CSV individual yang bersih
        df_indiv = df[["JENIS BENCANA"] + year_cols].copy()
        df_indiv.to_csv(INDIV_DIR / f"{metric_name}_2010_2024.csv", index=False)

        # Unpivot (wide -> long)
        df_long = df_indiv.melt(
            id_vars=["JENIS BENCANA"],
            value_vars=year_cols,
            var_name="Tahun",
            value_name=metric_name,
        )
        df_long["Tahun"] = df_long["Tahun"].astype(int)
        df_long[metric_name] = pd.to_numeric(df_long[metric_name], errors="coerce").fillna(0)
        df_long = df_long.rename(columns={"JENIS BENCANA": "Jenis_Bencana"})

        if merged is None:
            merged = df_long
        else:
            merged = merged.merge(df_long, on=["Jenis_Bencana", "Tahun"], how="outer")

    # Pastikan tipe integer untuk variabel hitungan unit/orang, float untuk luas (Ha)
    int_cols = [
        c for c in merged.columns
        if c not in ("Jenis_Bencana", "Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha")
    ]
    for c in int_cols:
        merged[c] = merged[c].fillna(0).astype(int)
    for c in ("Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha"):
        merged[c] = merged[c].fillna(0.0).astype(float)

    # Fitur turunan (tetap memisahkan unit bangunan dan luas lahan)
    merged["Total_Korban_Jiwa"] = (
        merged["Korban_Meninggal"] + merged["Korban_Hilang"] + merged["Korban_Luka"]
    )
    merged["Total_Fasilitas_Umum_Rusak"] = (
        merged["Rumah_Ibadat_Rusak"]
        + merged["Faskes_Rusak"]
        + merged["Kantor_Rusak"]
        + merged["Kios_Rusak"]
        + merged["Jembatan_Rusak"]
    )
    merged["Total_Bangunan_Rusak"] = merged["Rumah_Rusak"] + merged["Total_Fasilitas_Umum_Rusak"]
    merged["Total_Luas_Lahan_Rusak_Ha"] = (
        merged["Luas_Sawah_Rusak_Ha"] + merged["Luas_Lahan_Hutan_Rusak_Ha"]
    )

    merged = merged.sort_values(["Tahun", "Jenis_Bencana"]).reset_index(drop=True)
    return merged


def build_master_provinsi_2010_2024() -> pd.DataFrame:
    """Membersihkan dan mengubah dataset kejadian provinsi 2010-2024 ke format long."""
    path = RAW_DIR / "jumlah-kejadian-bencana-menurut-provinsi-tahun-2010-2024.xlsx"
    df = read_bnpb_sheet2(path)
    df = df.dropna(subset=["Nama Provinsi", "Kode Wilayah Provinsi"]).copy()
    df["Kode_Provinsi"] = df["Kode Wilayah Provinsi"].astype(int).astype(str).str.zfill(2)
    df["Nama_Provinsi"] = df["Nama Provinsi"].astype(str).str.strip().str.upper()
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")

    year_cols = [c for c in df.columns if c in YEARS]
    df_clean_wide = df[["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"] + year_cols]
    df_clean_wide.to_csv(INDIV_DIR / "kejadian_provinsi_2010_2024_wide.csv", index=False)

    df_long = df_clean_wide.melt(
        id_vars=["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"],
        value_vars=year_cols,
        var_name="Tahun",
        value_name="Jumlah_Kejadian",
    )
    df_long["Tahun"] = df_long["Tahun"].astype(int)
    df_long["Jumlah_Kejadian"] = (
        pd.to_numeric(df_long["Jumlah_Kejadian"], errors="coerce").fillna(0).astype(int)
    )
    df_long = df_long.sort_values(["Tahun", "Kode_Provinsi"]).reset_index(drop=True)
    return df_long


def build_master_kabupaten_2010_2024(prov_map: dict[str, str]) -> pd.DataFrame:
    """Membersihkan dan mengubah dataset kejadian kabupaten/kota 2010-2024 ke format long."""
    path = RAW_DIR / "jumlah-kejadian-bencana-menurut-kabupaten-tahun-2010-2024 (1).xlsx"
    df = read_bnpb_sheet2(path)
    df = df.dropna(subset=["Nama Kabupaten/Kota", "Kode Wilayah Kabupaten / Kota"]).copy()
    df["Kode_Kabupaten"] = df["Kode Wilayah Kabupaten / Kota"].astype(int).astype(str).str.zfill(4)
    df["Kode_Provinsi"] = df["Kode_Kabupaten"].str[:2]
    df["Nama_Provinsi"] = df["Kode_Provinsi"].map(prov_map).fillna("TIDAK DIKETAHUI")
    df["Nama_Kabupaten"] = df["Nama Kabupaten/Kota"].astype(str).str.strip().str.upper()
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")

    year_cols = [c for c in df.columns if c in YEARS]
    df_clean_wide = df[
        ["Kode_Kabupaten", "Kode_Provinsi", "Nama_Provinsi", "Nama_Kabupaten", "Latitude", "Longitude"]
        + year_cols
    ]
    df_clean_wide.to_csv(INDIV_DIR / "kejadian_kabupaten_2010_2024_wide.csv", index=False)

    df_long = df_clean_wide.melt(
        id_vars=[
            "Kode_Kabupaten",
            "Kode_Provinsi",
            "Nama_Provinsi",
            "Nama_Kabupaten",
            "Latitude",
            "Longitude",
        ],
        value_vars=year_cols,
        var_name="Tahun",
        value_name="Jumlah_Kejadian",
    )
    df_long["Tahun"] = df_long["Tahun"].astype(int)
    df_long["Jumlah_Kejadian"] = (
        pd.to_numeric(df_long["Jumlah_Kejadian"], errors="coerce").fillna(0).astype(int)
    )
    df_long = df_long.sort_values(["Tahun", "Kode_Kabupaten"]).reset_index(drop=True)
    return df_long


def build_master_provinsi_jenis_2024() -> pd.DataFrame:
    """Menggabungkan 10 dataset Provinsi x Jenis Bencana Tahun 2024."""
    merged = None
    ref_geo = None
    for metric_name, filename in DATASETS_PROV_2024.items():
        path = RAW_DIR / filename
        df = read_bnpb_sheet2(path)
        df = df.dropna(subset=["Provinsi", "Kode Wilayah Provinsi"]).copy()
        df["Kode_Provinsi"] = df["Kode Wilayah Provinsi"].astype(int).astype(str).str.zfill(2)
        df["Nama_Provinsi"] = df["Provinsi"].astype(str).str.strip().str.upper()
        df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
        df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")
        if ref_geo is None:
            ref_geo = df[["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"]].drop_duplicates("Kode_Provinsi")

        # Hanya ambil 9 kolom jenis bencana resmi (abaikan kolom TOTAL jika ada)
        disaster_cols = [c for c in df.columns if c.upper() in DISASTER_TYPES]
        df_sub = df[["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"] + disaster_cols].copy()
        df_sub.to_csv(INDIV_DIR / f"{metric_name}_provinsi_2024.csv", index=False)

        df_long = df_sub.melt(
            id_vars=["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"],
            value_vars=disaster_cols,
            var_name="Jenis_Bencana",
            value_name=metric_name,
        )
        df_long["Jenis_Bencana"] = df_long["Jenis_Bencana"].astype(str).str.strip().str.upper()
        df_long[metric_name] = (
            pd.to_numeric(df_long[metric_name], errors="coerce").fillna(0).astype(int)
        )

        if merged is None:
            merged = df_long
        else:
            merged = merged.merge(
                df_long[["Kode_Provinsi", "Jenis_Bencana", metric_name]],
                on=["Kode_Provinsi", "Jenis_Bencana"],
                how="outer",
            )

    if ref_geo is not None:
        merged = merged.drop(columns=["Nama_Provinsi", "Latitude", "Longitude"]).merge(
            ref_geo, on="Kode_Provinsi", how="left"
        )

    for c in DATASETS_PROV_2024.keys():
        merged[c] = merged[c].fillna(0).astype(int)

    merged["Total_Korban_Jiwa"] = (
        merged["Korban_Meninggal"] + merged["Korban_Hilang"] + merged["Korban_Luka"]
    )
    merged["Total_Fasilitas_Umum_Rusak"] = (
        merged["Rumah_Ibadat_Rusak"] + merged["Kantor_Rusak"] + merged["Jembatan_Rusak"]
    )
    merged["Total_Bangunan_Rusak"] = merged["Rumah_Rusak"] + merged["Total_Fasilitas_Umum_Rusak"]
    merged = merged.sort_values(["Kode_Provinsi", "Jenis_Bencana"]).reset_index(drop=True)
    front_cols = ["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude", "Jenis_Bencana"]
    other_cols = [c for c in merged.columns if c not in front_cols]
    return merged[front_cols + other_cols]


def validate_outputs(
    df_jenis: pd.DataFrame,
    df_prov: pd.DataFrame,
    df_kab: pd.DataFrame,
    df_prov_2024: pd.DataFrame,
) -> None:
    """Memvalidasi integritas data akhir (nulls, duplikat kunci, koordinat, nilai negatif, dan anomali)."""
    checks = [
        ("master_bencana_jenis_tahun_2010_2024", df_jenis, ["Tahun", "Jenis_Bencana"]),
        ("master_kejadian_provinsi_2010_2024", df_prov, ["Tahun", "Kode_Provinsi"]),
        ("master_kejadian_kabupaten_2010_2024", df_kab, ["Tahun", "Kode_Kabupaten"]),
        ("master_provinsi_jenis_2024", df_prov_2024, ["Kode_Provinsi", "Jenis_Bencana"]),
    ]
    for name, df, keys in checks:
        assert int(df.isna().sum().sum()) == 0, f"{name} masih memiliki missing value!"
        assert int(df.duplicated(subset=keys).sum()) == 0, f"{name} memiliki duplikat kunci {keys}!"
        if "Latitude" in df.columns and "Longitude" in df.columns:
            assert df["Latitude"].between(-11.5, 6.5).all(), f"{name} memiliki Latitude di luar Indonesia!"
            assert df["Longitude"].between(94.5, 141.5).all(), f"{name} memiliki Longitude di luar Indonesia!"
        num_cols = [c for c in df.select_dtypes(include="number").columns if c not in ("Tahun", "Latitude", "Longitude")]
        for col in num_cols:
            assert (df[col] >= 0).all(), f"{name}.{col} memiliki nilai negatif!"

    # Catatan audit anomali sumber BNPB: Karhutla 2012
    k2012 = df_jenis.loc[
        (df_jenis["Tahun"] == 2012) & (df_jenis["Jenis_Bencana"] == "KEBAKARAN HUTAN DAN LAHAN"),
        "Luas_Lahan_Hutan_Rusak_Ha",
    ].sum()
    print(f"Validasi integritas lolos: 0 missing values, 0 duplikat kunci, koordinat valid.")
    print(
        f"Catatan audit BNPB: sel Karhutla 2012 = {k2012:,.1f} Ha "
        f"(99,3% total Karhutla; perlu verifikasi satuan sumber BNPB)."
    )


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    INDIV_DIR.mkdir(parents=True, exist_ok=True)

    df_jenis = build_master_jenis_tahun()
    df_prov = build_master_provinsi_2010_2024()
    prov_map = dict(zip(df_prov["Kode_Provinsi"], df_prov["Nama_Provinsi"]))
    df_kab = build_master_kabupaten_2010_2024(prov_map)
    df_prov_2024 = build_master_provinsi_jenis_2024()

    validate_outputs(df_jenis, df_prov, df_kab, df_prov_2024)

    df_jenis.to_csv(CLEAN_DIR / "master_bencana_jenis_tahun_2010_2024.csv", index=False)
    df_prov.to_csv(CLEAN_DIR / "master_kejadian_provinsi_2010_2024.csv", index=False)
    df_kab.to_csv(CLEAN_DIR / "master_kejadian_kabupaten_2010_2024.csv", index=False)
    df_prov_2024.to_csv(CLEAN_DIR / "master_provinsi_jenis_2024.csv", index=False)

    # Ekspor gabungan ke Excel (.xlsx) sesuai ketentuan Output Akhir
    excel_out = CLEAN_DIR / "Dataset_Final_Bencana_Indonesia_2010_2024.xlsx"
    with pd.ExcelWriter(excel_out, engine="openpyxl") as writer:
        df_jenis.to_excel(writer, sheet_name="Jenis_Tahun_2010_2024", index=False)
        df_prov.to_excel(writer, sheet_name="Provinsi_2010_2024", index=False)
        df_kab.to_excel(writer, sheet_name="Kabupaten_2010_2024", index=False)
        df_prov_2024.to_excel(writer, sheet_name="Provinsi_Jenis_2024", index=False)

    print("Berhasil menyiapkan dan menggabungkan dataset:")
    print(f"1. master_bencana_jenis_tahun_2010_2024.csv : {df_jenis.shape}")
    print(f"2. master_kejadian_provinsi_2010_2024.csv   : {df_prov.shape}")
    print(f"3. master_kejadian_kabupaten_2010_2024.csv  : {df_kab.shape}")
    print(f"4. master_provinsi_jenis_2024.csv           : {df_prov_2024.shape}")
    print(f"5. Dataset_Final_Bencana_Indonesia_2010_2024.xlsx tersimpan.")


if __name__ == "__main__":
    main()
