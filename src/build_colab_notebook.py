"""
Generator Notebook Google Colab:
01_Data_Preparation_and_EDA.ipynb
Mencakup Tahap 1 s.d. Tahap 4, Tahap 6 (Geospatial), Tahap 8 (Storytelling),
Tahap 9 (Etika Visualisasi), dan Tahap 10 (Big Data Perspective).

Seluruh kode dipecah menjadi sel-sel modular sesuai fungsinya dan bebas emoji.
"""

from pathlib import Path
import nbformat as nbf


ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATHS = [
    ROOT_DIR / "notebooks" / "01_Data_Preparation_and_EDA.ipynb",
    ROOT_DIR / "collab" / "01_Data_Preparation_and_EDA.ipynb",
]


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def build_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # ── Header ────────────────────────────────────────────────────────────────
    cells.append(md("""
# Project UAS Data Visualisasi — From Data to Decision
## Analisis Kejadian dan Dampak Bencana di Indonesia Berdasarkan Jenis Bencana, Korban, dan Kerusakan Infrastruktur (2010–2024)

**Sumber Data:** Portal Data BNPB — Data Bencana Indonesia ([data.bnpb.go.id](https://data.bnpb.go.id/dataset/data-bencana-indonesia))  
**Alur Proyek:** `Problem -> Data -> Preparation -> Visualization -> Dashboard -> Storytelling -> Decision`

**Petunjuk Menjalankan di Google Colab:**
1. Simpan folder `dataset/` (berisi file `.xlsx` dari Portal Data BNPB) di Google Drive Anda atau upload ke session Colab (`/content/dataset/`).
2. Jalankan sel **Setup & Deteksi Path Otomatis** di bawah. Notebook akan otomatis mendeteksi folder `dataset` baik di `/content/` maupun di Google Drive (`/content/drive/MyDrive/`).
3. Jika folder `dataset` berada di lokasi khusus di Google Drive, Anda dapat mengisi variabel `CUSTOM_DATASET_DIR` pada sel Setup.
"""))

    # ── Import Library & Setup ────────────────────────────────────────────────
    cells.append(md("## Import Library & Konfigurasi Visualisasi"))
    cells.append(code("""
import os
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import plotly.express as px

# Konfigurasi gaya grafik & palet terbatas 4 warna konsisten (Prinsip Dasar Visualisasi)
COLOR_PRIMARY = "#1B365D"   # Deep Navy: Kejadian & fokus utama
COLOR_CRITICAL = "#B91C1C"  # Crimson Red: Korban meninggal/hilang & risiko kritis
COLOR_ACCENT = "#D97706"    # Amber/Ochre: Infrastruktur, mengungsi, sorotan sekunder
COLOR_MUTED = "#94A3B8"     # Cool Slate: Kategori konteks/minor
HIGH_CONTRAST_SEQ = ["#F59E0B", "#EA580C", "#DC2626", "#991B1B", "#450A0A"]

plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
sns.set_theme(style="whitegrid")

print("Library dan palet warna konsisten berhasil dimuat.")
"""))

    # ── Deteksi Environment & Path Dataset ────────────────────────────────────
    cells.append(md("### Deteksi Environment & Path Folder `dataset`"))
    cells.append(code("""
# Opsional: isi jika folder dataset Anda berada di path tertentu pada Google Drive
CUSTOM_DATASET_DIR = ""

IN_COLAB = "COLAB_GPU" in os.environ or os.path.exists("/content")

def find_dataset_dir() -> Path:
    if CUSTOM_DATASET_DIR:
        p = Path(CUSTOM_DATASET_DIR)
        if p.exists():
            return p
        raise FileNotFoundError(f"CUSTOM_DATASET_DIR tidak ditemukan: {p}")

    if IN_COLAB:
        # Cek di /content/dataset terlebih dahulu
        content_ds = Path("/content/dataset")
        if content_ds.is_dir() and (content_ds / "jumlah-kejadian-bencana-menurut-jenis-bencana-tahun-2010-2024.xlsx").exists():
            return content_ds

        # Mount Google Drive bila belum termount, lalu cari folder 'dataset' (huruf kecil)
        if not Path("/content/drive/MyDrive").exists():
            from google.colab import drive
            drive.mount("/content/drive")

        mydrive = Path("/content/drive/MyDrive")
        anchor_file = "jumlah-kejadian-bencana-menurut-jenis-bencana-tahun-2010-2024.xlsx"
        for candidate in sorted(mydrive.glob("**/dataset")):
            if candidate.is_dir() and (candidate / anchor_file).exists():
                return candidate

        raise FileNotFoundError(
            "Folder 'dataset' berisi file BNPB tidak ditemukan di /content/dataset maupun /content/drive/MyDrive/. "
            "Silakan pastikan folder bernama 'dataset' (huruf kecil) atau isi CUSTOM_DATASET_DIR."
        )
    else:
        cwd = Path.cwd()
        base = cwd.parent if cwd.name in ("notebooks", "collab") else cwd
        local_ds = base / "dataset"
        if local_ds.exists():
            return local_ds
        raise FileNotFoundError(f"Folder 'dataset' tidak ditemukan di {base}")

RAW_DIR = find_dataset_dir()
BASE_DIR = RAW_DIR.parent
CLEAN_DIR = BASE_DIR / "data_clean"
INDIV_DIR = CLEAN_DIR / "individual_csv"
FIG_DIR = BASE_DIR / "docs" / "figures"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
INDIV_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

print(f"Environment : {'Google Colab' if IN_COLAB else 'Lokal'}")
print(f"RAW_DIR     : {RAW_DIR} (jumlah xlsx: {len(list(RAW_DIR.glob('*.xlsx')))})")
print(f"CLEAN_DIR   : {CLEAN_DIR}")
"""))

    # ── Problem Understanding ─────────────────────────────────────────────────
    cells.append(md("""
---
## Problem Understanding

### Latar Belakang & Permasalahan
Indonesia merupakan negara kepulauan yang berada pada pertemuan lempeng tektonik aktif serta memiliki iklim tropis dengan curah hujan tinggi, sehingga sangat rentan terhadap bencana geologi maupun hidrometeorologi. Selama periode 2010–2024, ribuan kejadian bencana tercatat oleh Badan Nasional Penanggulangan Bencana (BNPB) yang berdampak langsung pada korban jiwa, pengungsian, kerusakan bangunan, dan kerusakan lahan produktif.

### Tujuan & Pengguna Dashboard
- **Tujuan:** Menganalisis pola kejadian bencana di Indonesia (2010–2024) serta dampaknya terhadap korban manusia dan kerusakan infrastruktur guna mendukung pengambilan keputusan mitigasi bencana.
- **Pengguna Target:** Pengambil kebijakan (BNPB/BPBD), perencana tata ruang daerah, peneliti kebencanaan, dan masyarakat umum.

### Pertanyaan Analitik
1. Bagaimana tren jumlah kejadian bencana di Indonesia selama periode 2010–2024?
2. Jenis bencana apa yang paling sering terjadi di Indonesia?
3. Provinsi dan kabupaten/kota mana yang memiliki jumlah kejadian bencana tertinggi?
4. Bagaimana perbandingan jumlah korban meninggal, hilang, luka-luka, terdampak, dan mengungsi berdasarkan kejadian bencana?
5. Jenis bencana apa yang menimbulkan dampak korban manusia paling besar?
6. Bagaimana tingkat kerusakan infrastruktur akibat bencana, baik pada bangunan (rumah & fasilitas umum) maupun luas lahan/sawah?
7. Wilayah mana yang memiliki dampak korban dan kerusakan infrastruktur paling besar (analisis mendalam data Provinsi 2024)?
"""))

    # ── Data Understanding ────────────────────────────────────────────────────
    cells.append(md("""
---
## Data Understanding

Pada bagian ini, seluruh file `.xlsx` di folder `dataset/` diperiksa struktur sheet, jumlah baris, kolom, periode, dan kunci penghubungnya.

**Temuan Struktur Dataset BNPB:**
1. Setiap file `.xlsx` dari Portal Data BNPB memiliki **2 sheet**:
   - **Sheet 1 (index 0):** Metadata / glosarium definisi kolom (merujuk Juklak BNPB No. 7 Tahun 2023).
   - **Sheet 2 (index 1):** Tabel data utama dengan judul di baris pertama dan header kolom di baris kedua (`header=1`).
2. **Kesesuaian Penggabungan (Catatan Pengolahan):**
   - **Grup A (14 file 2010–2024 menurut Jenis Bencana):** Memiliki kunci penghubung yang identik `(Jenis_Bencana, Tahun)` -> dapat di-*unpivot* dan digabung menjadi 1 tabel master `master_bencana_jenis_tahun_2010_2024.csv`.
   - **Grup B (2 file 2010–2024 menurut Provinsi & Kabupaten/Kota):** Memiliki kunci wilayah (`Kode_Provinsi`, `Kode_Kabupaten`), koordinat (`Latitude`, `Longitude`), dan `Tahun` (2010–2024). Setelah *unpivot*, data Kabupaten memiliki **7.650 baris** (memenuhi syarat minimal **>= 500 baris** dan **>= 5 variabel**).
   - **Grup C (10 file unik Provinsi x Jenis Bencana Tahun 2024):** Memiliki kunci `(Kode_Provinsi, Jenis_Bencana)` untuk tahun 2024 -> digabung menjadi `master_provinsi_jenis_2024.csv`. *(File duplikat `(1)` pada rumah rusak diabaikan).*
   - **Grup D (File RRRP `nilai-kerusakan-dan-kerugian-...`):** Hanya mencatat proposal pengajuan rehabilitasi/rekonstruksi pascabencana (cakupan parsial dan `Tahun Proposal != Tahun Kejadian`), sehingga dipisahkan dan tidak digabung langsung ke tabel master kejadian nasional.
"""))

    cells.append(md("### Inventarisasi File Dataset Mentah"))
    cells.append(code("""
raw_files = sorted([f.name for f in RAW_DIR.glob("*.xlsx")])
print(f"Total file .xlsx di folder dataset: {len(raw_files)}")
for i, fname in enumerate(raw_files, 1):
    print(f"{i:2d}. {fname}")
"""))

    cells.append(md("### Inspeksi Contoh Struktur Mentah (Sheet 1 vs Sheet 2)"))
    cells.append(code("""
sample_file = RAW_DIR / "jumlah-kejadian-bencana-menurut-jenis-bencana-tahun-2010-2024.xlsx"
print("Sheet 1 (Metadata/Glosarium):")
display(pd.read_excel(sample_file, sheet_name=0).head(5))

print("\\nSheet 2 (Data Utama, header=1):")
display(pd.read_excel(sample_file, sheet_name=1, header=1).head(5))
"""))

    # ── Data Preparation ──────────────────────────────────────────────────────
    cells.append(md("""
---
## Data Preparation

Setiap bagian pembersihan dan penggabungan dipisah ke dalam sel masing-masing agar mudah dipahami dan ditelusuri:
- Konfigurasi konstanta, pemetaan file, dan fungsi helper pembaca sheet 2
- Pembersihan & penggabungan **Grup A** (14 file Jenis Bencana x Tahun 2010–2024)
- Pembersihan & transformasi **Grup B1** (Provinsi 2010–2024)
- Pembersihan & transformasi **Grup B2** (Kabupaten/Kota 2010–2024)
- Pembersihan & penggabungan **Grup C** (10 file Provinsi x Jenis Bencana Tahun 2024)
- Pemeriksaan kualitas data (*Missing Values*, Duplikat, Tipe Data, & *Outlier* IQR)
- Ekspor dataset final ke `.csv` dan `.xlsx`
"""))

    cells.append(md("### Definisi Konstanta, Daftar File, dan Fungsi Helper"))
    cells.append(code("""
YEARS = [str(y) for y in range(2010, 2025)]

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

def read_bnpb_sheet2(filepath: Path) -> pd.DataFrame:
    \"\"\"Membaca sheet ke-2 (data utama) dari file Excel BNPB dengan header di baris ke-2.\"\"\"
    df = pd.read_excel(filepath, sheet_name=1, header=1)
    df.columns = [str(c).strip() for c in df.columns]
    return df

print("Konfigurasi dan helper siap digunakan.")
"""))

    cells.append(md("### Pembersihan & Penggabungan Grup A: Jenis Bencana x Tahun (2010–2024)"))
    cells.append(code("""
df_jenis = None

for metric_name, fname in DATASETS_2010_2024.items():
    df = read_bnpb_sheet2(RAW_DIR / fname).dropna(subset=["JENIS BENCANA"]).copy()
    df["JENIS BENCANA"] = df["JENIS BENCANA"].astype(str).str.strip().str.upper()

    year_cols = [c for c in df.columns if c in YEARS]
    df_indiv = df[["JENIS BENCANA"] + year_cols].copy()
    df_indiv.to_csv(INDIV_DIR / f"{metric_name}_2010_2024.csv", index=False)

    # Unpivot (wide -> long) berdasarkan tahun
    df_long = df_indiv.melt(
        id_vars=["JENIS BENCANA"],
        value_vars=year_cols,
        var_name="Tahun",
        value_name=metric_name,
    )
    df_long["Tahun"] = df_long["Tahun"].astype(int)
    df_long[metric_name] = pd.to_numeric(df_long[metric_name], errors="coerce").fillna(0)
    df_long = df_long.rename(columns={"JENIS BENCANA": "Jenis_Bencana"})

    df_jenis = df_long if df_jenis is None else df_jenis.merge(df_long, on=["Jenis_Bencana", "Tahun"], how="outer")

# Penyesuaian tipe data (unit bangunan/jiwa = int, luas lahan = float)
for col in df_jenis.columns:
    if col not in ("Jenis_Bencana", "Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha"):
        df_jenis[col] = df_jenis[col].fillna(0).astype(int)
for col in ("Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha"):
    df_jenis[col] = df_jenis[col].fillna(0.0).astype(float)

# Kolom turunan (satuan bangunan dipisah dari satuan hektar)
df_jenis["Total_Korban_Jiwa"] = df_jenis["Korban_Meninggal"] + df_jenis["Korban_Hilang"] + df_jenis["Korban_Luka"]
df_jenis["Total_Fasilitas_Umum_Rusak"] = (
    df_jenis["Rumah_Ibadat_Rusak"] + df_jenis["Faskes_Rusak"] + df_jenis["Kantor_Rusak"]
    + df_jenis["Kios_Rusak"] + df_jenis["Jembatan_Rusak"]
)
df_jenis["Total_Bangunan_Rusak"] = df_jenis["Rumah_Rusak"] + df_jenis["Total_Fasilitas_Umum_Rusak"]
df_jenis["Total_Luas_Lahan_Rusak_Ha"] = df_jenis["Luas_Sawah_Rusak_Ha"] + df_jenis["Luas_Lahan_Hutan_Rusak_Ha"]
df_jenis = df_jenis.sort_values(["Tahun", "Jenis_Bencana"]).reset_index(drop=True)

print(f"Shape df_jenis: {df_jenis.shape}")
display(df_jenis.head(5))
"""))

    cells.append(md("### Pembersihan & Transformasi Grup B1: Kejadian per Provinsi (2010–2024)"))
    cells.append(code("""
df_p_raw = read_bnpb_sheet2(RAW_DIR / "jumlah-kejadian-bencana-menurut-provinsi-tahun-2010-2024.xlsx")
df_p_raw = df_p_raw.dropna(subset=["Nama Provinsi", "Kode Wilayah Provinsi"]).copy()

df_p_raw["Kode_Provinsi"] = df_p_raw["Kode Wilayah Provinsi"].astype(int).astype(str).str.zfill(2)
df_p_raw["Nama_Provinsi"] = df_p_raw["Nama Provinsi"].astype(str).str.strip().str.upper()
df_p_raw["Latitude"] = pd.to_numeric(df_p_raw["Latitude"], errors="coerce")
df_p_raw["Longitude"] = pd.to_numeric(df_p_raw["Longitude"], errors="coerce")

year_cols_p = [c for c in df_p_raw.columns if c in YEARS]
df_p_wide = df_p_raw[["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"] + year_cols_p]
df_p_wide.to_csv(INDIV_DIR / "kejadian_provinsi_2010_2024_wide.csv", index=False)

df_prov = df_p_wide.melt(
    id_vars=["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"],
    value_vars=year_cols_p,
    var_name="Tahun",
    value_name="Jumlah_Kejadian",
)
df_prov["Tahun"] = df_prov["Tahun"].astype(int)
df_prov["Jumlah_Kejadian"] = pd.to_numeric(df_prov["Jumlah_Kejadian"], errors="coerce").fillna(0).astype(int)
df_prov = df_prov.sort_values(["Tahun", "Kode_Provinsi"]).reset_index(drop=True)

prov_map = dict(zip(df_prov["Kode_Provinsi"], df_prov["Nama_Provinsi"]))

print(f"Shape df_prov: {df_prov.shape}")
display(df_prov.head(5))
"""))

    cells.append(md("### Pembersihan & Transformasi Grup B2: Kejadian per Kabupaten/Kota (2010–2024)"))
    cells.append(code("""
df_k_raw = read_bnpb_sheet2(RAW_DIR / "jumlah-kejadian-bencana-menurut-kabupaten-tahun-2010-2024 (1).xlsx")
df_k_raw = df_k_raw.dropna(subset=["Nama Kabupaten/Kota", "Kode Wilayah Kabupaten / Kota"]).copy()

df_k_raw["Kode_Kabupaten"] = df_k_raw["Kode Wilayah Kabupaten / Kota"].astype(int).astype(str).str.zfill(4)
df_k_raw["Kode_Provinsi"] = df_k_raw["Kode_Kabupaten"].str[:2]
df_k_raw["Nama_Provinsi"] = df_k_raw["Kode_Provinsi"].map(prov_map).fillna("TIDAK DIKETAHUI")
df_k_raw["Nama_Kabupaten"] = df_k_raw["Nama Kabupaten/Kota"].astype(str).str.strip().str.upper()
df_k_raw["Latitude"] = pd.to_numeric(df_k_raw["Latitude"], errors="coerce")
df_k_raw["Longitude"] = pd.to_numeric(df_k_raw["Longitude"], errors="coerce")

year_cols_k = [c for c in df_k_raw.columns if c in YEARS]
df_k_wide = df_k_raw[
    ["Kode_Kabupaten", "Kode_Provinsi", "Nama_Provinsi", "Nama_Kabupaten", "Latitude", "Longitude"] + year_cols_k
]
df_k_wide.to_csv(INDIV_DIR / "kejadian_kabupaten_2010_2024_wide.csv", index=False)

df_kab = df_k_wide.melt(
    id_vars=["Kode_Kabupaten", "Kode_Provinsi", "Nama_Provinsi", "Nama_Kabupaten", "Latitude", "Longitude"],
    value_vars=year_cols_k,
    var_name="Tahun",
    value_name="Jumlah_Kejadian",
)
df_kab["Tahun"] = df_kab["Tahun"].astype(int)
df_kab["Jumlah_Kejadian"] = pd.to_numeric(df_kab["Jumlah_Kejadian"], errors="coerce").fillna(0).astype(int)
df_kab = df_kab.sort_values(["Tahun", "Kode_Kabupaten"]).reset_index(drop=True)

print(f"Shape df_kab: {df_kab.shape} (memenuhi ketentuan >= 500 baris & >= 5 variabel)")
display(df_kab.head(5))
"""))

    cells.append(md("### Pembersihan & Penggabungan Grup C: Provinsi x Jenis Bencana Tahun 2024"))
    cells.append(code("""
df_prov24 = None

for metric_name, fname in DATASETS_PROV_2024.items():
    df = read_bnpb_sheet2(RAW_DIR / fname).dropna(subset=["Provinsi", "Kode Wilayah Provinsi"]).copy()
    df["Kode_Provinsi"] = df["Kode Wilayah Provinsi"].astype(int).astype(str).str.zfill(2)
    df["Nama_Provinsi"] = df["Provinsi"].astype(str).str.strip().str.upper()
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")

    dcols = [c for c in df.columns if c.upper() in DISASTER_TYPES]
    df_sub = df[["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"] + dcols].copy()
    df_sub.to_csv(INDIV_DIR / f"{metric_name}_provinsi_2024.csv", index=False)

    df_long = df_sub.melt(
        id_vars=["Kode_Provinsi", "Nama_Provinsi", "Latitude", "Longitude"],
        value_vars=dcols,
        var_name="Jenis_Bencana",
        value_name=metric_name,
    )
    df_long["Jenis_Bencana"] = df_long["Jenis_Bencana"].astype(str).str.strip().str.upper()
    df_long[metric_name] = pd.to_numeric(df_long[metric_name], errors="coerce").fillna(0).astype(int)

    if df_prov24 is None:
        df_prov24 = df_long
    else:
        df_prov24 = df_prov24.merge(
            df_long[["Kode_Provinsi", "Jenis_Bencana", metric_name]],
            on=["Kode_Provinsi", "Jenis_Bencana"],
            how="outer",
        )

for c in DATASETS_PROV_2024.keys():
    df_prov24[c] = df_prov24[c].fillna(0).astype(int)

df_prov24["Total_Korban_Jiwa"] = df_prov24["Korban_Meninggal"] + df_prov24["Korban_Hilang"] + df_prov24["Korban_Luka"]
df_prov24["Total_Fasilitas_Umum_Rusak"] = (
    df_prov24["Rumah_Ibadat_Rusak"] + df_prov24["Kantor_Rusak"] + df_prov24["Jembatan_Rusak"]
)
df_prov24["Total_Bangunan_Rusak"] = df_prov24["Rumah_Rusak"] + df_prov24["Total_Fasilitas_Umum_Rusak"]
df_prov24 = df_prov24.sort_values(["Kode_Provinsi", "Jenis_Bencana"]).reset_index(drop=True)

print(f"Shape df_prov24: {df_prov24.shape}")
display(df_prov24.head(5))
"""))

    cells.append(md("### Pemeriksaan Kualitas Data (Missing Values, Duplikat, & Outlier IQR)"))
    cells.append(code("""
print("Ringkasan Kualitas Dataset Final:")
for name, d in [("df_jenis", df_jenis), ("df_prov", df_prov), ("df_kab", df_kab), ("df_prov24", df_prov24)]:
    print(f"  {name:10s} -> shape={d.shape}, missing={d.isna().sum().sum()}, duplicates={d.duplicated().sum()}")

for col in ["Jumlah_Kejadian", "Korban_Meninggal", "Rumah_Rusak"]:
    q1, q3 = df_jenis[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    outliers = df_jenis[df_jenis[col] > upper][["Tahun", "Jenis_Bencana", col]].sort_values(col, ascending=False)
    print(f"\\nOutlier potensial pada {col} (batas atas IQR = {upper:,.0f}): {len(outliers)} baris")
    display(outliers.head(5))

print("Catatan: Nilai ekstrem seperti Tsunami 2018 (Palu-Donggala) dan Gempa 2018 (Lombok & Palu) tetap dipertahankan karena merupakan kejadian bencana nyata.")
"""))

    cells.append(md("### Ekspor Dataset Final ke CSV & Excel (.xlsx)"))
    cells.append(code("""
df_jenis.to_csv(CLEAN_DIR / "master_bencana_jenis_tahun_2010_2024.csv", index=False)
df_prov.to_csv(CLEAN_DIR / "master_kejadian_provinsi_2010_2024.csv", index=False)
df_kab.to_csv(CLEAN_DIR / "master_kejadian_kabupaten_2010_2024.csv", index=False)
df_prov24.to_csv(CLEAN_DIR / "master_provinsi_jenis_2024.csv", index=False)

excel_path = CLEAN_DIR / "Dataset_Final_Bencana_Indonesia_2010_2024.xlsx"
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    df_jenis.to_excel(writer, sheet_name="Jenis_Tahun_2010_2024", index=False)
    df_prov.to_excel(writer, sheet_name="Provinsi_2010_2024", index=False)
    df_kab.to_excel(writer, sheet_name="Kabupaten_2010_2024", index=False)
    df_prov24.to_excel(writer, sheet_name="Provinsi_Jenis_2024", index=False)

print(f"Semua dataset bersih berhasil diekspor ke: {CLEAN_DIR}")
"""))

    # ── Exploratory Data Visualization ────────────────────────────────────────
    cells.append(md("""
---
## Exploratory Data Visualization (EDA)

Berikut adalah visualisasi eksploratif utama. Setiap visualisasi dilengkapi judul, label/satuan, sumber data, alasan pemilihan grafik, dan interpretasi.
"""))

    cells.append(md("""
### Tren Jumlah Kejadian Bencana di Indonesia (2010–2024)
- **Alasan Pemilihan Grafik:** *Line chart* dengan *area fill* adalah pilihan paling tepat untuk menunjukkan perkembangan dan fluktuasi data deret waktu (*time series*) dari tahun ke tahun.
"""))
    cells.append(code("""
yearly = df_jenis.groupby("Tahun", as_index=False)["Jumlah_Kejadian"].sum()

fig, ax = plt.subplots(figsize=(11, 4.8))
ax.plot(yearly["Tahun"], yearly["Jumlah_Kejadian"], marker="o", linewidth=2.5, color=COLOR_PRIMARY, label="Jumlah Kejadian")
ax.fill_between(yearly["Tahun"], yearly["Jumlah_Kejadian"], alpha=0.12, color=COLOR_PRIMARY)
ax.axhline(yearly["Jumlah_Kejadian"].mean(), linestyle="--", color=COLOR_MUTED, linewidth=1.2, label=f"Rata-rata ({yearly['Jumlah_Kejadian'].mean():,.0f})")

for _, row in yearly.iterrows():
    ax.annotate(f"{int(row['Jumlah_Kejadian']):,}", (row["Tahun"], row["Jumlah_Kejadian"]),
                textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, fontweight="bold", color="#0F172A")

ax.set_title("Tren Jumlah Kejadian Bencana di Indonesia (2010–2024)", fontsize=13, fontweight="bold", pad=14, color=COLOR_PRIMARY)
ax.set_xlabel("Tahun")
ax.set_ylabel("Jumlah Kejadian Bencana (kejadian)")
ax.set_xticks(yearly["Tahun"])
ax.set_ylim(0, yearly["Jumlah_Kejadian"].max() * 1.15)
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax.legend(loc="upper left", frameon=False)
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(FIG_DIR / "01_tren_kejadian_2010_2024.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Peringkat Jenis Bencana Paling Sering Terjadi (2010–2024)
- **Alasan Pemilihan Grafik:** *Horizontal bar chart* memudahkan perbandingan dan pembacaan peringkat kategori dengan label teks yang panjang.
"""))
    cells.append(code("""
by_type = df_jenis.groupby("Jenis_Bencana", as_index=False)["Jumlah_Kejadian"].sum().sort_values("Jumlah_Kejadian")
total_all = by_type["Jumlah_Kejadian"].sum()

fig, ax = plt.subplots(figsize=(10.5, 5))
colors = [COLOR_PRIMARY if v >= 9000 else COLOR_MUTED for v in by_type["Jumlah_Kejadian"]]
bars = ax.barh(by_type["Jenis_Bencana"], by_type["Jumlah_Kejadian"], color=colors)

for bar in bars:
    w = bar.get_width()
    pct = w / total_all * 100
    ax.text(w + 200, bar.get_y() + bar.get_height() / 2, f"{int(w):,} ({pct:.1f}%)",
            va="center", fontsize=9, color="#0F172A")

ax.set_title("Peringkat Jenis Bencana Paling Sering Terjadi di Indonesia (2010–2024)", fontsize=13, fontweight="bold", pad=12, color=COLOR_PRIMARY)
ax.set_xlabel("Total Kejadian Bencana (kejadian)")
ax.set_ylabel("Jenis Bencana")
ax.set_xlim(0, by_type["Jumlah_Kejadian"].max() * 1.24)
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024) | Navy = 3 besar bencana hidrometeorologi (81,7% total kejadian)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(FIG_DIR / "02_ranking_jenis_bencana.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Perbandingan Dampak Korban Manusia Berdasarkan Jenis Bencana (2010–2024)
- **Alasan Pemilihan Grafik:** *Multi-panel horizontal bar chart* memisahkan skala korban jiwa (Meninggal, Hilang) dengan skala pengungsi/terdampak (jutaan jiwa) agar tidak terjadi distorsi skala.
"""))
    cells.append(code("""
victims = df_jenis.groupby("Jenis_Bencana", as_index=False)[
    ["Korban_Meninggal", "Korban_Hilang", "Korban_Luka", "Korban_Mengungsi", "Korban_Terdampak"]
].sum().sort_values("Korban_Meninggal", ascending=True)

fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)

axes[0].barh(victims["Jenis_Bencana"], victims["Korban_Meninggal"], label="Meninggal", color=COLOR_CRITICAL)
axes[0].barh(victims["Jenis_Bencana"], victims["Korban_Hilang"], left=victims["Korban_Meninggal"], label="Hilang", color=COLOR_ACCENT)
axes[0].set_title("Korban Meninggal & Hilang (Jiwa)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[0].set_xlabel("Jumlah Korban (jiwa)")
axes[0].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
axes[0].legend(loc="lower right", frameon=False)

axes[1].barh(victims["Jenis_Bencana"], victims["Korban_Terdampak"] / 1e6, label="Terdampak", color=COLOR_PRIMARY, alpha=0.88)
axes[1].barh(victims["Jenis_Bencana"], victims["Korban_Mengungsi"] / 1e6, label="Mengungsi", color=COLOR_ACCENT, alpha=0.95)
axes[1].set_title("Korban Terdampak & Mengungsi (Juta Jiwa)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[1].set_xlabel("Jumlah Korban (juta jiwa)")
axes[1].legend(loc="lower right", frameon=False)

fig.suptitle("Perbandingan Dampak Korban Manusia Menurut Jenis Bencana (2010–2024)", fontsize=13.5, fontweight="bold", color=COLOR_PRIMARY)
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 0.94])
plt.savefig(FIG_DIR / "03_korban_per_jenis_bencana.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Wilayah dengan Kejadian Bencana Tertinggi — Top 10 Provinsi & Top 15 Kabupaten/Kota (2010–2024)
- **Alasan Pemilihan Grafik:** *Horizontal bar chart* berpasangan menampilkan peringkat wilayah paling rawan di level makro (provinsi) dan mikro (kabupaten/kota).
"""))
    cells.append(code("""
top_prov = df_prov.groupby("Nama_Provinsi", as_index=False)["Jumlah_Kejadian"].sum().nlargest(10, "Jumlah_Kejadian").sort_values("Jumlah_Kejadian")
top_kab = df_kab.groupby(["Nama_Kabupaten", "Nama_Provinsi"], as_index=False)["Jumlah_Kejadian"].sum().nlargest(15, "Jumlah_Kejadian").sort_values("Jumlah_Kejadian")
top_kab["Label"] = top_kab["Nama_Kabupaten"] + " (" + top_kab["Nama_Provinsi"] + ")"

fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.5))

p_colors = [COLOR_PRIMARY if i >= len(top_prov) - 3 else COLOR_MUTED for i in range(len(top_prov))]
axes[0].barh(top_prov["Nama_Provinsi"], top_prov["Jumlah_Kejadian"], color=p_colors)
axes[0].set_title("Top 10 Provinsi Kejadian Bencana (2010–2024)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[0].set_xlabel("Jumlah Kejadian")
axes[0].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
for i, v in enumerate(top_prov["Jumlah_Kejadian"]):
    axes[0].text(v + 80, i, f"{v:,}", va="center", fontsize=8.5)
axes[0].set_xlim(0, top_prov["Jumlah_Kejadian"].max() * 1.18)

k_colors = [COLOR_ACCENT if i >= len(top_kab) - 3 else COLOR_MUTED for i in range(len(top_kab))]
axes[1].barh(top_kab["Label"], top_kab["Jumlah_Kejadian"], color=k_colors)
axes[1].set_title("Top 15 Kabupaten/Kota Kejadian Bencana (2010–2024)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[1].set_xlabel("Jumlah Kejadian")
axes[1].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
for i, v in enumerate(top_kab["Jumlah_Kejadian"]):
    axes[1].text(v + 25, i, f"{v:,}", va="center", fontsize=8.5)
axes[1].set_xlim(0, top_kab["Jumlah_Kejadian"].max() * 1.18)

fig.suptitle("Konsentrasi Wilayah Rawan Bencana di Indonesia (2010–2024)", fontsize=13.5, fontweight="bold", color=COLOR_PRIMARY)
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024) | 3 wilayah teratas disorot untuk fokus preattentive", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 0.94])
plt.savefig(FIG_DIR / "04_top_provinsi_dan_kabupaten.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Kerusakan Infrastruktur Bangunan (Unit) vs Luas Lahan/Sawah (Hektar) (2010–2024)
- **Alasan Pemilihan Grafik:** Memisahkan grafik kerusakan bangunan (satuan unit) dan kerusakan lahan (satuan Hektar) mematuhi prinsip etika dan akurasi satuan data.
"""))
    cells.append(code("""
infra = df_jenis.groupby("Jenis_Bencana", as_index=False)[
    ["Rumah_Rusak", "Total_Fasilitas_Umum_Rusak", "Luas_Sawah_Rusak_Ha", "Luas_Lahan_Hutan_Rusak_Ha"]
].sum().sort_values("Rumah_Rusak", ascending=True)

fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)

axes[0].barh(infra["Jenis_Bencana"], infra["Rumah_Rusak"] / 1e3, label="Rumah Rusak", color=COLOR_PRIMARY)
axes[0].barh(infra["Jenis_Bencana"], infra["Total_Fasilitas_Umum_Rusak"] / 1e3,
             left=infra["Rumah_Rusak"] / 1e3, label="Fasilitas Umum Rusak", color=COLOR_ACCENT)
axes[0].set_title("Kerusakan Bangunan (Ribu Unit)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[0].set_xlabel("Jumlah Bangunan Rusak (ribu unit)")
axes[0].legend(loc="lower right", frameon=False)

axes[1].barh(infra["Jenis_Bencana"], infra["Luas_Lahan_Hutan_Rusak_Ha"] / 1e6, label="Lahan/Kebun/Hutan (Juta Ha)", color=COLOR_ACCENT)
axes[1].barh(infra["Jenis_Bencana"], infra["Luas_Sawah_Rusak_Ha"] / 1e6,
             left=infra["Luas_Lahan_Hutan_Rusak_Ha"] / 1e6, label="Sawah (Juta Ha)", color=COLOR_PRIMARY)
axes[1].set_title("Kerusakan Lahan & Sawah (Juta Hektar)", fontsize=11.5, fontweight="bold", color=COLOR_PRIMARY)
axes[1].set_xlabel("Luas Kerusakan (juta hektar)")
axes[1].legend(loc="lower right", frameon=False)

fig.suptitle("Dampak Kerusakan Infrastruktur Bangunan vs Lahan Menurut Jenis Bencana (2010–2024)", fontsize=13.5, fontweight="bold", color=COLOR_PRIMARY)
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024) | Satuan unit bangunan dipisah dari satuan luas (Ha)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 0.94])
plt.savefig(FIG_DIR / "05_kerusakan_bangunan_vs_lahan.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Heatmap Intensitas Kejadian Bencana per Tahun dan Jenis Bencana (2010–2024)
- **Alasan Pemilihan Grafik:** *Heatmap* efektif untuk melihat pola multi-dimensi (Tahun x Jenis Bencana) sekaligus menyoroti tahun-tahun puncak untuk masing-masing jenis bencana.
"""))
    cells.append(code("""
pivot_heat = df_jenis.pivot(index="Jenis_Bencana", columns="Tahun", values="Jumlah_Kejadian")
pivot_heat = pivot_heat.loc[pivot_heat.sum(axis=1).sort_values(ascending=False).index]

fig, ax = plt.subplots(figsize=(13.5, 5.2))
sns.heatmap(pivot_heat, annot=True, fmt="d", cmap="OrRd", linewidths=0.5, linecolor="#E2E8F0", ax=ax, cbar_kws={"label": "Jumlah Kejadian"})
ax.set_title("Heatmap Intensitas Kejadian Bencana per Tahun dan Jenis Bencana (2010–2024)", fontsize=13, fontweight="bold", pad=12, color=COLOR_PRIMARY)
ax.set_xlabel("Tahun")
ax.set_ylabel("Jenis Bencana")
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(FIG_DIR / "06_heatmap_tahun_jenis.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Hubungan Jumlah Kejadian dengan Rumah Rusak & Korban Mengungsi per Provinsi (2024)
- **Alasan Pemilihan Grafik:** *Scatter plot* digunakan untuk menguji korelasi antara frekuensi kejadian bencana dengan tingkat dampak (rumah rusak dan korban mengungsi) pada tingkat provinsi tahun 2024.
"""))
    cells.append(code("""
prov24_agg = df_prov24.groupby("Nama_Provinsi", as_index=False)[
    ["Jumlah_Kejadian", "Korban_Meninggal", "Korban_Mengungsi", "Rumah_Rusak", "Total_Fasilitas_Umum_Rusak"]
].sum()

fig, ax = plt.subplots(figsize=(10.5, 5.5))
sc = ax.scatter(
    prov24_agg["Jumlah_Kejadian"],
    prov24_agg["Rumah_Rusak"] + 1,
    s=np.clip(prov24_agg["Korban_Mengungsi"] / 400, 45, 900),
    c=prov24_agg["Korban_Meninggal"],
    cmap="OrRd",
    alpha=0.88,
    edgecolors="#0F172A",
    linewidth=0.9,
)
ax.set_yscale("log")
plt.colorbar(sc, ax=ax, label="Korban Meninggal (jiwa)")

for _, r in prov24_agg.nlargest(6, "Rumah_Rusak").iterrows():
    ax.annotate(r["Nama_Provinsi"], (r["Jumlah_Kejadian"], r["Rumah_Rusak"] + 1),
                xytext=(6, 4), textcoords="offset points", fontsize=8.5, fontweight="bold", color="#0F172A")
for _, r in prov24_agg.nlargest(3, "Jumlah_Kejadian").iterrows():
    if r["Nama_Provinsi"] not in prov24_agg.nlargest(6, "Rumah_Rusak")["Nama_Provinsi"].values:
        ax.annotate(r["Nama_Provinsi"], (r["Jumlah_Kejadian"], r["Rumah_Rusak"] + 1),
                    xytext=(6, 4), textcoords="offset points", fontsize=8.5, color="#0F172A")

ax.set_title("Hubungan Jumlah Kejadian vs Rumah Rusak (Skala Log) per Provinsi (2024)", fontsize=12.5, fontweight="bold", pad=12, color=COLOR_PRIMARY)
ax.set_xlabel("Jumlah Kejadian Bencana (2024)")
ax.set_ylabel("Jumlah Rumah Rusak (Skala Logaritmik)")
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2024) | Ukuran titik = Korban Mengungsi; Warna = Korban Meninggal", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(FIG_DIR / "07_scatter_kejadian_vs_dampak_2024.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    cells.append(md("""
### Distribusi Frekuensi Kejadian Bencana di 510 Kabupaten/Kota (2010–2024)
- **Alasan Pemilihan Grafik:** *Histogram* digunakan untuk melihat distribusi dan kemencengan (*skewness*) frekuensi kejadian antar kabupaten/kota sesuai panduan pemilihan grafik pada materi perkuliahan.
"""))
    cells.append(code("""
kab_dist = df_kab.groupby(["Kode_Kabupaten", "Nama_Kabupaten"], as_index=False)["Jumlah_Kejadian"].sum()

fig, ax = plt.subplots(figsize=(10.5, 4.5))
ax.hist(kab_dist["Jumlah_Kejadian"], bins=28, color=COLOR_PRIMARY, edgecolor="#FFFFFF", linewidth=0.9)
ax.axvline(kab_dist["Jumlah_Kejadian"].median(), color=COLOR_ACCENT, linestyle="--", linewidth=1.8,
           label=f"Median: {kab_dist['Jumlah_Kejadian'].median():,.0f} kejadian")
ax.set_title("Distribusi Frekuensi Total Kejadian Bencana pada 510 Kabupaten/Kota (2010–2024)", fontsize=12.5, fontweight="bold", pad=12, color=COLOR_PRIMARY)
ax.set_xlabel("Rentang Total Kejadian per Kabupaten/Kota (kejadian)")
ax.set_ylabel("Jumlah Kabupaten/Kota (wilayah)")
ax.legend(frameon=False)
fig.text(0.01, 0.01, "Sumber: Portal Data BNPB (2010–2024)", fontsize=8, color="gray")
plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig(FIG_DIR / "08_histogram_distribusi_kabupaten.png", dpi=300, bbox_inches="tight")
plt.show()
"""))

    # ── Geospatial Visualization ──────────────────────────────────────────────
    cells.append(md("""
---
## Geospatial Visualization

### Peta Persebaran Kejadian Bencana Menurut Kabupaten/Kota di Indonesia (2010–2024)
- **Alasan Pemilihan Grafik:** *Geospatial bubble map* memanfaatkan koordinat `Latitude` dan `Longitude` resmi dari dataset BNPB untuk memetakan konsentrasi spasial kejadian bencana di seluruh Indonesia.
"""))
    cells.append(code("""
kab_map = df_kab.groupby(
    ["Kode_Kabupaten", "Nama_Kabupaten", "Nama_Provinsi", "Latitude", "Longitude"], as_index=False
)["Jumlah_Kejadian"].sum()

fig_map = px.scatter_geo(
    kab_map,
    lat="Latitude",
    lon="Longitude",
    size="Jumlah_Kejadian",
    color="Jumlah_Kejadian",
    hover_name="Nama_Kabupaten",
    hover_data={"Nama_Provinsi": True, "Jumlah_Kejadian": ":,", "Latitude": False, "Longitude": False},
    color_continuous_scale=HIGH_CONTRAST_SEQ,
    size_max=28,
    title="Peta Persebaran Total Kejadian Bencana Kabupaten/Kota di Indonesia (2010–2024)",
)
fig_map.update_traces(marker=dict(line=dict(width=1.0, color="#0F172A"), opacity=0.88))
fig_map.update_geos(
    scope="asia",
    center={"lat": -2.5, "lon": 118.0},
    projection_scale=4.2,
    showcountries=True,
    countrycolor="#64748B",
    showcoastlines=True,
    coastlinecolor="#334155",
    showland=True,
    landcolor="#E2E8F0",
    showocean=True,
    oceancolor="#F8FAFC",
)
fig_map.update_layout(height=520, margin=dict(l=10, r=10, t=50, b=10))
fig_map.show()
"""))

    # ── Storytelling, Etika, Big Data ─────────────────────────────────────────
    cells.append(md("""
---
## Ringkasan Data Storytelling (Insight -> Evidence -> Interpretation -> Recommendation)

1. **Tren Kejadian Meningkat Tajam pada 2016–2023:** Total 45.515 kejadian tercatat pada 2010–2024 dengan puncak pada 2021 (5.402) dan 2023 (5.400) sebelum turun pada 2024 (3.472). -> *Rekomendasi:* Penguatan sistem peringatan dini (*early warning system*) berbasis iklim/cuaca ekstrem.
2. **Dominasi Bencana Hidrometeorologi (81,7%):** Banjir (15.039), Cuaca Ekstrem (13.156), dan Tanah Longsor (9.000) mendominasi frekuensi kejadian. -> *Rekomendasi:* Normalisasi daerah aliran sungai (DAS), penertiban tata ruang lereng rawan longsor, dan mitigasi cuaca ekstrem.
3. **Paradoks Frekuensi vs Fatalitas (Tsunami & Gempabumi):** Tsunami hanya 7 kejadian tetapi menewaskan 4.570 jiwa; Gempabumi hanya 297 kejadian tetapi merusak 446.288 rumah (terbanyak). -> *Rekomendasi:* Audit ketahanan bangunan tahan gempa di zona subduksi serta jalur evakuasi tsunami.
4. **Konsentrasi Wilayah di Pulau Jawa:** Jawa Tengah (8.344), Jawa Barat (7.935), dan Jawa Timur (5.012) menjadi 3 provinsi teratas; Kabupaten Bogor (1.811) tertinggi nasional. -> *Rekomendasi:* Alokasi anggaran mitigasi dan logistik BPBD diprioritaskan secara proporsional di wilayah padat penduduk Jawa.
5. **Dampak Ekonomi & Lahan (Karhutla & Kekeringan):** Kebakaran Hutan & Lahan merusak 44,35 juta Ha (92,3% total kerusakan lahan), sementara Kekeringan berdampak pada 23,28 juta jiwa. -> *Rekomendasi:* Patroli terpadu lahan gambut/hutan dan pembangunan embung/irigasi tahan kekeringan.

---
## Etika Visualisasi

- **Kejujuran Skala & Pemisahan Satuan:** Grafik kerusakan bangunan (unit) dipisahkan secara tegas dari kerusakan lahan (Hektar), serta perbandingan korban jiwa (ribuan) dipisahkan dari korban terdampak (puluhan juta) agar tidak menyesatkan.
- **Sumbu Nol (*Zero Baseline*):** Semua *bar chart* dan *line chart* kejadian dimulai dari angka 0; untuk *scatter plot* dengan rentang ekstrem antarprovinsi, digunakan skala logaritmik yang diberi label eksplisit.
- **Kejelasan Sumber & Privasi:** Seluruh grafik mencantumkan sumber resmi (*Portal Data BNPB 2010–2024*) dan data sudah teragregasi di level wilayah sehingga tidak melanggar privasi individu.

---
## Perspektif Big Data (Jika Data Berkembang ke Jutaan Baris)

Mengacu pada karakteristik Big Data **5V** (*Volume, Velocity, Variety, Veracity, Value*), apabila data kebencanaan berkembang hingga skala jutaan baris (misalnya pencatatan harian tingkat desa/kelurahan atau aliran sensor IoT curah hujan/seismik *real-time*), tantangan utama berupa **overplotting**, **latensi render**, dan **cognitive overload** dapat diatasi dengan strategi berikut:
1. **Shneiderman's Mantra (*Overview first, zoom and filter, details on demand*):** Dashboard dirancang berjenjang dari ringkasan nasional (`Overview`), analisis mendalam (`Analysis`), hingga eksplorasi detail per kabupaten (`Geographic & Detail`).
2. **Aggregation & Downsampling:** Melakukan pra-agregasi ke level bulanan/tahunan dan provinsi/kabupaten (atau *downsampling* per interval waktu untuk aliran sensor *real-time* dengan *sliding window* dan *incremental update*) sebelum data dikirim ke visualisasi.
3. **Filtering & Query Layer:** Menyaring subset data berdasarkan tahun, wilayah, dan jenis bencana pada *query engine/cache* sebelum proses rendering.
4. **Sampling:** Menggunakan *stratified sampling* berdasarkan provinsi/jenis bencana agar proporsi kategori tetap terjaga saat mengeksplorasi *scatter plot* jutaan titik tanpa *overplotting*.
5. **Binning, Heatmap & Hexbin:** Mengelompokkan nilai kontinu atau titik lokasi padat ke dalam interval (*bin*) atau sel heksagonal (*hexbin*) dan *heatmap* kepadatan untuk merangkum jutaan titik secara visual.
6. **Reduksi Dimensi & Clustering:** Menggunakan *PCA*, *t-SNE*, atau *UMAP* untuk memproyeksikan puluhan indikator kerentanan menjadi representasi 2D serta *clustering* profil risiko kabupaten/kota.
7. **Arsitektur & Tools Big Data:** Untuk data jutaan baris atau *streaming*, lapisan visualisasi dapat dihubungkan ke mesin pemrosesan (*Spark, BigQuery, Elasticsearch*) menggunakan platform seperti **Apache Superset**, **Kibana** (untuk log/kejadian teks), **Grafana** (untuk deret waktu sensor), atau **Datashader/HoloViews** di Python untuk merender jutaan titik menjadi gambar raster.
"""))

    nb["cells"] = cells
    for path in NB_PATHS:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            nbf.write(nb, f)
        print(f"Notebook berhasil dibuat: {path}")


if __name__ == "__main__":
    build_notebook()
