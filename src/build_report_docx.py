"""
Generator Laporan Resmi Proyek UAS Data Visualisasi (.docx)
Struktur 8 BAB wajib sesuai ketentuan Slide 17 Project_UAS_Data_Visualisasi (1).pdf
(target 10-15 halaman) dengan tipografi akademik Times New Roman, A4, margin 1 inci
mengikuti referensi docs/Proposal (4).docx.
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
        run.font.size = Pt(10)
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
            run.font.size = Pt(9.5)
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
    p.paragraph_format.line_spacing = 1.15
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
    p.paragraph_format.line_spacing = 1.15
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
    p.paragraph_format.line_spacing = 1.15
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
    h.paragraph_format.space_before = Pt(4)
    h.paragraph_format.space_after = Pt(8)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_h2(doc: Document, title: str):
    h = doc.add_heading(title, level=2)
    h.paragraph_format.space_before = Pt(8)
    h.paragraph_format.space_after = Pt(3)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_h3(doc: Document, title: str):
    h = doc.add_heading(title, level=3)
    h.paragraph_format.space_before = Pt(5)
    h.paragraph_format.space_after = Pt(2)
    for r in h.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_figure(doc: Document, filename: str, caption: str, width_in: float = 5.8):
    img_path = FIG_DIR / filename
    if img_path.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(3)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(5)
        r = p_cap.add_run(caption)
        r.italic = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)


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
    section.top_margin = Inches(0.95)
    section.bottom_margin = Inches(0.95)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.different_first_page_header_footer = True
    add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    # ── HALAMAN SAMPUL (COVER PAGE) ───────────────────────────────────────────
    for line, sz in [
        ("LAPORAN PROJECT AKHIR MATA KULIAH", 14),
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

    add_h2(doc, "1.1 Latar Belakang")
    add_body(
        doc,
        "Indonesia terletak pada pertemuan tiga lempeng tektonik aktif dunia dan beriklim tropis dengan curah hujan "
        "tinggi, sehingga sangat rentan terhadap bencana hidrometeorologi maupun geologi. Selama periode 2010–2024, "
        "Badan Nasional Penanggulangan Bencana (BNPB) mencatat 45.515 kejadian bencana pada rekapitulasi nasional "
        "menurut jenis bencana (45.560 pada rekap provinsi dan 46.148 pada rekap kabupaten/kota) yang berdampak pada "
        "korban jiwa, pengungsian, kerusakan bangunan, dan kerusakan lahan produktif."
    )
    add_body(
        doc,
        "Data terbuka BNPB tersedia dalam puluhan berkas terpisah dengan format melebar (wide format) sehingga sulit "
        "dibaca tren, distribusi wilayah, maupun korelasi dampaknya secara langsung. Proyek ini menerapkan alur kerja "
        "Problem -> Data -> Preparation -> Visualization -> Dashboard -> Storytelling -> Decision untuk menghasilkan "
        "visualisasi eksploratif dan dashboard interaktif yang mendukung pengambilan keputusan mitigasi bencana."
    )

    add_h2(doc, "1.2 Identifikasi Masalah")
    add_body(
        doc,
        "Permasalahan utama yang diidentifikasi meliputi: (1) belum terintegrasinya tabel kejadian, korban, dan "
        "kerusakan infrastruktur BNPB karena perbedaan struktur serta tingkat wilayah; (2) perlunya pemahaman tren "
        "bencana jangka panjang dan jenis bencana dominan; (3) ketimpangan persebaran risiko antarprovinsi dan "
        "kabupaten/kota; serta (4) perbedaan pola antara bencana berfrekuensi tinggi (hidrometeorologi) dan bencana "
        "berfatalitas tinggi (geologi)."
    )

    add_h2(doc, "1.3 Rumusan Masalah")
    for q in [
        "Bagaimana tren jumlah kejadian bencana di Indonesia selama periode 2010–2024?",
        "Jenis bencana apa yang paling sering terjadi di Indonesia?",
        "Provinsi dan kabupaten/kota mana yang memiliki jumlah kejadian bencana tertinggi serta bagaimana sebarannya?",
        "Bagaimana perbandingan jumlah korban meninggal, hilang, luka-luka, terdampak, dan mengungsi berdasarkan kejadian bencana?",
        "Jenis bencana apa yang menimbulkan dampak korban manusia paling besar?",
        "Bagaimana tingkat kerusakan infrastruktur akibat bencana, baik pada bangunan (unit) maupun luas lahan/sawah (hektar)?",
        "Wilayah mana yang memiliki dampak korban dan kerusakan infrastruktur paling besar serta bagaimana korelasi antarindikator pada tahun 2024?",
    ]:
        add_numbered(doc, q)

    add_h2(doc, "1.4 Tujuan Proyek")
    for t in [
        "Menggabungkan dan membersihkan dataset kebencanaan BNPB periode 2010–2024 menjadi dataset final (.csv dan .xlsx) beserta dokumentasi variabelnya.",
        "Menyusun visualisasi eksploratif (EDA) menggunakan Python sesuai kerangka pemilihan grafik, kejelasan satuan, dan konsistensi warna per jenis bencana.",
        "Membangun dashboard interaktif tiga halaman (Overview, Analysis, serta Geographic & Detail) menggunakan Streamlit dan Plotly.",
        "Menyampaikan minimal lima insight utama (Insight-Evidence-Interpretation-Recommendation), evaluasi etika visualisasi, serta strategi Big Data.",
    ]:
        add_numbered(doc, t)
    add_body(
        doc,
        "Dashboard dan laporan ini ditujukan bagi pemangku kebijakan kebencanaan (BNPB/BPBD), perencana tata ruang "
        "daerah, peneliti serta akademisi kebencanaan, dan masyarakat umum guna mendukung kesiapsiagaan serta alokasi "
        "sumber daya mitigasi berbasis bukti.",
        bold_prefix="Target Pengguna: ",
    )

    # ── BAB 2 DATASET ─────────────────────────────────────────────────────────
    add_h1(doc, "BAB 2 DATASET")

    add_h2(doc, "2.1 Sumber Data dan Cakupan Pengambilan")
    add_body(
        doc,
        "Seluruh dataset diperoleh dari sumber resmi Portal Data BNPB — Data Bencana Indonesia "
        "(https://data.bnpb.go.id/dataset/data-bencana-indonesia) dengan tanggal pengambilan 7 Desember 2026. "
        "Dari 40 berkas Excel (.xlsx) yang diunduh, sebanyak 26 berkas unik memiliki struktur relevan dan digunakan "
        "untuk membentuk empat tabel master bersih, sementara berkas duplikat unduhan, berkas kabupaten 2024 tunggal "
        "(sudah tercakup di rentang 2010–2024), serta 12 berkas proposal RRRP dipisahkan karena struktur dan "
        "cakupannya berbeda."
    )

    add_h2(doc, "2.2 Deskripsi Dataset Final")
    add_styled_table(
        doc,
        ["Nama Dataset (data_clean/)", "Sumber & Periode", "Baris", "Variabel", "Deskripsi Isi"],
        [
            ["master_bencana_jenis_tahun_2010_2024.csv", "14 file BNPB jenis bencana (2010–2024)", "135", "20", "Kejadian, 5 korban, 6 bangunan rusak (unit), 2 luas lahan (Ha) per jenis x tahun."],
            ["master_kejadian_provinsi_2010_2024.csv", "1 file BNPB provinsi (2010–2024)", "570", "6", "Jumlah kejadian per provinsi (38 provinsi x 15 tahun) + Latitude, Longitude."],
            ["master_kejadian_kabupaten_2010_2024.csv", "1 file BNPB kab/kota (2010–2024)", "7.650", "8", "Jumlah kejadian per kab/kota (510 wilayah x 15 tahun) + koordinat & kode provinsi."],
            ["master_provinsi_jenis_2024.csv", "10 file BNPB provinsi x jenis (2024)", "342", "18", "Kejadian, 5 korban, rumah, rumah ibadat, kantor, jembatan rusak tahun 2024."],
        ],
        col_widths=[1.8, 1.35, 0.55, 0.65, 1.9],
    )
    add_body(
        doc,
        "Tabel kabupaten/kota memuat 7.650 baris dan 8 variabel sehingga memenuhi syarat ketentuan minimal 500 baris "
        "dan 5 variabel. Keempat tabel juga diekspor bersama ke dalam satu berkas Excel multi-sheet "
        "(Dataset_Final_Bencana_Indonesia_2010_2024.xlsx)."
    )

    add_h2(doc, "2.3 Kamus Variabel dan Catatan Keterbatasan Data")
    add_styled_table(
        doc,
        ["Variabel", "Tipe Data", "Satuan / Deskripsi"],
        [
            ["Jenis_Bencana", "Kategorikal (Nominal)", "9 kategori resmi Juklak BNPB No. 7 Tahun 2023."],
            ["Tahun", "Temporal", "Periode tahunan 2010–2024."],
            ["Kode_Provinsi, Nama_Provinsi, Kode_Kabupaten, Nama_Kabupaten", "Kategorikal / Geospasial", "Kode wilayah Kemendagri (2 digit provinsi, 4 digit kab/kota) & nama administratif."],
            ["Latitude, Longitude", "Geospasial (Numerik Kontinu)", "Koordinat titik pusat wilayah dari dataset BNPB."],
            ["Jumlah_Kejadian", "Numerik Diskrit", "Banyaknya kejadian bencana (kejadian)."],
            ["Korban_Meninggal, Hilang, Luka, Terdampak, Mengungsi", "Numerik Diskrit", "Jumlah korban manusia (jiwa)."],
            ["Rumah_Rusak, Rumah_Ibadat_Rusak, Faskes_Rusak, Kantor_Rusak, Kios_Rusak, Jembatan_Rusak", "Numerik Diskrit", "Jumlah kerusakan bangunan fisik (unit)."],
            ["Luas_Sawah_Rusak_Ha, Luas_Lahan_Hutan_Rusak_Ha", "Numerik Kontinu", "Luas kerusakan lahan dan sawah (Hektar / Ha)."],
            ["Total_Korban_Jiwa, Total_Fasilitas_Umum_Rusak, Total_Bangunan_Rusak, Total_Luas_Lahan_Rusak_Ha", "Fitur Turunan", "Agregasi penjumlahan per kelompok satuan yang sejenis."],
        ],
        col_widths=[2.1, 1.5, 2.65],
    )
    add_body(
        doc,
        "Catatan keterbatasan data: (1) total kejadian sedikit berbeda antar tabel sumber BNPB (45.515 per jenis; 45.560 "
        "per provinsi; 46.148 per kab/kota) karena sesuai aturan Sheet Keterangan BNPB, kejadian lintas wilayah dihitung "
        "satu kali di level nasional namun dihitung di tiap provinsi/kabupaten terdampak; (2) data provinsi/kabupaten "
        "2010–2024 tidak dipisah per jenis bencana; (3) Total_Fasilitas_Umum_Rusak pada dataset provinsi 2024 hanya "
        "memuat rumah ibadat, kantor, dan jembatan; serta (4) angka kejadian belum dinormalisasi terhadap jumlah "
        "penduduk atau luas wilayah.",
    )

    # ── BAB 3 DATA PREPARATION ────────────────────────────────────────────────
    add_h1(doc, "BAB 3 DATA PREPARATION")

    add_h2(doc, "3.1 Cleaning dan Standardisasi")
    for pre, txt in [
        ("Ekstraksi Sheet Data: ", "Setiap berkas Excel BNPB memiliki Sheet 1 berupa glosarium dan Sheet 2 berupa tabel utama. Pembacaan dilakukan pada sheet_name=1 dengan header=1."),
        ("Penghapusan Baris Kosong dan Baris TOTAL: ", "Baris kosong di akhir tabel serta baris rekapitulasi TOTAL (dengan kode wilayah kosong) dihapus untuk mencegah penghitungan ganda."),
        ("Standardisasi Teks dan Kode Wilayah: ", "Nama jenis bencana, provinsi, dan kabupaten diseragamkan ke huruf kapital tanpa spasi berlebih. Kode provinsi diformat 2 digit (zfill(2)) dan kode kabupaten 4 digit (zfill(4))."),
        ("Penanganan Missing Value dan Nilai Nol: ", "Verifikasi pada seluruh berkas sumber menunjukkan bahwa sel kosong (NaN) pada tabel nasional maupun provinsi 2024 seluruhnya terjadi pada kombinasi tanpa kejadian bencana (Jumlah_Kejadian = 0), sedangkan tabel lebar provinsi/kabupaten 2010–2024 sudah terisi nol oleh BNPB. Oleh karena itu konversi NaN menjadi 0 tepat dilakukan tanpa menghilangkan kejadian nyata."),
    ]:
        add_numbered(doc, txt, bold_prefix=pre)

    add_h2(doc, "3.2 Transformasi dan Penggabungan Data")
    add_body(
        doc,
        "Seluruh tabel awal berbentuk melebar (wide format) dengan kolom tahun 2010–2024 atau kolom jenis bencana. "
        "Dilakukan transformasi unpivot (melt) menjadi format panjang (long format), lalu penggabungan (merge) "
        "hanya pada tabel yang memiliki kunci penghubung identik: (Jenis_Bencana, Tahun) untuk 14 berkas 2010–2024, "
        "dan (Kode_Provinsi, Jenis_Bencana) untuk 10 berkas provinsi 2024. Tabel provinsi dan kabupaten tidak digabung "
        "secara paksa ke tabel nasional agar tidak terjadi duplikasi angka (double counting). Untuk analisis distribusi "
        "wilayah, diterapkan pula transformasi binning interval tetap (1–50, 51–100, 101–250, 251–500, >500 kejadian)."
    )

    add_h2(doc, "3.3 Pemeriksaan Kualitas Data dan Outlier")
    add_body(
        doc,
        "Pemeriksaan akhir terhadap keempat tabel master menunjukkan 0 missing value, 0 duplikat kunci, dan seluruh "
        "koordinat berada pada batas wilayah Indonesia. Analisis outlier metode IQR mendeteksi 5 baris ekstrem pada "
        "Jumlah_Kejadian (batas atas 1.471), 10 baris pada Korban_Meninggal (batas atas 235), dan 8 baris pada "
        "Rumah_Rusak (batas atas 34.999), seperti Tsunami dan Gempabumi 2018. Selain itu, audit sel mentah menemukan "
        "bahwa 99,3% kerusakan lahan Karhutla (44.041.216,5 Ha) berasal dari satu sel tahun 2012 (49 kejadian). Nilai "
        "asli tetap dipertahankan demi ketertelusuran ke BNPB, namun total tanpa sel 2012 (3.989.005 Ha) turut "
        "diungkap dan disediakan sebagai toggle pada dashboard.",
    )

    # ── BAB 4 EXPLORATORY DATA VISUALIZATION ──────────────────────────────────
    add_h1(doc, "BAB 4 EXPLORATORY DATA VISUALIZATION")

    add_h2(doc, "4.1 Kerangka Pemilihan Grafik dan Konsistensi Warna")
    add_body(
        doc,
        "Pemilihan grafik pada tahap EDA dan dashboard mengikuti kerangka materi Data dan Jenis Grafik: Line chart "
        "untuk tren waktu, Area chart khusus tren kumulatif, Horizontal Bar chart untuk perbandingan kategori (<10 kategori), "
        "Pie chart dibatasi maksimal 5 kategori (4 teratas + Lainnya), Histogram dan Box plot untuk sebaran, "
        "Scatter plot tepat untuk 2 variabel numerik (X != Y), serta Heatmap untuk matriks korelasi Spearman. "
        "Untuk menjaga konsistensi warna di seluruh halaman, setiap jenis bencana memiliki satu warna tetap: Banjir "
        "(#1D4ED8 Biru), Cuaca Ekstrem (#0284C7 Biru Langit), Tanah Longsor (#D97706 Oranye), Karhutla (#DC2626 Merah), "
        "Kekeringan (#CA8A04 Kuning Emas), Gelombang Pasang (#0D9488 Teal), Gempabumi (#78350F Coklat), Erupsi "
        "(#9333EA Ungu), dan Tsunami (#1E293B Hitam Arang)."
    )

    add_h2(doc, "4.2 Visualisasi Eksploratif dan Interpretasi")

    add_h3(doc, "1. Tren Jumlah Kejadian Bencana Nasional (2010–2024)")
    add_body(
        doc,
        "Alasan pemilihan: Line chart tanpa area fill dipilih untuk data temporal per tahun dengan sumbu Y mulai dari nol. "
        "Interpretasi: Kejadian naik dari 1.945 (2010) menjadi puncak 5.402 (2021) dan 5.400 (2023), lalu turun ke 3.472 pada 2024."
    )
    add_figure(doc, "01_tren_kejadian_2010_2024.png", "Gambar 4.1 Tren Jumlah Kejadian Bencana di Indonesia Tahun 2010–2024.")

    add_h3(doc, "2. Peringkat Jenis Bencana Paling Sering Terjadi (2010–2024)")
    add_body(
        doc,
        "Alasan pemilihan: Horizontal bar chart memudahkan pengurutan 9 kategori berlabel panjang. "
        "Interpretasi: Banjir (15.039; 33,0%), Cuaca Ekstrem (13.156; 28,9%), dan Tanah Longsor (9.000; 19,8%) menyumbang 81,7% kejadian."
    )
    add_figure(doc, "02_ranking_jenis_bencana.png", "Gambar 4.2 Peringkat Jenis Bencana dengan Pewarnaan Konsisten per Kategori.")

    add_h3(doc, "3. Perbandingan Korban Manusia Menurut Jenis Bencana")
    add_body(
        doc,
        "Alasan pemilihan: Multi-panel bar chart memisahkan skala ribuan jiwa (meninggal & hilang) dari jutaan jiwa (terdampak & mengungsi). "
        "Interpretasi: Tsunami (7 kejadian) menewaskan 4.570 jiwa dan menghilangkan 739 jiwa, sedangkan Banjir (39,10 juta) dan Kekeringan (23,28 juta) mendominasi korban terdampak. "
        "Kategori terdampak dan mengungsi dapat saling tumpang tindih sehingga tidak dijumlahkan sebagai korban unik."
    )
    add_figure(doc, "03_korban_per_jenis_bencana.png", "Gambar 4.3 Perbandingan Dampak Korban Manusia Menurut Jenis Bencana.")

    add_h3(doc, "4. Wilayah Kejadian Tertinggi: Top 10 Provinsi dan Top 15 Kabupaten/Kota")
    add_body(
        doc,
        "Alasan pemilihan: Paired horizontal bar chart menampilkan peringkat makro (provinsi) dan mikro (kabupaten/kota). "
        "Interpretasi: Jawa Tengah (8.344), Jawa Barat (7.935), dan Jawa Timur (5.012) menjadi 3 provinsi teratas; Kabupaten Bogor (1.811) tertinggi nasional."
    )
    add_figure(doc, "04_top_provinsi_dan_kabupaten.png", "Gambar 4.4 Top 10 Provinsi dan Top 15 Kabupaten/Kota Kejadian Bencana (2010–2024).")

    add_h3(doc, "5. Kerusakan Infrastruktur Bangunan (Unit) vs Luas Lahan (Hektar)")
    add_body(
        doc,
        "Alasan pemilihan: Pemisahan panel menjaga akurasi satuan unit vs hektar. "
        "Interpretasi: Gempabumi (297 kejadian) merusak 446.288 rumah (terbanyak). Pada luas lahan, Karhutla tercatat "
        "44,35 juta Ha (92,3%), namun 44,04 juta Ha di antaranya berasal dari satu sel tahun 2012 (tanpa sel 2012, "
        "total seluruh jenis adalah 3,99 juta Ha dan Banjir tertinggi sebesar 2,99 juta Ha)."
    )
    add_figure(doc, "05_kerusakan_bangunan_vs_lahan.png", "Gambar 4.5 Dampak Kerusakan Bangunan (Unit) vs Luas Lahan dan Sawah (Hektar).")

    add_h3(doc, "6. Matriks Korelasi Spearman Antar Indikator Dampak (2024)")
    add_body(
        doc,
        "Alasan pemilihan: Heatmap korelasi Spearman (skala diverging RdYlGn, -1 s.d. +1, n = 38 provinsi) memetakan "
        "korelasi antar 8 indikator numerik secara simultan dan lebih tahan terhadap outlier dibanding Pearson. "
        "Interpretasi: Pasangan tertinggi ialah Meninggal vs Luka (r=0,82) dan Kejadian vs Terdampak (r=0,80). "
        "Pemeriksaan Kejadian vs Rumah Rusak menunjukkan Spearman r=0,515 (n=38) dan r=0,508 (n=36 tanpa nol), "
        "sedangkan Pearson melonjak ke r=0,691 akibat outlier. Hubungan kuat bukan bukti sebab-akibat."
    )
    add_figure(doc, "06_heatmap_korelasi.png", "Gambar 4.6 Matriks Korelasi Spearman Antar Indikator Dampak (38 Provinsi, 2024).")

    add_h3(doc, "7. Hubungan Jumlah Kejadian vs Rumah Rusak per Provinsi (2024)")
    add_body(
        doc,
        "Alasan pemilihan: Scatter plot 2 variabel (X != Y) dengan skala logaritmik Y dan garis tren OLS (log10 Y) "
        "menguji kecenderungan hubungan dengan tetap mempertahankan outlier ekstrem. "
        "Interpretasi: Jawa Barat mencatat kejadian (457) dan rumah rusak (30.228) terbanyak, sedangkan Sumatera Barat "
        "(98 kejadian) mengalami kerusakan 13.010 rumah (r Spearman = 0,51, bukan sebab-akibat)."
    )
    add_figure(doc, "07_scatter_kejadian_vs_rumah_rusak_2024.png", "Gambar 4.7 Scatter Plot Kejadian vs Rumah Rusak per Provinsi Tahun 2024.")

    add_h3(doc, "8. Distribusi Frekuensi, Binning, dan Box Plot Kabupaten/Kota")
    add_body(
        doc,
        "Alasan pemilihan: Histogram (Q1=27, Median=57, Q3=112) dan binning interval tetap memperlihatkan sebaran menceng "
        "kanan pada 510 kabupaten/kota, sedangkan Box plot membandingkan median, kuartil Q1–Q3, dan outlier kab/kota "
        "pada 6 provinsi terpilih dengan kab/kota terbanyak (jarak vertikal skala log mewakili rasio kelipatan, bukan selisih absolut)."
    )
    add_figure(doc, "08_histogram_distribusi_kabupaten.png", "Gambar 4.8 Histogram dan Binning Total Kejadian pada 510 Kabupaten/Kota.")
    add_figure(doc, "09_boxplot_provinsi.png", "Gambar 4.9 Box Plot Sebaran Kejadian per Kab/Kota pada 6 Provinsi Terpilih.")

    # ── BAB 5 INTERACTIVE DASHBOARD ───────────────────────────────────────────
    add_h1(doc, "BAB 5 INTERACTIVE DASHBOARD")

    add_h2(doc, "5.1 Desain Arsitektur Tiga Halaman")
    add_body(
        doc,
        "Dashboard dibangun menggunakan Python (Streamlit + Plotly) dengan struktur modular terpisah pada "
        "dashboard/app.py, dashboard/utils.py, serta tiga halaman utama sesuai Shneiderman's Mantra "
        "(overview first, zoom and filter, details on demand):"
    )
    add_styled_table(
        doc,
        ["Halaman Dashboard", "File Modul", "Komponen Visual & Fitur Interaksi"],
        [
            ["1. Overview", "pages/1_Overview.py", "5 kartu KPI; toggle tren Tahunan (Line) vs Kumulatif (Area); switch Bar (warna konsisten) vs Pie (4 teratas + Lainnya); tren Line dampak korban/kerusakan."],
            ["2. Analysis", "pages/2_Analysis.py", "5 tab: Peringkat & Multi-Line (maks. 4 sorotan), Korban & Infrastruktur (unit vs Ha, toggle log), Top-N Provinsi & Kab/Kota (maks. 15), Distribusi (Histogram, Box, Binning), serta Matriks Korelasi & Scatter 2 Variabel."],
            ["3. Geographic & Detail", "pages/3_Geographic_Detail.py", "4 mode peta (Kab/Kota, Provinsi, Dampak 2024, Animasi Provinsi per Tahun); gaya peta Kontras vs Carto; drill-down Provinsi -> Kab/Kota; pencarian (regex=False) & unduh CSV."],
        ],
        col_widths=[1.4, 1.6, 3.25],
    )

    add_h2(doc, "5.2 Filter, Interaksi, dan Visualisasi Geospasial")
    add_body(
        doc,
        "Filter global pada sidebar (rentang tahun 2010–2024, multiselect jenis bencana, toggle pengecualian anomali "
        "Karhutla 2012, serta tombol Reset Filter on_click) memperbarui grafik secara reaktif. Filter jenis bencana "
        "berlaku pada ringkasan nasional serta peta dan KPI dampak provinsi tahun 2024 (tetap), dengan peringatan jelas "
        "bila tahun 2024 berada di luar rentang slider. Pada halaman Geographic & Detail, peta titik lokasi representatif "
        "(bukan batas administrasi) memakai palet kontras tinggi Oranye-Maroon (#F97316 s.d. #450A0A) dengan bingkai "
        "gelap (#0F172A), legenda ukuran titik, serta tabel kabupaten/kota berperingkat dan ekspor CSV yang mencantumkan "
        "periode serta total kejadian."
    )

    add_h2(doc, "5.3 Perspektif Big Data (Skala Jutaan Baris)")
    add_body(
        doc,
        "Mengacu pada karakteristik Big Data 5V (Volume, Velocity, Variety, Veracity, Value), apabila data berkembang "
        "hingga jutaan baris (misalnya laporan harian tingkat desa atau sensor IoT real-time), tantangan overplotting, "
        "latensi render, dan cognitive overload ditangani melalui: (1) pra-agregasi dan downsampling dengan sliding window "
        "sebelum rendering; (2) filtering pada lapisan query; (3) stratified sampling pada scatter plot jutaan titik; "
        "(4) binning interval tetap, heatmap kepadatan, dan hexbin geografis; (5) reduksi dimensi (PCA, t-SNE, UMAP) "
        "untuk clustering profil risiko wilayah; serta (6) integrasi mesin pemrosesan Spark/Elasticsearch dengan "
        "Apache Superset, Kibana, Grafana, atau Datashader."
    )

    # ── BAB 6 DATA STORYTELLING ───────────────────────────────────────────────
    add_h1(doc, "BAB 6 DATA STORYTELLING")

    add_body(
        doc,
        "Seluruh temuan dirumuskan dalam enam insight utama menggunakan pola terstruktur Insight -> Evidence -> "
        "Interpretation -> Recommendation:"
    )
    add_styled_table(
        doc,
        ["Insight", "Evidence (Bukti Visual)", "Interpretation", "Recommendation"],
        [
            [
                "1. Kejadian naik dari 1.945 (2010) ke puncak 5.402 (2021) dan 5.400 (2023), lalu turun ke 3.472 (2024).",
                "Gambar 4.1 (Line Chart Tren Kejadian).",
                "Frekuensi terekam meningkat >2,5x dalam satu dekade; sebagian kenaikan dapat mencerminkan perbaikan pelaporan daerah.",
                "Perkuat sistem peringatan dini berbasis cuaca/iklim dan audit konsistensi pelaporan antar-BPBD.",
            ],
            [
                "2. Banjir (15.039), Cuaca Ekstrem (13.156), dan Tanah Longsor (9.000) menyumbang 81,7% kejadian.",
                "Gambar 4.2 (Bar Chart Jenis Bencana).",
                "Risiko harian didominasi bencana hidrometeorologi yang berkaitan dengan curah hujan, drainase, dan tata guna lahan.",
                "Prioritaskan normalisasi DAS, penertiban tata ruang lereng rawan longsor, dan perbaikan drainase kota.",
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
                "Kepadatan penduduk di Jawa memperbesar eksposur, namun angka mentah belum dinormalisasi per penduduk/luas.",
                "Prioritaskan kesiapsiagaan di klaster wilayah padat sekaligus terapkan normalisasi per kapita pada kajian lanjutan.",
            ],
            [
                "5. Karhutla mencatat 44,35 juta Ha kerusakan lahan (99,3% berasal dari satu sel 2012: 44,04 juta Ha); tanpa 2012 total 3,99 juta Ha dipimpin Banjir (2,99 juta Ha).",
                "Gambar 4.3 (Terdampak) & Gambar 4.5 (Luas Lahan).",
                "Nilai ekstrem 2012 memengaruhi agregat lahan secara drastis sehingga perlu ditinjau baik dengan maupun tanpa anomali; sementara Kekeringan & Banjir berdampak pada puluhan juta jiwa.",
                "Verifikasi pencatatan luas Karhutla 2012 ke sumber BNPB dan perkuat patroli lahan gambut serta irigasi tahan kekeringan.",
            ],
            [
                "6. Pada 2024, Jawa Barat terbanyak rumah rusak (30.228), sedangkan Sumatera Barat paling fatal (119 meninggal; 109.647 mengungsi) dari 98 kejadian.",
                "Gambar 4.6 (Heatmap Korelasi) & Gambar 4.7 (Scatter Plot 2024).",
                "Frekuensi kejadian tidak selalu sebanding dengan fatalitas; jenis bencana lokal sangat menentukan keparahan dampak.",
                "Gunakan indeks risiko gabungan (frekuensi, fatalitas, dan kerusakan hunian) dalam penentuan prioritas mitigasi.",
            ],
        ],
        col_widths=[1.45, 1.2, 1.7, 1.9],
    )

    # ── BAB 7 ETIKA VISUALISASI ──────────────────────────────────────────────
    add_h1(doc, "BAB 7 ETIKA VISUALISASI")

    add_h2(doc, "7.1 Pencegahan Misleading Visualization")
    add_body(
        doc,
        "Seluruh grafik batang dan garis wajib dimulai dari nol (rangemode='tozero' / set_ylim(0, ...)) agar "
        "perbedaan kecil tidak tampak dilebih-lebihkan. Skala logaritmik hanya digunakan pada scatter plot, box plot, "
        "dan bar luas lahan yang memiliki rentang nilai ekstrem serta selalu diberi label 'skala log' secara eksplisit. "
        "Selain itu, satuan yang berbeda tidak pernah dicampur dalam satu sumbu (korban ribuan vs jutaan; kerusakan "
        "bangunan dalam unit vs luas lahan dalam hektar), pie chart dibatasi maksimal lima irisan (4 teratas + Lainnya), "
        "dan area chart hanya digunakan untuk tren kumulatif.",
    )

    add_h2(doc, "7.2 Privasi Data (Data Privacy)")
    add_body(
        doc,
        "Seluruh analisis dan tampilan dashboard hanya menggunakan data agregat resmi tingkat nasional, provinsi, dan "
        "kabupaten/kota. Tidak ada data identitas pribadi korban, data medis individu, maupun informasi sensitif personal "
        "yang disimpan atau ditampilkan sehingga kerahasiaan individu terjaga sepenuhnya.",
    )

    add_h2(doc, "7.3 Transparansi Sumber Data (Data Source)")
    add_body(
        doc,
        "Sumber resmi 'Portal Data BNPB — Data Bencana Indonesia (2010–2024)' beserta tanggal pengambilan data "
        "(7 Desember 2026) dan tautan repositori kode didokumentasikan secara lengkap pada laporan ini, header "
        "notebook analisis, dan dokumentasi proyek agar seluruh angka tetap dapat ditelusuri ulang tanpa membebani "
        "tampilan grafik dashboard dengan teks berulang.",
    )

    add_h2(doc, "7.4 Pertimbangan Etis, Konsistensi Warna, dan Keterbatasan")
    add_body(
        doc,
        "Setiap jenis bencana menggunakan warna tetap di seluruh halaman (misalnya Banjir biru #1D4ED8, Gempabumi "
        "coklat #78350F, dan Karhutla merah #DC2626), sedangkan peta menggunakan palet kontras tinggi dengan bingkai "
        "marker gelap (#0F172A) dan opasitas 0,82 agar kelompok titik padat tetap terbaca tanpa bias visual. Secara etis, "
        "laporan turut mengungkap keterbatasan data agar pembaca tidak menyalahartikan angka: frekuensi mentah wilayah "
        "belum dinormalisasi terhadap jumlah penduduk atau luas wilayah, total kejadian sedikit berbeda antar file sumber "
        "BNPB sesuai aturan lintas wilayah, sel Karhutla 2012 bernilai ekstrem dan dapat ditinjau via toggle dashboard, "
        "korban terdampak dan mengungsi tidak dijumlahkan sebagai korban unik karena dapat tumpang tindih, "
        "serta korelasi kuat antarindikator tidak disimpulkan sebagai hubungan sebab-akibat.",
    )

    # ── BAB 8 KESIMPULAN DAN REKOMENDASI ──────────────────────────────────────
    add_h1(doc, "BAB 8 KESIMPULAN DAN REKOMENDASI")

    add_h2(doc, "8.1 Kesimpulan")
    add_body(
        doc,
        "Selama periode 2010–2024, Indonesia mencatat 45.515 kejadian bencana dengan frekuensi yang didominasi oleh "
        "bencana hidrometeorologi (81,7%) dan konsentrasi spasial tertinggi di Pulau Jawa (Jawa Tengah, Jawa Barat, "
        "Jawa Timur, serta Kabupaten Bogor). Sebaliknya, fatalitas tertinggi per kejadian ditimbulkan oleh Tsunami "
        "(4.570 meninggal dari 7 kejadian), kerusakan rumah terbanyak oleh Gempabumi (446.288 unit), dan kerusakan lahan "
        "terluas oleh Karhutla (44,35 juta Ha). Penerapan pipeline data preparation yang menjaga kunci penghubung "
        "valid, audit kesesuaian grafik, konsistensi warna per jenis bencana, serta dashboard interaktif tiga halaman "
        "berhasil menghasilkan insight yang terukur untuk mendukung pengambilan keputusan mitigasi."
    )

    add_h2(doc, "8.2 Rekomendasi")
    for s in [
        "Mengintegrasikan data jumlah penduduk dan luas wilayah tiap kabupaten/kota untuk menormalisasi tingkat kejadian per 100.000 jiwa atau per kilometer persegi.",
        "Menambahkan poligon batas wilayah GeoJSON resmi untuk melengkapi visualisasi bubble map dengan peta choropleth.",
        "Melakukan verifikasi definisi pencatatan luas karhutla (44,35 juta Ha) serta mengotomatiskan pembaruan data berkala dari API resmi BNPB (DIBI).",
    ]:
        add_numbered(doc, s)

    add_h2(doc, "LAMPIRAN")
    add_body(doc, "https://github.com/wyvernid/Datvis", bold_prefix="Repository Proyek: ", space_after=3)
    add_body(doc, "https://data.bnpb.go.id/dataset/data-bencana-indonesia", bold_prefix="Sumber Dataset Resmi (BNPB): ", space_after=3)
    add_body(doc, "collab/01_Data_Preparation_and_EDA.ipynb & dashboard/app.py", bold_prefix="Notebook & Dashboard Interaktif: ", space_after=3)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Laporan DOCX 8 BAB berhasil dibuat: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
