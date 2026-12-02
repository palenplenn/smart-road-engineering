
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
from datetime import datetime
from pathlib import Path

# =========================================================
# 1. KONFIGURASI APLIKASI
# =========================================================

st.set_page_config(
    page_title="Smart Road Engineering",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Path absolut agar database selalu berada di folder yang sama dengan app.py
DB_NAME = str(Path(__file__).resolve().parent / "smart_road.db")

# =========================================================
# 2. DATABASE SQLITE3
# =========================================================

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            modul TEXT,
            proyek TEXT,
            detail TEXT,
            hasil REAL,
            satuan TEXT,
            biaya REAL
        )
    """)

    conn.commit()
    conn.close()


def save_history(modul, proyek, detail, hasil, satuan, biaya=0):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history
        (tanggal, modul, proyek, detail, hasil, satuan, biaya)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        modul,
        proyek,
        detail,
        hasil,
        satuan,
        biaya
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM history ORDER BY id DESC",
        conn
    )

    conn.close()
    return df


def update_history(row_id, proyek, detail, hasil, satuan, biaya):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE history
        SET proyek = ?, detail = ?, hasil = ?, satuan = ?, biaya = ?
        WHERE id = ?
    """, (proyek, detail, hasil, satuan, biaya, int(row_id)))

    conn.commit()
    conn.close()


def delete_history_one(row_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM history WHERE id = ?", (int(row_id),))

    conn.commit()
    conn.close()


init_db()

# =========================================================
# 3. CSS / DESAIN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stHeader"] {
    background-color:#073B3A !important;
}

.stApp, .stApp * {
    color:#ffffff !important;
}

[data-testid="stSidebar"] {
    background-color:#0B6E4F !important;
}

[data-testid="stSidebar"] > div {
    background-color:#0B6E4F !important;
}

[data-testid="stNotification"], [data-testid="stAlert"] {
    background-color:#0B6E4F !important;
    border:1px solid #6BBF59 !important;
}

[data-baseweb="select"] > div,
[data-baseweb="input"],
[data-testid="stNumberInput"] input,
[data-baseweb="popover"],
[role="listbox"], [role="option"] {
    background-color:#0B6E4F !important;
    border-color:#6BBF59 !important;
}

.stApp input, .stApp textarea {
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
}

[data-testid="stButton"] button {
    background-color:#08A045 !important;
    border:1px solid #6BBF59 !important;
}

[data-testid="stButton"] button:hover {
    background-color:#21D375 !important;
}

[data-testid="stSlider"] [role="slider"] {
    background-color:#21D375 !important;
}

[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color:#ffffff !important;
}

.hero {
    background:linear-gradient(120deg,#08A045,#21D375);
    padding:28px 32px;
    border-radius:18px;
    margin-bottom:22px;
}

.hero h1 {
    color:#ffffff;
    margin:0;
    font-size:2.1rem;
}

.hero p {
    color:#ffffff;
    margin:8px 0 0 0;
}

.metric {
    background:#0B6E4F;
    border:1px solid #6BBF59;
    border-radius:14px;
    padding:18px 20px;
    min-height:110px;
}

.metric-label {
    color:#ffffff;
    font-size:.85rem;
    font-weight:600;
}

.metric-value {
    color:#ffffff;
    font-size:1.65rem;
    font-weight:800;
    margin-top:7px;
}

.panel {
    background:#0B6E4F;
    border:1px solid #6BBF59;
    border-radius:16px;
    padding:20px;
    margin:10px 0 18px 0;
}

.small-note {
    font-size:.85rem;
}

.layer {
    padding:14px 18px;
    color:#ffffff;
    font-weight:700;
    text-align:center;
    margin:4px 0;
    border-radius:7px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 4. SESSION STATE
# =========================================================

if "confirm_delete_id" not in st.session_state:
    st.session_state.confirm_delete_id = None

# =========================================================
# 5. NAVIGASI
# =========================================================

with st.sidebar:
    st.markdown("## 🛣️ SMART ROAD")
    st.caption("ENGINEERING WORKSPACE")

    page = st.radio(
        "NAVIGASI",
        [
            "Dashboard",
            "Road Calculator",
            "Asphalt Selector",
            "Pavement Design",
            "Cost Estimator",
            "Project History",
            "Engineering Guide"
        ]
    )

    st.markdown("---")
    st.caption("Civil Engineering • Road & Pavement")
    st.caption("Versi prototipe 2.0")

# =========================================================
# 6. FUNGSI UTAMA
# =========================================================

def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1>'
        f'<p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )


def metric(label, value):
    st.markdown(
        f'<div class="metric"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True
    )


def rupiah(value):
    return "Rp " + f"{value:,.0f}".replace(",", ".")


def dark_fig(figsize):
    """Membuat figure Matplotlib bertema gelap sesuai aplikasi."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#073B3A")
    ax.set_facecolor("#073B3A")
    ax.tick_params(colors="white")

    for spine in ax.spines.values():
        spine.set_visible(False)

    return fig, ax


# =========================================================
# 7. DASHBOARD
# =========================================================

if page == "Dashboard":

    hero(
        "Smart Road Engineering",
        "Intelligent Road Design & Pavement Calculator"
    )

    st.markdown("### Selamat datang di Engineering Workspace")

    st.write(
        "Platform perhitungan awal konstruksi jalan untuk membantu "
        "memahami kebutuhan material, lapisan perkerasan, "
        "dan estimasi biaya."
    )

    history_df = get_history()

    c1, c2, c3 = st.columns(3)

    with c1:
        metric("MODUL APLIKASI", "7 Modul")

    with c2:
        metric("FOKUS PERHITUNGAN", "Jalan & Aspal")

    with c3:
        metric("DATA TERSIMPAN", f"{len(history_df)} Data")

    st.markdown("### Mulai dari modul")

    cards = [
        ("📐 Road Calculator",
         "Hitung luas, volume, dan berat campuran aspal."),

        ("🧪 Asphalt Selector",
         "Pelajari opsi campuran berdasarkan kondisi lingkungan."),

        ("🧱 Pavement Design",
         "Lihat susunan lapisan perkerasan jalan."),

        ("💰 Cost Estimator",
         "Buat estimasi biaya material dan pekerjaan."),

        ("🗃️ Project History",
         "Lihat riwayat perhitungan yang tersimpan."),
    ]

    cols = st.columns(2)

    for i, (title, desc) in enumerate(cards):
        with cols[i % 2]:
            st.markdown(
                f'<div class="panel"><h3>{title}</h3>'
                f'<p>{desc}</p></div>',
                unsafe_allow_html=True
            )

    st.info(
        "Pilih modul melalui navigasi di sisi kiri. "
        "Hasil aplikasi merupakan estimasi pembelajaran."
    )

# =========================================================
# 8. ROAD CALCULATOR
# =========================================================

elif page == "Road Calculator":

    hero(
        "Road Calculator",
        "Perhitungan geometri dan kebutuhan campuran aspal"
    )

    st.markdown("### Input data jalan")

    project = st.text_input(
        "Nama proyek",
        "Proyek Jalan 1"
    )

    a, b = st.columns(2)

    with a:
        length = st.number_input(
            "Panjang jalan (m)",
            min_value=1.0,
            value=500.0,
            step=10.0
        )

        width = st.number_input(
            "Lebar jalan (m)",
            min_value=1.0,
            value=7.0,
            step=0.5
        )

    with b:
        thickness_cm = st.number_input(
            "Ketebalan lapisan aspal (cm)",
            min_value=1.0,
            value=5.0,
            step=0.5
        )

        density = st.number_input(
            "Massa jenis campuran (ton/m³)",
            min_value=1.0,
            value=2.3,
            step=0.05
        )

    waste = st.slider(
        "Faktor tambahan / waste (%)",
        0, 15, 3
    )

    # RUMUS PERHITUNGAN

    area = length * width

    volume = area * thickness_cm / 100

    mass = volume * density

    mass_with_waste = mass * (1 + waste / 100)

    # HASIL

    st.markdown("### Hasil perhitungan")

    x1, x2, x3, x4 = st.columns(4)

    with x1:
        metric("LUAS JALAN", f"{area:,.2f} m²")

    with x2:
        metric("VOLUME ASPAL", f"{volume:,.2f} m³")

    with x3:
        metric("BERAT TEORITIS", f"{mass:,.2f} ton")

    with x4:
        metric("BERAT + WASTE", f"{mass_with_waste:,.2f} ton")

    st.markdown("### Tabel rincian")

    road_df = pd.DataFrame([
        ["Luas jalan", "Panjang × Lebar", f"{area:,.2f}", "m²"],
        ["Volume aspal", "Luas × Tebal", f"{volume:,.2f}", "m³"],
        ["Berat teoritis", "Volume × Massa jenis", f"{mass:,.2f}", "ton"],
        [
            "Berat + waste",
            f"Berat teoritis × (1 + {waste}%)",
            f"{mass_with_waste:,.2f}",
            "ton"
        ],
    ], columns=["Komponen", "Rumus", "Nilai", "Satuan"])

    st.dataframe(road_df, hide_index=True, width="stretch")

    st.markdown("### Diagram kebutuhan aspal")

    fig, ax = dark_fig((8, 3.8))

    road_labels = ["Berat teoritis", "Berat + waste"]
    road_values = [mass, mass_with_waste]

    road_bars = ax.bar(road_labels, road_values, color=["#6BBF59", "#21D375"], width=0.5)

    for bar, value in zip(road_bars, road_values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:,.2f} ton",
            ha="center",
            va="bottom",
            color="white",
            fontweight="bold"
        )

    ax.set_ylim(0, max(road_values) * 1.18)
    ax.set_ylabel("Berat (ton)", color="white")
    ax.grid(axis="y", color="#6BBF59", alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.success(
        f"Estimasi kebutuhan campuran aspal: "
        f"{mass_with_waste:,.2f} ton"
    )

    st.caption(
        "Asumsi: satu lapis berbentuk persegi panjang, "
        "ketebalan seragam, dan massa jenis merupakan nilai input."
    )

    if st.button("💾 Simpan Perhitungan", key="save_road"):

        detail = (
            f"Panjang={length} m; Lebar={width} m; "
            f"Tebal={thickness_cm} cm; "
            f"Massa jenis={density} ton/m3; Waste={waste}%"
        )

        save_history(
            "Road Calculator",
            project,
            detail,
            mass_with_waste,
            "ton",
            0
        )

        st.success("Perhitungan berhasil disimpan ke SQLite3.")

# =========================================================
# 9. ASPHALT SELECTOR + MATPLOTLIB
# =========================================================

elif page == "Asphalt Selector":

    hero(
        "Asphalt Selector",
        "Penyaringan awal jenis campuran perkerasan berdasarkan kondisi proyek"
    )

    st.warning(
        "Rekomendasi ini bersifat edukatif. Pemilihan campuran final "
        "memerlukan data lalu lintas, iklim, drainase, agregat, "
        "hasil desain campuran, dan standar yang berlaku."
    )

    c1, c2 = st.columns(2)

    with c1:
        climate_sel = st.multiselect(
            "Kondisi iklim (boleh lebih dari satu)",
            ["Curah hujan tinggi", "Suhu panas", "Iklim relatif sedang"],
            default=["Iklim relatif sedang"]
        )

        traffic = st.selectbox(
            "Beban lalu lintas",
            ["Rendah", "Sedang", "Tinggi"]
        )

    with c2:
        location = st.selectbox(
            "Lingkungan jalan",
            ["Perkotaan", "Antarkota", "Pegunungan", "Kawasan industri"]
        )

        drainage = st.selectbox(
            "Kondisi drainase",
            ["Baik", "Sedang", "Buruk"]
        )

    # FLAG TURUNAN DARI INPUT

    rainy = "Curah hujan tinggi" in climate_sel
    hot = "Suhu panas" in climate_sel
    drainage_issue = drainage in ("Sedang", "Buruk")

    # INDIKATOR EVALUASI

    st.markdown("### Grafik Indikator Evaluasi Lanjutan")

    indicators = [
        ("Beban lalu lintas tinggi", traffic == "Tinggi"),
        ("Curah hujan / drainase", rainy or drainage_issue),
        ("Suhu panas (rutting)", hot),
        ("Kawasan perkotaan", location == "Perkotaan"),
        ("Jalan antarkota", location == "Antarkota"),
        ("Kawasan pegunungan", location == "Pegunungan"),
        ("Kawasan industri", location == "Kawasan industri"),
    ]

    labels = [item[0] for item in indicators]

    values = [1 if item[1] else 0 for item in indicators]

    # MATPLOTLIB

    fig, ax = plt.subplots(figsize=(10, 5.5))

    fig.patch.set_facecolor("#073B3A")

    ax.set_facecolor("#073B3A")

    bars = ax.barh(
        labels,
        values,
        color=[
            "#21D375" if value == 1 else "#6BBF59"
            for value in values
        ],
        height=0.55
    )

    for bar, value in zip(bars, values):

        label = (
            "Perlu ditinjau"
            if value == 1
            else "Tidak terpicu"
        )

        ax.text(
            0.05,
            bar.get_y() + bar.get_height() / 2,
            label,
            va="center",
            color="white",
            fontsize=10,
            fontweight="bold"
        )

    ax.set_xlim(0, 1.4)

    ax.set_xticks([0, 1])

    ax.set_xticklabels(
        ["Tidak terpicu", "Perlu ditinjau"],
        color="white"
    )

    ax.tick_params(axis="y", colors="white")

    ax.tick_params(axis="x", colors="white")

    ax.set_title(
        "Evaluasi Kondisi Lingkungan dan Lalu Lintas",
        color="white",
        fontsize=13,
        fontweight="bold"
    )

    ax.grid(
        axis="x",
        color="#6BBF59",
        alpha=0.3
    )

    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

    st.caption(
        "Grafik menunjukkan kondisi yang perlu ditinjau berdasarkan "
        "input pengguna. Grafik bukan penilaian teknis final."
    )

    # ANALISIS

    if st.button("Analisis rekomendasi", type="primary"):

        suggestions = []

        if traffic == "Tinggi":

            suggestions.append((
                "SMA atau AC-WC yang dirancang sesuai beban",
                "Pertimbangkan ketahanan deformasi dan mutu agregat "
                "untuk lalu lintas berat."
            ))

        elif traffic == "Sedang":

            suggestions.append((
                "AC-WC",
                "Campuran bergradasi rapat yang umum digunakan "
                "sebagai lapis aus, dengan desain sesuai spesifikasi."
            ))

        else:

            suggestions.append((
                "AC-WC sesuai kelas jalan",
                "Evaluasi kebutuhan teknis dan keekonomian "
                "berdasarkan volume lalu lintas."
            ))

        if rainy or drainage == "Buruk":

            suggestions.append((
                "Prioritaskan sistem drainase",
                "Perbaiki kemiringan melintang, saluran tepi, "
                "dan pembuangan air."
            ))

        elif drainage == "Sedang":

            suggestions.append((
                "Tinjau kembali kinerja drainase",
                "Periksa kapasitas saluran tepi dan titik genangan "
                "agar tidak berkembang menjadi kerusakan lapisan."
            ))

        if hot:

            suggestions.append((
                "Evaluasi ketahanan terhadap alur (rutting)",
                "Periksa mutu aspal, gradasi, rongga campuran, "
                "dan hasil pengujian kinerja."
            ))

        if location == "Perkotaan":

            suggestions.append((
                "Evaluasi titik lalu lintas berhenti-jalan",
                "Persimpangan dan antrean kendaraan rawan alur (rutting). "
                "Periksa juga galian utilitas dan kerataan permukaan."
            ))

        if location == "Antarkota":

            suggestions.append((
                "Evaluasi kekesatan permukaan",
                "Pada kecepatan tinggi, tahanan gelincir dan "
                "tekstur permukaan menjadi pertimbangan keselamatan."
            ))

        if location == "Pegunungan":

            suggestions.append((
                "Evaluasi tanjakan, tikungan, dan stabilitas lereng",
                "Beban kendaraan lambat di tanjakan dan aliran air "
                "dari lereng perlu ditinjau bersama drainase."
            ))

        if location == "Kawasan industri":

            suggestions.append((
                "Evaluasi beban sumbu kendaraan berat",
                "Gunakan data beban aktual dan lakukan "
                "desain struktur perkerasan."
            ))

        st.markdown("### Hasil analisis")

        if not climate_sel:
            st.caption("Iklim belum dipilih; dianggap relatif sedang.")

        for title, desc in suggestions:

            st.markdown(
                f'<div class="panel"><h4>{title}</h4>'
                f'<p>{desc}</p></div>',
                unsafe_allow_html=True
            )

        st.info(
            "AC-WC = Asphalt Concrete–Wearing Course. "
            "SMA = Stone Mastic Asphalt. "
            "Hasil ini bukan desain teknis final."
        )

# =========================================================
# 10. PAVEMENT DESIGN
# =========================================================

elif page == "Pavement Design":

    hero(
        "Pavement Design",
        "Visualisasi konseptual susunan lapisan perkerasan jalan"
    )

    st.write(
        "Ubah ketebalan ilustrasi untuk memahami komposisi struktur. "
        "Nilai awal di bawah hanya contoh, bukan hasil desain."
    )

    a, b = st.columns(2)

    with a:

        wc = st.number_input(
            "Surface / AC-WC (cm)",
            1.0, 15.0, 4.0, 0.5
        )

        base = st.number_input(
            "Base course (cm)",
            5.0, 50.0, 20.0, 1.0
        )

        subbase = st.number_input(
            "Subbase course (cm)",
            5.0, 60.0, 15.0, step=1.0
        )

        soil = st.number_input(
            "Subgrade ilustratif (cm)",
            10.0, 100.0, 30.0, 5.0
        )

    with b:

        st.markdown("### Potongan lapisan")

        scale = 230 / (wc + base + subbase + soil)

        layers = [
            ("Surface Course / AC-WC", wc, "#1A1A1A"),
            ("Base Course", base, "#0B6E4F"),
            ("Subbase Course", subbase, "#08A045"),
            ("Subgrade", soil, "#6BBF59")
        ]

        for name, thick, color in layers:

            height = max(28, thick * scale)

            st.markdown(
                f'<div class="layer" style="background:{color};'
                f'height:{height:.0f}px;display:flex;'
                f'align-items:center;justify-content:center">'
                f'{name} • {thick:g} cm</div>',
                unsafe_allow_html=True
            )

    st.caption(
        "Ilustrasi tidak menunjukkan skala desain yang tervalidasi. "
        "Desain tebal lapisan harus ditentukan berdasarkan "
        "metode desain dan parameter tanah serta lalu lintas."
    )

# =========================================================
# 11. COST ESTIMATOR
# =========================================================

elif page == "Cost Estimator":

    hero(
        "Cost Estimator",
        "Estimasi biaya awal material dan pekerjaan konstruksi jalan"
    )

    st.markdown("### Data pekerjaan")

    project = st.text_input(
        "Nama proyek",
        "Proyek Estimasi 1",
        key="cost_project"
    )

    c1, c2 = st.columns(2)

    with c1:

        area = st.number_input(
            "Luas pekerjaan (m²)",
            min_value=1.0,
            value=3500.0,
            step=100.0
        )

        thickness = st.number_input(
            "Ketebalan aspal (cm)",
            min_value=1.0,
            value=5.0,
            step=0.5
        )

        density = st.number_input(
            "Massa jenis campuran (ton/m³)",
            min_value=1.0,
            value=2.3,
            step=0.05,
            key="cost_density"
        )

        waste = st.number_input(
            "Waste (%)",
            min_value=0.0,
            max_value=20.0,
            value=3.0
        )

    with c2:

        price_asphalt = st.number_input(
            "Harga campuran aspal (Rp/ton)",
            min_value=0,
            value=1500000,
            step=50000
        )

        price_work = st.number_input(
            "Biaya penghamparan & pemadatan (Rp/m²)",
            min_value=0,
            value=35000,
            step=5000
        )

        other = st.number_input(
            "Biaya lain-lain (Rp)",
            min_value=0,
            value=10000000,
            step=1000000
        )

        contingency = st.slider(
            "Cadangan biaya (%)",
            0, 20, 5
        )

    # PERHITUNGAN

    ton = area * (thickness / 100) * density * (1 + waste / 100)

    material_cost = ton * price_asphalt

    work_cost = area * price_work

    subtotal = material_cost + work_cost + other

    contingency_cost = subtotal * contingency / 100

    total = subtotal + contingency_cost

    st.markdown("### Rincian estimasi")

    df = pd.DataFrame([
        ["Campuran aspal", f"{ton:,.2f} ton", rupiah(material_cost)],
        ["Penghamparan & pemadatan", f"{area:,.2f} m²", rupiah(work_cost)],
        ["Biaya lain-lain", "-", rupiah(other)],
        ["Cadangan biaya", f"{contingency}%", rupiah(contingency_cost)]
    ], columns=[
        "Komponen",
        "Volume",
        "Estimasi biaya (Rp)"
    ])

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    st.markdown(
        f'<div class="panel"><div class="metric-label">'
        f'TOTAL ESTIMASI BIAYA</div>'
        f'<div class="metric-value">{rupiah(total)}</div></div>',
        unsafe_allow_html=True
    )

    st.markdown("### Diagram komposisi biaya")

    fig, ax = dark_fig((9, 3.8))

    cost_labels = [
        "Campuran aspal",
        "Penghamparan & pemadatan",
        "Biaya lain-lain",
        "Cadangan biaya"
    ]
    cost_values = [material_cost, work_cost, other, contingency_cost]

    cost_bars = ax.barh(
        cost_labels[::-1],
        [v / 1_000_000 for v in cost_values][::-1],
        color="#21D375",
        height=0.55
    )

    max_cost = max(cost_values) / 1_000_000 if max(cost_values) > 0 else 1

    for bar, value in zip(cost_bars, cost_values[::-1]):
        share = value / total * 100 if total > 0 else 0
        ax.text(
            bar.get_width() + max_cost * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{rupiah(value)} ({share:.1f}%)",
            va="center",
            color="white",
            fontsize=9
        )

    ax.set_xlim(0, max_cost * 1.55)
    ax.set_xlabel("Biaya (juta Rp)", color="white")
    ax.grid(axis="x", color="#6BBF59", alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Harga satuan merupakan input pengguna dan harus "
        "disesuaikan dengan survei harga setempat."
    )

    if st.button("💾 Simpan Estimasi", key="save_cost"):

        detail = (
            f"Luas={area} m2; Tebal={thickness} cm; "
            f"Massa jenis={density} ton/m3; Waste={waste}%; "
            f"Harga aspal={price_asphalt} Rp/ton; "
            f"Penghamparan={price_work} Rp/m2; "
            f"Lain-lain={other} Rp; Cadangan={contingency}%"
        )

        save_history(
            "Cost Estimator",
            project,
            detail,
            ton,
            "ton",
            total
        )

        st.success("Estimasi berhasil disimpan ke SQLite3.")

# =========================================================
# 12. PROJECT HISTORY
# =========================================================

elif page == "Project History":

    hero(
        "Project History",
        "Riwayat perhitungan yang tersimpan pada database SQLite3"
    )

    df = get_history()

    if df.empty:

        st.info(
            "Belum ada riwayat perhitungan. "
            "Simpan perhitungan dari Road Calculator "
            "atau Cost Estimator."
        )

    else:

        # ---------- TABEL RIWAYAT (BISA DIEDIT) ----------

        st.markdown("### Data riwayat (bisa diedit)")

        st.caption(
            "Klik sel pada kolom Proyek, Detail, Hasil, Satuan, atau Biaya "
            "untuk mengubah isinya, lalu tekan Simpan perubahan. "
            "ID, Tanggal, dan Modul tidak dapat diubah."
        )

        edited_df = st.data_editor(
            df,
            key="history_editor",
            hide_index=True,
            width="stretch",
            num_rows="fixed",
            disabled=["id", "tanggal", "modul"],
            column_config={
                "id": st.column_config.NumberColumn("ID"),
                "tanggal": st.column_config.TextColumn("Tanggal"),
                "modul": st.column_config.TextColumn("Modul"),
                "proyek": st.column_config.TextColumn("Proyek"),
                "detail": st.column_config.TextColumn("Detail"),
                "hasil": st.column_config.NumberColumn("Hasil", format="%.2f"),
                "satuan": st.column_config.TextColumn("Satuan"),
                "biaya": st.column_config.NumberColumn("Biaya (Rp)", format="%.0f"),
            }
        )

        if st.button("💾 Simpan perubahan", key="save_edits"):

            original = df.set_index("id")
            changed = 0

            for _, row in edited_df.iterrows():

                old = original.loc[row["id"]]

                new_vals = (
                    "" if pd.isna(row["proyek"]) else str(row["proyek"]),
                    "" if pd.isna(row["detail"]) else str(row["detail"]),
                    0.0 if pd.isna(row["hasil"]) else float(row["hasil"]),
                    "" if pd.isna(row["satuan"]) else str(row["satuan"]),
                    0.0 if pd.isna(row["biaya"]) else float(row["biaya"]),
                )

                old_vals = (
                    old["proyek"], old["detail"], old["hasil"],
                    old["satuan"], old["biaya"]
                )

                if new_vals != old_vals:
                    update_history(row["id"], *new_vals)
                    changed += 1

            if changed:
                st.success(f"{changed} data berhasil diperbarui.")
                st.rerun()
            else:
                st.info("Tidak ada perubahan yang perlu disimpan.")

        # ---------- HAPUS SATU DATA ----------

        st.markdown("### Hapus satu data")

        options = {
            int(r["id"]): (
                f"ID {int(r['id'])} • {r['modul']} • "
                f"{r['proyek']} • {r['tanggal']}"
            )
            for _, r in df.iterrows()
        }

        selected_id = st.selectbox(
            "Pilih data yang ingin dihapus",
            list(options.keys()),
            format_func=lambda i: options[i]
        )

        if st.session_state.confirm_delete_id != selected_id:

            if st.button("🗑️ Hapus data ini", key="ask_delete"):
                st.session_state.confirm_delete_id = selected_id
                st.rerun()

        else:

            st.warning(
                f"Data ID {selected_id} akan dihapus permanen. "
                "Data lain tidak terpengaruh. Lanjutkan?"
            )

            y, n = st.columns(2)

            with y:
                if st.button("Ya, hapus", key="confirm_yes"):
                    delete_history_one(selected_id)
                    st.session_state.confirm_delete_id = None
                    st.rerun()

            with n:
                if st.button("Batal", key="confirm_no"):
                    st.session_state.confirm_delete_id = None
                    st.rerun()

        # ---------- RINGKASAN & DIAGRAM ----------

        st.markdown("### Ringkasan per modul")

        summary = (
            df.groupby("modul")
            .agg(
                jumlah_data=("id", "count"),
                total_aspal_ton=("hasil", "sum"),
                total_biaya=("biaya", "sum"),
            )
            .reset_index()
        )

        summary["total_aspal_ton"] = summary["total_aspal_ton"].map(lambda v: f"{v:,.2f}")
        summary["total_biaya"] = summary["total_biaya"].map(rupiah)

        summary.columns = ["Modul", "Jumlah data", "Total aspal (ton)", "Total biaya"]

        st.dataframe(summary, hide_index=True, width="stretch")

        st.markdown("### Diagram kebutuhan aspal")

        history_chart = df.head(10).copy().iloc[::-1]

        history_chart["label"] = (
            "ID " + history_chart["id"].astype(str)
            + " • " + history_chart["proyek"].astype(str)
        )

        fig, ax = dark_fig((10, 4))

        ax.bar(
            range(len(history_chart)),
            history_chart["hasil"],
            color="#21D375"
        )

        ax.set_xticks(range(len(history_chart)))

        ax.set_xticklabels(
            history_chart["label"],
            rotation=45,
            ha="right",
            color="white"
        )

        ax.set_ylabel("Campuran aspal (ton)", color="white")
        ax.set_title("10 Data Perhitungan Terakhir", color="white")
        ax.grid(axis="y", color="#6BBF59", alpha=0.3)
        ax.set_axisbelow(True)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        cost_rows = df[df["biaya"] > 0].head(10).iloc[::-1]

        if not cost_rows.empty:

            st.markdown("### Diagram total biaya (Cost Estimator)")

            fig, ax = dark_fig((10, 4))

            ax.bar(
                range(len(cost_rows)),
                cost_rows["biaya"] / 1_000_000,
                color="#6BBF59"
            )

            ax.set_xticks(range(len(cost_rows)))

            ax.set_xticklabels(
                "ID " + cost_rows["id"].astype(str)
                + " • " + cost_rows["proyek"].astype(str),
                rotation=45,
                ha="right",
                color="white"
            )

            ax.set_ylabel("Biaya (juta Rp)", color="white")
            ax.grid(axis="y", color="#6BBF59", alpha=0.3)
            ax.set_axisbelow(True)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        st.caption(
            "Diagram menampilkan hingga 10 data terbaru. "
            "Data yang diedit atau dihapus langsung memperbarui diagram."
        )

# =========================================================
# 13. ENGINEERING GUIDE
# =========================================================

elif page == "Engineering Guide":

    hero(
        "Engineering Guide",
        "Ringkasan pengetahuan dasar teknik perkerasan jalan"
    )

    with st.expander("1. Jenis perkerasan jalan", expanded=True):

        st.write(
            "Perkerasan lentur umumnya menggunakan lapisan beraspal "
            "dan lapisan agregat. Perkerasan kaku menggunakan "
            "pelat beton semen. Pemilihan dipengaruhi lalu lintas, "
            "tanah dasar, iklim, biaya siklus hidup, dan pemeliharaan."
        )

    with st.expander("2. Fungsi lapisan perkerasan"):

        st.write(
            "Surface course melayani kontak langsung dengan kendaraan "
            "dan lingkungan. Base course membantu menyebarkan beban. "
            "Subbase course memberi dukungan tambahan dan dapat "
            "membantu drainase. Subgrade merupakan tanah dasar."
        )

    with st.expander("3. Faktor yang memengaruhi umur jalan"):

        st.write(
            "Beban sumbu kendaraan, kualitas material, kadar air, "
            "drainase, temperatur, mutu pelaksanaan, dan pemeliharaan."
        )

    with st.expander("4. Data yang dibutuhkan untuk desain nyata"):

        st.write(
            "Data lalu lintas dan beban sumbu, CBR atau parameter "
            "tanah dasar, curah hujan dan drainase, ketersediaan "
            "material, umur rencana, serta standar desain yang berlaku."
        )

    with st.expander("5. SQLite3 pada aplikasi"):

        st.write(
            "SQLite3 merupakan database yang digunakan untuk "
            "menyimpan riwayat perhitungan. Database tersimpan "
            "dalam file smart_road.db."
        )

    with st.expander("6. Matplotlib pada aplikasi"):

        st.write(
            "Matplotlib digunakan untuk membuat grafik indikator "
            "evaluasi pada Asphalt Selector dan grafik riwayat "
            "perhitungan pada Project History."
        )

    st.info(
        "Untuk pekerjaan nyata, gunakan standar teknis "
        "Bina Marga terbaru dan pemeriksaan oleh tenaga ahli."
    )

# =========================================================
# 14. FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "SMART ROAD ENGINEERING • Prototipe pembelajaran teknik sipil "
    "• Periksa asumsi dan standar sebelum digunakan untuk desain nyata."
)
