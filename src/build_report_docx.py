"""
Generator Laporan Resmi Proyek UAS Data Visualisasi (.docx)
Mengikuti struktur akademik dan tipografi dokumen referensi docs/Proposal (4).docx
(Times New Roman, A4, margin 1 inci, BAB 1-5 + LAMPIRAN) serta mengintegrasikan
seluruh temuan audit revisi (9 visualisasi EDA + peta, palet warna konsisten per
jenis bencana, kamus variabel, keterbatasan data, dan tabel 6 insight).
"""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


ROOT_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT_DIR / "docs" / "figures"
OUT_DOCX = ROOT_DIR / "docs" / "Laporan_Project_UAS_Data_Visualisasi.docx"


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(h)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(hdr_cells[i], "1B365D")

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = ""
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            set_cell_shading(row_cells[c_idx], bg)

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_body(doc: Document, text: str, bold_prefix: str = "", space_after: int = 6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_bullet(doc: Document, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        rp.bold = True
        rp.font.name = "Times New Roman"
        rp.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_numbered(doc: Document, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph(style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        rp.bold = True
        rp.font.name = "Times New Roman"
        rp.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_h1(doc: Document, title: str):
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.space_before = Pt(6)
    h.paragraph_format.space_after = Pt(10)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_h2(doc: Document, title: str):
    h = doc.add_heading(title, level=2)
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(4)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_h3(doc: Document, title: str):
    h = doc.add_heading(title, level=3)
    h.paragraph_format.space_before = Pt(6)
    h.paragraph_format.space_after = Pt(3)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_figure(doc: Document, filename: str, caption: str, width_in: float = 5.9):
    img_path = FIG_DIR / filename
    if img_path.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(6)
        r = p_cap.add_run(caption)
        r.italic = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)


def build_report():
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.different_first_page_header_footer = True
    add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    # ── HALAMAN SAMPUL (COVER PAGE) ───────────────────────────────────────────
    for line, sz in [
        ("LAPORAN PROJEK AKHIR MATA KULIAH", 14),
        ("DATA VISUALISASI", 14),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(line)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(24)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.35
    p_title.paragraph_format.space_after = Pt(36)
    rt = p_title.add_run(
        "ANALISIS KEJADIAN DAN DAMPAK BENCANA DI INDONESIA "
        "BERDASARKAN JENIS BENCANA, KORBAN, DAN KERUSAKAN INFRASTRUKTUR "
        "(PERIODE 2010–2024)"
    )
    rt.bold = True
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(14)

    p_by = doc.add_paragraph()
    p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_by.paragraph_format.space_after = Pt(10)
    rby = p_by.add_run("Disusun Oleh:")
    rby.bold = True
    rby.font.name = "Times New Roman"
    rby.font.size = Pt(12)

    for mhs in [
        "[NAMA ANGGOTA 1] ([NIM ANGGOTA 1])",
        "[NAMA ANGGOTA 2] ([NIM ANGGOTA 2])",
        "[NAMA ANGGOTA 3] ([NIM ANGGOTA 3])",
    ]:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_after = Pt(4)
        rm = pm.add_run(mhs)
        rm.font.name = "Times New Roman"
        rm.font.size = Pt(12)

    p_sp2 = doc.add_paragraph()
    p_sp2.paragraph_format.space_after = Pt(18)

    p_lec = doc.add_paragraph()
    p_lec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lec.paragraph_format.space_after = Pt(48)
    rl = p_lec.add_run("Dosen Pengampu: Qurrota A'yuni Ar Ruhimat, S.Pd., M.Sc.")
    rl.font.name = "Times New Roman"
    rl.font.size = Pt(12)

    for footer_line in [
        "PROGRAM STUDI INFORMATIKA",
        "FAKULTAS ILMU KOMPUTER",
        "UNIVERSITAS JEMBER",
        "2026",
    ]:
        pf = doc.add_paragraph()
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.paragraph_format.space_after = Pt(3)
        rf = pf.add_run(footer_line)
        rf.bold = True
        rf.font.name = "Times New Roman"
        rf.font.size = Pt(12)

    doc.add_page_break()

    # ── BAB 1 PENDAHULUAN ────────────────────────────────────────────────────
    add_h1(doc, "BAB 1 PENDAHULUAN")

    add_h2(doc, "Latar Belakang")
    add_body(
        doc,
        "Indonesia merupakan negara kepulauan yang berada pada pertemuan tiga lempeng tektonik aktif dunia "
        "serta memiliki iklim tropis dengan curah hujan tinggi. Kondisi geologis dan klimatologis tersebut "
        "menjadikan wilayah Indonesia sangat rentan terhadap bencana hidrometeorologi (banjir, cuaca ekstrem, "
        "tanah longsor, kebakaran hutan dan lahan, serta kekeringan) maupun geologi (gempabumi, tsunami, dan "
        "erupsi gunung api). Selama periode 2010–2024, Badan Nasional Penanggulangan Bencana (BNPB) mencatat "
        "sebanyak 45.515 kejadian bencana pada rekapitulasi nasional menurut jenis bencana (serta 45.560 pada "
        "rekap provinsi dan 46.148 pada rekap kabupaten/kota) yang berdampak langsung pada korban jiwa, "
        "pengungsian massal, kerusakan hunian dan fasilitas umum, serta kerusakan lahan produktif."
    )
    add_body(
        doc,
        "Data kebencanaan yang tersedia di Portal Data BNPB masih tersebar dalam puluhan berkas terpisah dengan "
        "format melebar (wide format) per tahun atau per jenis bencana. Penyajian dalam bentuk tabel mentah "
        "menyulitkan pemangku kepentingan untuk melihat tren jangka panjang, sebaran ketimpangan antarwilayah, "
        "korelasi antarindikator dampak, maupun perbandingan fatalitas antarjenis bencana. Oleh karena itu, "
        "proyek ini mengintegrasikan tahapan persiapan data, visualisasi eksploratif (EDA), dashboard interaktif "
        "tiga halaman, serta narasi data (data storytelling) untuk mendukung pengambilan keputusan mitigasi bencana."
    )

    add_h2(doc, "Rumusan Masalah")
    for q in [
        "Bagaimana tren jumlah kejadian bencana di Indonesia selama periode 2010–2024?",
        "Jenis bencana apa yang paling sering terjadi di Indonesia?",
        "Provinsi dan kabupaten/kota mana yang memiliki jumlah kejadian bencana tertinggi serta bagaimana sebaran distribusinya?",
        "Bagaimana perbandingan jumlah korban meninggal, hilang, luka-luka, terdampak, dan mengungsi berdasarkan kejadian bencana?",
        "Jenis bencana apa yang menimbulkan dampak korban manusia paling besar?",
        "Bagaimana tingkat kerusakan infrastruktur akibat bencana, baik pada bangunan (rumah dan fasilitas umum) maupun luas lahan dan sawah?",
        "Wilayah mana yang memiliki dampak korban dan kerusakan infrastruktur paling besar serta bagaimana korelasi antarindikator pada tahun 2024?",
    ]:
        add_numbered(doc, q)

    add_h2(doc, "Tujuan Penelitian")
    for t in [
        "Mengintegrasikan dan membersihkan dataset kebencanaan BNPB periode 2010–2024 menjadi empat dataset master yang konsisten beserta kamus variabelnya.",
        "Menyajikan sembilan visualisasi eksploratif (EDA) ditambah peta geospasial yang sepenuhnya mematuhi kerangka pemilihan grafik, kejelasan satuan, dan konsistensi warna per jenis bencana.",
        "Membangun dashboard interaktif tiga halaman (Overview, Analysis, serta Geographic & Detail) yang dilengkapi filter dinamis, animasi tahunan, peta berkontras tinggi, dan drill-down wilayah.",
        "Menyusun enam insight utama dengan pola Insight-Evidence-Interpretation-Recommendation beserta evaluasi etika visualisasi dan perspektif Big Data.",
    ]:
        add_numbered(doc, t)

    add_h2(doc, "Batasan Masalah")
    for b in [
        "Data bersumber dari Portal Data BNPB (data.bnpb.go.id) periode 2010–2024 yang diunduh pada 7 Desember 2026 (26 berkas unik relevan dari 40 berkas mentah).",
        "Data provinsi dan kabupaten/kota dari BNPB tidak dipisah menurut jenis bencana, sehingga filter jenis bencana hanya berlaku pada tabel menurut jenis bencana.",
        "Total kejadian antar tabel memiliki selisih kecil akibat perbedaan rekapitulasi sumber (45.515 per jenis; 45.560 per provinsi; 46.148 per kabupaten/kota), dan angka kejadian belum dinormalisasi per jumlah penduduk atau luas wilayah.",
        "Kolom Total_Fasilitas_Umum_Rusak pada dataset provinsi 2024 hanya mencakup rumah ibadat, kantor, dan jembatan (faskes dan kios tidak tersedia pada berkas provinsi 2024).",
        "Satuan kerusakan bangunan (unit) dipisahkan secara tegas dari satuan luas kerusakan lahan/sawah (hektar).",
    ]:
        add_numbered(doc, b)

    doc.add_page_break()

    # ── BAB 2 TINJAUAN PUSTAKA ────────────────────────────────────────────────
    add_h1(doc, "BAB 2 TINJAUAN PUSTAKA")

    add_h2(doc, "Prinsip Dasar Visualisasi Data")
    add_body(
        doc,
        "Visualisasi data bertujuan mengubah data mentah menjadi representasi grafis agar pola, perbandingan, "
        "dan anomali dapat ditangkap dalam beberapa detik. Mengacu pada materi Prinsip Dasar Visualisasi Data, "
        "visualisasi yang efektif harus memenuhi prinsip kejelasan dan kesederhanaan (data-ink ratio tinggi), "
        "integritas skala (sumbu Y dimulai dari nol pada bar/line chart), konsistensi warna di seluruh halaman, "
        "kontras yang memadai terhadap latar belakang, serta pemanfaatan atribut preattentive dan prinsip Gestalt."
    )

    add_h2(doc, "Tipe Data, Transformasi, dan Kerangka Pemilihan Grafik")
    add_body(
        doc,
        "Dataset kebencanaan mencakup empat kelompok tipe data: kategorikal nominal (Jenis_Bencana, Nama_Provinsi, "
        "Nama_Kabupaten), numerik diskrit dan kontinu (Jumlah_Kejadian, Korban_*, Luas_*_Ha, Latitude, Longitude), "
        "temporal (Tahun 2010–2024), dan geospasial. Transformasi yang diterapkan meliputi agregasi (sum/median), "
        "unpivoting (wide ke long format), serta binning interval tetap (1–50, 51–100, 101–250, 251–500, >500 kejadian)."
    )
    add_styled_table(
        doc,
        ["Tujuan Analisis", "Jenis Grafik (Materi)", "Penerapan pada Proyek"],
        [
            ["Tren waktu ke waktu", "Line Chart", "Tren kejadian dan korban tahunan 2010–2024 (sumbu Y mulai dari 0)."],
            ["Tren kumulatif", "Area Chart", "Hanya dipakai saat mode 'Kumulatif' diaktifkan pada halaman Overview."],
            ["Perbandingan kategori", "Horizontal Bar Chart", "Peringkat jenis bencana (<10 kategori) serta Top 10–15 provinsi dan kab/kota."],
            ["Proporsi keseluruhan", "Pie Chart (<= 5-6 kategori)", "Hanya 4 jenis teratas + 'LAINNYA (gabungan)' agar irisan tetap terbaca."],
            ["Distribusi / sebaran", "Histogram & Box Plot", "Sebaran total kejadian 510 kab/kota, binning interval tetap, dan perbandingan 6 provinsi."],
            ["Hubungan 2 variabel", "Scatter Plot", "Hubungan tepat 2 variabel numerik (X != Y) antar 38 provinsi tahun 2024."],
            ["Korelasi banyak variabel", "Heatmap (Matriks Korelasi)", "Matriks korelasi Spearman (-1 s.d. +1, skala diverging RdYlGn) 8 indikator dampak 2024."],
            ["Persebaran geografis", "Bubble Map + Animasi", "Peta koordinat Lintang/Bujur berkontras tinggi serta animasi tahunan."],
        ],
        col_widths=[1.6, 1.6, 3.0],
    )

    add_h2(doc, "Visualisasi Interaktif, Geospasial, dan Big Data")
    add_body(
        doc,
        "Visualisasi interaktif memungkinkan eksplorasi mandiri melalui filtering, zooming, panning, tooltip hover, "
        "drill-down (Nasional -> Provinsi -> Kabupaten/Kota), dan animasi perubahan waktu. Hal ini sejalan dengan "
        "Shneiderman's Mantra: 'overview first, zoom and filter, details on demand'. Dalam perspektif Big Data (5V: "
        "Volume, Velocity, Variety, Veracity, Value), pertumbuhan data hingga jutaan baris ditangani melalui "
        "pra-agregasi, stratified sampling, binning/hexbin untuk mengatasi overplotting, reduksi dimensi (PCA/t-SNE/UMAP), "
        "sliding window/downsampling untuk aliran real-time, serta integrasi tools seperti Apache Superset, Kibana, "
        "Grafana, dan Datashader."
    )

    doc.add_page_break()

    # ── BAB 3 METODOLOGI PENELITIAN ───────────────────────────────────────────
    add_h1(doc, "BAB 3 METODOLOGI PENELITIAN")

    add_h2(doc, "Alur Pengerjaan Proyek")
    add_body(
        doc,
        "Alur pengerjaan mengikuti tahapan Problem -> Data -> Preparation -> Visualization -> Dashboard -> "
        "Storytelling -> Decision. Eksplorasi dan pembersihan data dilakukan di Google Colab "
        "(collab/01_Data_Preparation_and_EDA.ipynb), sedangkan dashboard interaktif dibangun menggunakan Python "
        "(Streamlit dan Plotly) dalam tiga file halaman terpisah agar modular dan mudah dipelihara."
    )

    add_h2(doc, "Dokumentasi Dataset dan Kamus Variabel")
    add_styled_table(
        doc,
        ["Dataset Master (data_clean/)", "Sumber (Tanggal: 2026-12-07)", "Baris x Kolom", "Deskripsi Isi"],
        [
            ["master_bencana_jenis_tahun_2010_2024.csv", "Portal Data BNPB (14 file 2010–2024)", "135 x 20", "Kejadian, 5 korban, 6 bangunan rusak (unit), 2 luas lahan (Ha) per jenis x tahun."],
            ["master_kejadian_provinsi_2010_2024.csv", "Portal Data BNPB (1 file 2010–2024)", "570 x 6", "Jumlah kejadian per provinsi (38 provinsi x 15 tahun) + Latitude/Longitude."],
            ["master_kejadian_kabupaten_2010_2024.csv", "Portal Data BNPB (1 file 2010–2024)", "7.650 x 8", "Jumlah kejadian per kab/kota (510 wilayah x 15 tahun) + koordinat & kode provinsi."],
            ["master_provinsi_jenis_2024.csv", "Portal Data BNPB (10 file Prov 2024)", "342 x 18", "Kejadian, 5 korban, rumah, rumah ibadat, kantor, jembatan rusak per provinsi x jenis (2024)."],
        ],
        col_widths=[1.85, 1.45, 0.85, 2.05],
    )

    add_h2(doc, "Tahapan Data Preparation dan Konsistensi Warna")
    for pre, txt in [
        ("Ekstraksi Sheet Data: ", "Membaca Sheet 2 (header=1) dari setiap berkas Excel BNPB dan membuang baris kosong maupun baris rekapitulasi TOTAL."),
        ("Standardisasi & Unpivot: ", "Menyeragamkan nama jenis bencana (9 kategori resmi Juklak BNPB No. 7/2023) dan nama wilayah ke huruf kapital, memformat kode provinsi (2 digit) serta kode kabupaten (4 digit), dan melakukan melt dari format wide ke long."),
        ("Penanganan Nilai Nol & Outlier: ", "Nilai kosong pada provinsi baru hasil pemekaran diisi 0 agar deret waktu utuh; nilai ekstrem nyata seperti Tsunami 2018 dan Gempa 2018 (serta Karhutla 44,35 juta Ha yang ditandai perlu verifikasi) tetap dipertahankan."),
        ("Konsistensi Warna per Jenis Bencana: ", "Setiap jenis bencana diberi satu warna tetap di seluruh halaman dashboard maupun notebook: Banjir (#1D4ED8 Biru), Cuaca Ekstrem (#0284C7 Biru Langit), Tanah Longsor (#D97706 Oranye), Karhutla (#DC2626 Merah), Kekeringan (#CA8A04 Kuning Emas), Gelombang Pasang & Abrasi (#0D9488 Teal), Gempabumi (#78350F Coklat), Erupsi Gunung Api (#9333EA Ungu), dan Tsunami (#1E293B Hitam Arang)."),
        ("Kontras Peta Geospasial: ", "Peta menggunakan palet sekuensial Oranye-Maroon (#F97316 s.d. #450A0A) dengan garis tepi gelap (#0F172A) dan opasitas 0,82 di atas daratan abu-abu sejuk (#E2E8F0) agar titik kecil maupun tumpang tindih tetap terlihat jelas."),
    ]:
        add_numbered(doc, txt, bold_prefix=pre)

    doc.add_page_break()

    # ── BAB 4 HASIL DAN PEMBAHASAN ────────────────────────────────────────────
    add_h1(doc, "BAB 4 HASIL DAN PEMBAHASAN")

    add_h2(doc, "Hasil Data Preparation")
    add_body(
        doc,
        "Seluruh empat tabel master berhasil dibersihkan dengan 0 missing value dan 0 duplikat, kemudian diekspor "
        "ke format CSV maupun Excel multi-sheet (Dataset_Final_Bencana_Indonesia_2010_2024.xlsx). Tabel kabupaten/kota "
        "memiliki 7.650 baris dan 8 variabel sehingga memenuhi ketentuan minimal proyek (>= 500 baris dan >= 5 variabel). "
        "Sepanjang 2010–2024 tercatat 45.515 kejadian bencana, 12.546 korban meninggal, 1.820 hilang, 113.406 luka, "
        "7.742.002 mengungsi, 64.406.643 terdampak, 1.336.191 rumah rusak, 27.667 fasilitas umum rusak, serta "
        "48.030.224 hektar kerusakan lahan dan sawah."
    )

    add_h2(doc, "Hasil Exploratory Data Visualization (9 Visualisasi + Peta)")

    add_h3(doc, "1. Tren Jumlah Kejadian Bencana Nasional (Line Chart)")
    add_body(
        doc,
        "Line chart tanpa area fill dipilih untuk data temporal per tahun sesuai materi pemilihan grafik. "
        "Kejadian meningkat dari 1.945 (2010) menjadi puncak 5.402 (2021) dan 5.400 (2023), sebelum turun ke 3.472 pada 2024."
    )
    add_figure(doc, "01_tren_kejadian_2010_2024.png", "Gambar 4.1 Tren Jumlah Kejadian Bencana di Indonesia (2010–2024).")

    add_h3(doc, "2. Peringkat Jenis Bencana Paling Sering Terjadi (Horizontal Bar Chart)")
    add_body(
        doc,
        "Horizontal bar chart dengan warna konsisten per jenis bencana memperlihatkan bahwa tiga bencana hidrometeorologi—"
        "Banjir (15.039; 33,0%), Cuaca Ekstrem (13.156; 28,9%), dan Tanah Longsor (9.000; 19,8%)—menyumbang 81,7% kejadian."
    )
    add_figure(doc, "02_ranking_jenis_bencana.png", "Gambar 4.2 Peringkat Jenis Bencana dengan Pewarnaan Konsisten per Kategori.")

    add_h3(doc, "3. Perbandingan Korban Manusia Menurut Jenis Bencana")
    add_body(
        doc,
        "Dua panel bar chart memisahkan skala ribuan jiwa (meninggal & hilang) dari skala jutaan jiwa (terdampak & mengungsi). "
        "Tsunami (7 kejadian) menewaskan 4.570 jiwa dan menghilangkan 739 jiwa, sedangkan Banjir dan Kekeringan mendominasi korban terdampak."
    )
    add_figure(doc, "03_korban_per_jenis_bencana.png", "Gambar 4.3 Perbandingan Korban Manusia Menurut Jenis Bencana (2010–2024).")

    add_h3(doc, "4. Top 10 Provinsi dan Top 15 Kabupaten/Kota")
    add_body(
        doc,
        "Jawa Tengah (8.344), Jawa Barat (7.935), dan Jawa Timur (5.012) menjadi tiga provinsi terbanyak, sementara "
        "Kabupaten Bogor (1.811) menempati peringkat pertama kabupaten/kota (angka kejadian mentah, belum dinormalisasi)."
    )
    add_figure(doc, "04_top_provinsi_dan_kabupaten.png", "Gambar 4.4 Top 10 Provinsi dan Top 15 Kabupaten/Kota Kejadian Bencana (2010–2024).")

    add_h3(doc, "5. Kerusakan Bangunan (Unit) vs Luas Lahan/Sawah (Hektar)")
    add_body(
        doc,
        "Pemisahan satuan menjaga akurasi visual. Gempabumi (297 kejadian) merusak 446.288 rumah (terbanyak), sedangkan "
        "Karhutla mendominasi kerusakan lahan sebesar 44,35 juta Ha (92,3% dari total luas lahan rusak)."
    )
    add_figure(doc, "05_kerusakan_bangunan_vs_lahan.png", "Gambar 4.5 Perbandingan Kerusakan Bangunan (Unit) vs Luas Lahan (Ha).")

    add_h3(doc, "6. Heatmap Matriks Korelasi Spearman Antarindikator Dampak (2024)")
    add_body(
        doc,
        "Mengikuti kerangka materi bahwa heatmap digunakan untuk matriks korelasi banyak variabel, grafik ini memetakan "
        "korelasi Spearman (-1 hingga +1) antar delapan indikator pada 38 provinsi tahun 2024."
    )
    add_figure(doc, "06_heatmap_korelasi.png", "Gambar 4.6 Matriks Korelasi Spearman Antarindikator Dampak Bencana (38 Provinsi, 2024).")

    add_h3(doc, "7. Hubungan Jumlah Kejadian vs Rumah Rusak per Provinsi (2024)")
    add_body(
        doc,
        "Scatter plot murni dua variabel (X != Y) pada skala logaritmik menunjukkan Jawa Barat tertinggi dalam kejadian (457) "
        "dan rumah rusak (30.228), sedangkan Sumatera Barat (98 kejadian) mengalami kerusakan rumah sangat besar (13.010 unit)."
    )
    add_figure(doc, "07_scatter_kejadian_vs_rumah_rusak_2024.png", "Gambar 4.7 Scatter Plot Kejadian vs Rumah Rusak per Provinsi Tahun 2024.")

    add_h3(doc, "8. Distribusi Frekuensi, Binning, dan Box Plot Antar Kabupaten/Kota")
    add_body(
        doc,
        "Histogram dan binning interval tetap (1–50, 51–100, 101–250, 251–500, >500) menunjukkan distribusi menceng kanan "
        "di mana 10% kabupaten/kota teratas menyumbang porsi kejadian terbesar. Box plot membandingkan sebaran median, "
        "kuartil (Q1–Q3), dan outlier antar enam provinsi dengan jumlah kabupaten/kota terbanyak."
    )
    add_figure(doc, "08_histogram_distribusi_kabupaten.png", "Gambar 4.8 Histogram Distribusi dan Binning Kejadian pada 510 Kabupaten/Kota.")
    add_figure(doc, "09_boxplot_provinsi.png", "Gambar 4.9 Box Plot Sebaran Total Kejadian per Kab/Kota di 6 Provinsi Terbanyak.")

    add_h2(doc, "Implementasi Dashboard Interaktif Tiga Halaman")
    add_bullet(doc, "Menampilkan lima kartu KPI, tren tahunan (Line) dengan toggle mode Kumulatif (Area), perbandingan jenis bencana (Bar berwarna konsisten per jenis & Pie 4 teratas + Lainnya), serta tren tahunan korban dan kerusakan.", bold_prefix="Halaman 1 — Overview: ")
    add_bullet(doc, "Menyajikan lima tab: Peringkat & Tren Jenis Bencana (Bar + Multi-line konsisten), Dampak Korban & Infrastruktur, Peringkat Provinsi & Kabupaten (Top-N maks. 15), Distribusi Kab/Kota (Histogram, Box plot, Binning), serta Matriks Korelasi & Scatter 2 Variabel (2024).", bold_prefix="Halaman 2 — Analysis: ")
    add_bullet(doc, "Menyediakan empat mode peta (Kabupaten 2010–2024, Provinsi 2010–2024, Dampak Provinsi 2024, dan Animasi Provinsi per Tahun) dengan marker Oranye-Maroon berbingkai gelap di atas daratan abu-abu sejuk, drill-down Provinsi ke Kabupaten, pencarian aman (regex=False), dan unduh CSV.", bold_prefix="Halaman 3 — Geographic & Detail: ")

    add_h2(doc, "Data Storytelling (6 Insight Utama)")
    add_styled_table(
        doc,
        ["Insight", "Evidence (Bukti Visual)", "Interpretation", "Recommendation"],
        [
            [
                "1. Kejadian naik dari 1.945 (2010) ke puncak 5.402 (2021) dan 5.400 (2023), lalu turun ke 3.472 (2024).",
                "Gambar 4.1 (Line Chart Tren Kejadian).",
                "Frekuensi terekam meningkat >2,5x dalam satu dekade; sebagian kenaikan dapat dipengaruhi perbaikan pelaporan daerah.",
                "Perkuat sistem peringatan dini berbasis cuaca/iklim dan audit konsistensi pencatatan antar-BPBD.",
            ],
            [
                "2. Banjir (15.039), Cuaca Ekstrem (13.156), dan Tanah Longsor (9.000) menyumbang 81,7% kejadian.",
                "Gambar 4.2 (Bar Chart Jenis Bencana).",
                "Risiko harian didominasi bencana hidrometeorologi yang berkaitan erat dengan curah hujan, drainase, dan tata guna lahan.",
                "Prioritaskan normalisasi DAS, pengendalian izin bangunan di lereng rawan longsor, dan perbaikan drainase kota.",
            ],
            [
                "3. Tsunami (7 kejadian) menewaskan 4.570 jiwa; Gempabumi (297 kejadian) merusak 446.288 rumah (terbanyak).",
                "Gambar 4.3 (Korban Jiwa) & Gambar 4.5 (Kerusakan Bangunan).",
                "Bencana geologi berfrekuensi rendah memiliki daya rusak masif dan waktu respons sangat singkat.",
                "Perketat standar bangunan tahan gempa dan pastikan sirine serta jalur evakuasi tsunami berfungsi rutin.",
            ],
            [
                "4. Sebaran kabupaten/kota sangat timpang: 10% wilayah teratas menyumbang porsi terbesar; Jawa mendominasi (Jateng 8.344; Jabar 7.935; Jatim 5.012; Bogor 1.811).",
                "Gambar 4.4, Gambar 4.8 (Histogram & Binning), dan Gambar 4.9 (Box Plot).",
                "Tingginya kepadatan penduduk di Jawa memperbesar eksposur, namun angka belum dinormalisasi per jumlah penduduk/luas.",
                "Prioritaskan kesiapsiagaan di klaster wilayah padat sekaligus terapkan normalisasi per kapita pada evaluasi lanjutan.",
            ],
            [
                "5. Karhutla menyumbang 92,3% kerusakan lahan (44,35 juta Ha), sementara Kekeringan dan Banjir berdampak pada puluhan juta jiwa.",
                "Gambar 4.3 (Terdampak) & Gambar 4.5 (Luas Lahan).",
                "Bencana berdurasi panjang memicu krisis ekologis, pangan, dan air bagi jutaan warga tanpa selalu menimbulkan korban jiwa langsung.",
                "Intensifkan patroli lahan gambut dan bangun infrastruktur embung/irigasi tahan kekeringan di sentra pangan.",
            ],
            [
                "6. Pada 2024, Jawa Barat terbanyak rumah rusak (30.228), sedangkan Sumatera Barat paling fatal (119 meninggal; 109.647 mengungsi) dari 98 kejadian.",
                "Gambar 4.6 (Heatmap Korelasi) & Gambar 4.7 (Scatter Plot 2024).",
                "Frekuensi kejadian tidak selalu sebanding dengan fatalitas; jenis bencana lokal sangat menentukan keparahan dampak.",
                "Gunakan indeks risiko gabungan (frekuensi, fatalitas, dan kerusakan hunian) dalam penentuan prioritas mitigasi.",
            ],
        ],
        col_widths=[1.45, 1.2, 1.7, 1.85],
    )

    add_h2(doc, "Etika Visualisasi dan Perspektif Big Data")
    add_body(
        doc,
        "Evaluasi etika memastikan tidak ada sumbu terpotong pada bar/line chart (rangemode='tozero'), skala logaritmik "
        "selalu diberi label jelas, pie chart dibatasi <= 5 kategori, heatmap hanya dipakai untuk matriks korelasi, "
        "warna konsisten per jenis bencana dan berkontras tinggi pada peta, sumber data BNPB tercantum di setiap grafik, "
        "keterbatasan data diungkapkan secara jujur, dan tidak ada data pribadi individu."
    )
    add_body(
        doc,
        "Dalam perspektif Big Data (5V), apabila data berkembang menjadi jutaan baris (pencatatan harian per desa atau "
        "sensor IoT real-time), diterapkan Shneiderman's Mantra, pra-agregasi dan downsampling dengan sliding window, "
        "filtering pada query layer, stratified sampling, binning interval tetap maupun hexbin/heatmap untuk mengatasi "
        "overplotting, reduksi dimensi (PCA/t-SNE/UMAP), serta arsitektur Spark/Elasticsearch dengan Superset, Kibana, "
        "Grafana, atau Datashader."
    )

    doc.add_page_break()

    # ── BAB 5 KESIMPULAN DAN SARAN ────────────────────────────────────────────
    add_h1(doc, "BAB 5 KESIMPULAN DAN SARAN")

    add_h2(doc, "Kesimpulan")
    add_body(
        doc,
        "Selama periode 2010–2024, Indonesia mencatat 45.515 kejadian bencana dengan dominasi frekuensi bencana "
        "hidrometeorologi (81,7%) dan ketimpangan sebaran geografis yang terpusat di Pulau Jawa. Sebaliknya, fatalitas "
        "tertinggi per kejadian ditimbulkan oleh Tsunami, kerusakan rumah terbanyak oleh Gempabumi, dan kerusakan lahan "
        "terluas oleh Karhutla. Melalui audit kesesuaian materi kuliah, pemilihan grafik, konsistensi warna per jenis "
        "bencana, peta berkontras tinggi, serta dashboard interaktif tiga halaman, seluruh pertanyaan analitik berhasil "
        "dijawab dengan bukti visual yang akurat dan etis."
    )

    add_h2(doc, "Saran")
    for s in [
        "Menambahkan data jumlah penduduk dan luas wilayah tiap kabupaten/kota untuk menormalisasi tingkat kejadian per 100.000 jiwa atau per km persegi.",
        "Mengintegrasikan poligon GeoJSON resmi agar visualisasi geospasial dapat disajikan sebagai peta choropleth berdampingan dengan bubble map.",
        "Memverifikasi definisi pencatatan luas karhutla (44,35 juta Ha) serta menyatukan pipeline pengumpulan data berkala dari API resmi BNPB.",
    ]:
        add_numbered(doc, s)

    # ── LAMPIRAN ──────────────────────────────────────────────────────────────
    add_h2(doc, "LAMPIRAN")
    add_body(doc, "https://github.com/wyvernid/Datvis", bold_prefix="Repository Proyek: ", space_after=3)
    add_body(doc, "https://data.bnpb.go.id/dataset/data-bencana-indonesia", bold_prefix="Sumber Dataset Resmi (BNPB): ", space_after=3)
    add_body(doc, "collab/01_Data_Preparation_and_EDA.ipynb (Google Colab) & dashboard/app.py (Streamlit 3 Halaman)", bold_prefix="Artefak Teknis Utama: ", space_after=3)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Laporan DOCX berhasil dibuat: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
