# From Data to Decision — Dashboard Bencana Indonesia 2010–2024
Project UAS Data Visualisasi (Semester 5, Fasilkom Universitas Jember).

**Pertanyaan utama:** bagaimana data kejadian dan dampak bencana di Indonesia dapat divisualisasikan secara efektif untuk mendukung keputusan mitigasi?

## Struktur
| Folder | Isi |
|---|---|
| `collab/01_Data_Preparation_and_EDA.ipynb` | Notebook (Colab/Jupyter): problem, data understanding, preparation, 9 visualisasi eksploratif, peta, storytelling, etika, big data |
| `dashboard/` | Dashboard Streamlit 3 halaman: Overview, Analysis, Geographic & Detail |
| `data_clean/` | Dataset final bersih (`.csv` + `Dataset_Final_Bencana_Indonesia_2010_2024.xlsx`) |
| `src/prepare_datasets.py` | Pipeline pembersihan dan penggabungan data mentah BNPB |

## Menjalankan dashboard
```bash
pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

## Dokumentasi dataset
Sumber: Portal Data BNPB — https://data.bnpb.go.id/dataset/data-bencana-indonesia  
Tanggal pengambilan: 7 Desember 2026

| Dataset final | Baris | Variabel | Isi |
|---|---|---|---|
| `master_bencana_jenis_tahun_2010_2024` | 135 | 20 | 9 jenis bencana × 15 tahun: kejadian, korban, kerusakan |
| `master_kejadian_provinsi_2010_2024` | 570 | 6 | 38 provinsi × 15 tahun + koordinat |
| `master_kejadian_kabupaten_2010_2024` | 7.650 | 8 | 510 kab/kota × 15 tahun + koordinat |
| `master_provinsi_jenis_2024` | 342 | 18 | 38 provinsi × 9 jenis bencana (2024) |

Deskripsi variabel lengkap ada di notebook (bagian *Dokumentasi Dataset Final*).  
Data mentah (`dataset/*.xlsx`) tidak disertakan di repositori; unduh dari portal BNPB lalu jalankan `python src/prepare_datasets.py` bila ingin mereproduksi data bersih.

## Pemilihan grafik (mengacu materi *Data dan Jenis Grafik*)
| Tujuan | Grafik |
|---|---|
| Tren waktu | Line chart (area chart hanya untuk mode kumulatif) |
| Perbandingan / peringkat | Horizontal bar chart |
| Proporsi (≤ 5 kategori) | Pie: 4 jenis teratas + Lainnya |
| Distribusi | Histogram, box plot, binning |
| Hubungan 2 variabel | Scatter plot |
| Korelasi banyak variabel | Heatmap matriks korelasi |
| Lokasi | Bubble map (scatter geo / scatter map), animasi per tahun |

## Keterbatasan data
- Jumlah kejadian adalah angka mentah, belum dinormalisasi per penduduk/luas wilayah.
- Total kejadian antar tabel BNPB sedikit berbeda (jenis 45.515; provinsi 45.560; kab/kota 46.148).
- Data provinsi dan kab/kota tidak dipisah menurut jenis bencana, sehingga filter jenis tidak memengaruhi halaman wilayah.
- Nilai kerusakan lahan akibat karhutla sangat ekstrem (44,35 juta Ha) dan perlu diverifikasi definisinya.
