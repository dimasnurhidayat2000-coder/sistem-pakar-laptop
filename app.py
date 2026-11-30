"""
app.py
Sistem Pakar Diagnosa Kerusakan Laptop
Metode: Forward Chaining + Certainty Factor
Tools: Python, Streamlit, SQLite, JSON Rule Base
"""

import json
from collections import OrderedDict

import streamlit as st

import database as db
import tampilan as ui
from inference_engine import load_knowledge_base, diagnosa

st.set_page_config(
    page_title="Sistem Pakar Diagnosa Kerusakan Laptop",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="collapsed",
)

YA = "Ya"
TIDAK = "Tidak"
OPSI_CF_LABEL = {
    YA: 1.0,
    TIDAK: 0.0,
}
OPSI_PILIH = [YA, TIDAK]
LABEL_YAKIN_LAMA = {"Sedikit", "Cukup", "Yakin", "Sangat"}
MENU = ["Beranda", "Diagnosa", "Riwayat", "Panduan", "Tentang"]

halaman_url = st.query_params.get("page")
if halaman_url in MENU:
    st.session_state["menu"] = halaman_url


@st.cache_resource
def setup():
    db.init_db()
    db.sync_master_data()
    kb = load_knowledge_base()
    with open("content_edukasi.json", encoding="utf-8") as f:
        edukasi = json.load(f)
    return kb, edukasi


kb, edukasi = setup()
gejala_map = {g["kode"]: g for g in kb["gejala"]}
kerusakan_map = {k["kode"]: k for k in kb["kerusakan"]}
nama_gejala = {kode: g["nama"] for kode, g in gejala_map.items()}
nama_kerusakan = {kode: k["nama"] for kode, k in kerusakan_map.items()}


# ---------------------------------------------------------------------------
# Fungsi bantu (callback dijalankan sebelum halaman digambar ulang)
# ---------------------------------------------------------------------------
def pindah(halaman):
    st.session_state["menu"] = halaman
    st.query_params["page"] = halaman


def normalisasi_pilihan(nilai):
    """Ubah nilai lama berbasis skala keyakinan menjadi Ya/Tidak."""
    if nilai == YA or nilai in LABEL_YAKIN_LAMA:
        return YA
    return TIDAK


def store_pilihan():
    """Penyimpanan pilihan gejala {kode: "Ya"}. Dipisah dari state widget
    karena Streamlit membuang state widget yang sedang tidak ditampilkan
    (mis. tersaring oleh pencarian), padahal pilihannya harus tetap diingat."""
    pilihan = st.session_state.setdefault("pilihan_gejala", {})
    bersih = {
        kode: YA for kode, nilai in pilihan.items() if normalisasi_pilihan(nilai) == YA
    }
    pilihan.clear()
    pilihan.update(bersih)
    return pilihan


def catat_pilihan(kode):
    nilai = normalisasi_pilihan(st.session_state.get(f"cf_{kode}"))
    st.session_state[f"cf_{kode}"] = nilai
    if nilai == YA:
        store_pilihan()[kode] = YA
    else:
        store_pilihan().pop(kode, None)
    st.session_state.pop("preset_pilih", None)


def terapkan_pilih_cepat(daftar_gejala_kode):
    for kode in daftar_gejala_kode:
        store_pilihan()[kode] = YA
        st.session_state[f"cf_{kode}"] = YA


def terapkan_preset():
    label = st.session_state.get("preset_pilih")
    for preset in presets:
        if preset["label"] == label:
            terapkan_pilih_cepat(preset["gejala"])
            return


def hapus_gejala(kode):
    store_pilihan().pop(kode, None)
    st.session_state[f"cf_{kode}"] = TIDAK


def reset_pilihan():
    store_pilihan().clear()
    for kode in gejala_map:
        st.session_state[f"cf_{kode}"] = TIDAK
    for key in ("hasil_terakhir", "preset_pilih", "kategori_filter"):
        st.session_state.pop(key, None)


def set_flash(pesan):
    st.session_state["flash"] = pesan


def simpan_tema():
    st.query_params["dark"] = "1" if st.session_state.get("dark_mode") else "0"


def render_gejala(daftar_gejala):
    kolom = st.columns(2, gap="medium")
    for i, g in enumerate(daftar_gejala):
        key = f"cf_{g['kode']}"
        nilai = normalisasi_pilihan(
            st.session_state.get(key, store_pilihan().get(g["kode"], TIDAK))
        )
        st.session_state[key] = nilai
        with kolom[i % 2]:
            st.pills(
                g["nama"],
                OPSI_PILIH,
                key=key,
                on_change=catat_pilihan,
                args=(g["kode"],),
                width="stretch",
            )


def parse_entri(teks, nama_map, tampil_persen=False):
    """Ubah 'KODE:ANGKA,KODE:ANGKA' (format baru) atau 'KODE,KODE' (format lama) menjadi daftar nama."""
    bagian = []
    for item in teks.split(","):
        kode, _, angka = item.partition(":")
        nama = nama_map.get(kode, kode)
        bagian.append(f"{nama} ({angka}%)" if angka and tampil_persen else nama)
    return ", ".join(bagian)


def render_langkah(daftar):
    for i, langkah in enumerate(daftar, start=1):
        st.markdown(f"{i}. {langkah}")


def baca_detail(row):
    raw = row["detail_json"] if "detail_json" in row.keys() else None
    if not raw:
        return None
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def render_trace(trace):
    for i, langkah in enumerate(trace, start=1):
        st.markdown(
            f"**Langkah {i} ({langkah.get('id', '')}):** "
            f"JIKA `{' DAN '.join(langkah.get('if', []))}` MAKA `{langkah.get('then', '')}`  \n"
            f"CF premis = {langkah.get('cf_premis', 0)} × CF pakar = {langkah.get('cf_pakar', 0)} "
            f"→ CF hasil = {langkah.get('cf_hasil', 0)} "
            f"(akumulasi: {langkah.get('cf_akumulasi', 0)})  \n"
            f"_{langkah.get('keterangan', '')}_"
        )


@st.dialog("Detail Riwayat Diagnosa", width="large")
def dialog_detail(row):
    st.caption(row["waktu"])
    detail = baca_detail(row)

    if detail:
        st.markdown("**Gejala dipilih**")
        for g in detail.get("gejala", []):
            cf = g.get("cf", 0)
            st.progress(
                min(cf, 1.0),
                text=f"{g.get('nama', g.get('kode', ''))} — {round(cf * 100)}%",
            )

        st.markdown("**Hasil diagnosa**")
        for h in detail.get("hasil", []):
            st.markdown(
                f"**{h.get('kode', '')} — {h.get('nama', '')}** · "
                f"keyakinan {h.get('cf_persen', 0)}%"
            )
            render_langkah(h.get("langkah", []))

        trace = detail.get("trace", [])
        if trace:
            with st.expander("Jejak forward chaining"):
                render_trace(trace)
        return

    st.markdown(
        f"**Gejala:** {parse_entri(row['gejala_dipilih'], nama_gejala, tampil_persen=True)}"
    )
    if row["hasil_kerusakan"] == "TIDAK_TERDETEKSI":
        st.info("Tidak terdeteksi kerusakan spesifik.")
        return

    st.markdown("**Hasil diagnosa**")
    for item in row["hasil_kerusakan"].split(","):
        kode, _, angka = item.partition(":")
        info = kerusakan_map.get(kode)
        if not info:
            st.write(kode)
            continue
        st.markdown(f"**{kode} — {info['nama']}** · keyakinan {angka}%")
        render_langkah(info.get("langkah") or [info.get("solusi", "")])


# ---------------------------------------------------------------------------
# Tema + bar navigasi
# ---------------------------------------------------------------------------
tema_url = st.query_params.get("dark")
if tema_url in ("0", "1"):
    st.session_state["dark_mode"] = tema_url == "1"
elif "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False
st.markdown(ui.css(dark=st.session_state["dark_mode"]), unsafe_allow_html=True)

if "menu" not in st.session_state:
    st.session_state["menu"] = "Beranda"
menu = st.session_state["menu"]

if st.session_state.get("flash"):
    st.toast(st.session_state.pop("flash"))

with st.container(key="nav", horizontal=True, vertical_alignment="center", gap="small"):
    st.markdown(ui.brand(), unsafe_allow_html=True)
    for m in MENU:
        st.button(m, type="primary" if m == menu else "tertiary",
                  key=f"nav_{m}", on_click=pindah, args=(m,))
    st.toggle("Mode gelap", key="dark_mode", help="Ganti tema terang/gelap", on_change=simpan_tema)
    st.button("Mulai Diagnosa", type="primary", key="nav_cta",
              on_click=pindah, args=("Diagnosa",))

n_gejala, n_kerusakan, n_aturan = len(kb["gejala"]), len(kb["kerusakan"]), len(kb["rules"])
presets = kb.get("pilih_cepat", [])
singkat = {"Power & Kelistrikan": "Power", "Performa & Sistem": "Performa"}
kategori_semua = list(OrderedDict.fromkeys(g["kategori"] for g in kb["gejala"]))

# ---------------------------------------------------------------------------
# Halaman: Beranda
# ---------------------------------------------------------------------------
if menu == "Beranda":
    # --- Hero ---
    with st.container(key="hero"):
        kiri, kanan = st.columns([1, 2.1], gap="large", vertical_alignment="center")
        with kiri:
            st.markdown(ui.hero_teks(), unsafe_allow_html=True)
            b1, b2, _ = st.columns([1.6, 1.3, 0.5])
            b1.button("Mulai Diagnosa →", type="primary", key="hero_go", on_click=pindah, args=("Diagnosa",))
            b2.button("Jelajahi Fitur", key="hero_explore", on_click=pindah, args=("Panduan",))
            st.markdown(ui.hero_trust(), unsafe_allow_html=True)
        with kanan:
            st.markdown(ui.hero_panel(n_gejala, n_kerusakan, n_aturan), unsafe_allow_html=True)

    st.markdown(ui.how_works(), unsafe_allow_html=True)

    # --- Kategori gejala ---
    kategori_hitung = OrderedDict()
    for g in kb["gejala"]:
        kategori_hitung[g["kategori"]] = kategori_hitung.get(g["kategori"], 0) + 1

    with st.container(key="svc"):
        kiri, kanan = st.columns([1, 5.2], gap="large")
        kiri.markdown(ui.svc_judul(), unsafe_allow_html=True)
        with kanan:
            kolom_kat = st.columns(len(kategori_hitung), gap="small")
            for i, (kolom, (kat, n)) in enumerate(zip(kolom_kat, kategori_hitung.items())):
                with kolom:
                    st.markdown(ui.svc_kartu(n), unsafe_allow_html=True)
                    st.button(f"{singkat.get(kat, kat)} →", type="tertiary", key=f"svc_{i}",
                              on_click=pindah, args=("Diagnosa",))
                    st.markdown(ui.svc_sub(f"{n} gejala"), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Halaman: Diagnosa
# ---------------------------------------------------------------------------
elif menu == "Diagnosa":
    st.markdown(
        ui.page_header(
            "Diagnosa",
            "Apa yang dialami laptopmu?",
            "Pilih Ya untuk gejala yang benar-benar dialami, lalu jalankan diagnosa. "
            "Pilihan Tidak berarti gejala tersebut tidak dipakai dalam perhitungan. "
            "Hasil dan langkah solusi akan muncul di bawah.",
        ),
        unsafe_allow_html=True,
    )

    kata_kunci = st.text_input(
        "Cari gejala",
        placeholder="mis. keyboard, panas, wifi...",
        key="cari_gejala",
    )
    kategori_pilih = st.pills(
        "Kategori",
        ["Semua"] + kategori_semua,
        default="Semua",
        format_func=lambda k: "Semua" if k == "Semua" else singkat.get(k, k),
        key="kategori_filter",
        width="stretch",
    )
    if not kategori_pilih:
        kategori_pilih = "Semua"

    gejala_tampil = []
    for g in kb["gejala"]:
        teks = kata_kunci.lower().strip()
        if teks and teks not in g["nama"].lower() and teks not in g["kategori"].lower():
            continue
        if kategori_pilih != "Semua" and g["kategori"] != kategori_pilih:
            continue
        gejala_tampil.append(g)

    gejala_cf_dipilih = {
        kode: OPSI_CF_LABEL[YA]
        for kode, label in store_pilihan().items()
        if normalisasi_pilihan(label) == YA and kode in gejala_map
    }

    with st.container(key="diagnosa-grid"):
        kiri, kanan = st.columns([1.7, 1], gap="large")

        with kiri:
            st.caption(
                f"{len(gejala_tampil)} gejala ditampilkan"
                + (f" · kategori {kategori_pilih}" if kategori_pilih != "Semua" else "")
            )
            if not gejala_tampil:
                st.info("Tidak ada gejala yang cocok. Coba kata kunci atau kategori lain.")
            else:
                kelompok = OrderedDict()
                for g in gejala_tampil:
                    kelompok.setdefault(g["kategori"], []).append(g)
                if kategori_pilih == "Semua" and not kata_kunci:
                    for kat, daftar in kelompok.items():
                        with st.expander(f"{kat} · {len(daftar)} gejala", expanded=False):
                            render_gejala(daftar)
                else:
                    for kat, daftar in kelompok.items():
                        st.markdown(f"<div class='cat-label'>{kat}</div>", unsafe_allow_html=True)
                        render_gejala(daftar)

        with kanan:
            with st.container(key="ringkasan"):
                st.markdown("<div class='sum-kicker'>Ringkasan</div>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='sum-count'>{len(gejala_cf_dipilih)}</div>"
                    "<div class='sum-label'>gejala dipilih</div>",
                    unsafe_allow_html=True,
                )
                if gejala_cf_dipilih:
                    with st.container(key="chip_box", height=220):
                        for kode in list(gejala_cf_dipilih):
                            c1, c2 = st.columns([7, 1], vertical_alignment="center")
                            c1.markdown(
                                f"<div class='chip'>{nama_gejala[kode]}</div>",
                                unsafe_allow_html=True,
                            )
                            c2.button(
                                "×",
                                key=f"chip_del_{kode}",
                                help="Hapus gejala",
                                on_click=hapus_gejala,
                                args=(kode,),
                            )
                else:
                    st.caption("Belum ada gejala yang dipilih.")

                st.markdown("<div class='sum-kicker'>Pilih cepat</div>", unsafe_allow_html=True)
                st.pills(
                    "Pilih cepat",
                    [p["label"] for p in presets],
                    key="preset_pilih",
                    on_change=terapkan_preset,
                    label_visibility="collapsed",
                    width="stretch",
                )
                mulai = st.button("Diagnosa Sekarang", type="primary", use_container_width=True)
                st.button("Reset Pilihan", use_container_width=True, on_click=reset_pilihan)
                st.caption("Hasil bersifat estimasi, bukan pengganti pemeriksaan teknisi.")

    if mulai:
        if not gejala_cf_dipilih:
            st.warning("Silakan pilih minimal satu gejala terlebih dahulu.")
        else:
            hasil = diagnosa(list(gejala_cf_dipilih.keys()), kb, gejala_cf_dipilih)
            kerusakan_final = hasil["hasil_kerusakan"]
            trace = hasil["trace"]
            db.simpan_riwayat(gejala_cf_dipilih, kerusakan_final, trace, kb)
            st.session_state["hasil_terakhir"] = {
                "gejala_cf": dict(gejala_cf_dipilih),
                "hasil": kerusakan_final,
                "trace": trace,
            }
            st.toast("Diagnosa selesai dan disimpan ke riwayat.")

    hasil_terakhir = st.session_state.get("hasil_terakhir")
    if hasil_terakhir:
        st.markdown(
            ui.section_title(
                "Hasil",
                "Hasil Diagnosa",
                "Diurutkan dari tingkat keyakinan tertinggi.",
            ),
            unsafe_allow_html=True,
        )
        if hasil_terakhir["gejala_cf"] != gejala_cf_dipilih:
            st.info(
                "Pilihan gejala sudah berubah. Klik **Diagnosa Sekarang** untuk memperbarui hasil."
            )
        kerusakan_final = hasil_terakhir["hasil"]
        if not kerusakan_final:
            st.info(
                "Kombinasi gejala yang dipilih belum cocok dengan pola kerusakan pada basis "
                "pengetahuan. Coba tambahkan gejala yang lebih spesifik."
            )
        else:
            for i, k in enumerate(kerusakan_final):
                st.markdown(ui.result_card(k, utama=(i == 0)), unsafe_allow_html=True)

        with st.expander("Lihat proses forward chaining"):
            trace = hasil_terakhir["trace"]
            if not trace:
                st.write("Tidak ada aturan yang terpicu dari gejala yang dipilih.")
            else:
                gejala_info = ", ".join(
                    f"{k} ({round(v * 100)}%)" for k, v in hasil_terakhir["gejala_cf"].items()
                )
                st.write("Fakta awal (gejala dipilih):", gejala_info)
                render_trace(trace)

        cta1, cta2, _ = st.columns([1, 1, 2])
        cta1.button("Lihat Riwayat", on_click=pindah, args=("Riwayat",), use_container_width=True)
        cta2.button("Diagnosa Baru", on_click=reset_pilihan, use_container_width=True)

# ---------------------------------------------------------------------------
# Halaman: Riwayat
# ---------------------------------------------------------------------------
elif menu == "Riwayat":
    st.markdown(
        ui.page_header(
            "Riwayat",
            "Riwayat Diagnosa",
            "Semua diagnosa yang pernah kamu jalankan tersimpan otomatis.",
        ),
        unsafe_allow_html=True,
    )
    riwayat = db.ambil_riwayat()

    if not riwayat:
        st.info("Belum ada riwayat diagnosa. Yuk mulai diagnosa pertamamu.")
        st.button("Mulai Diagnosa", type="primary", on_click=pindah, args=("Diagnosa",), key="riwayat_cta")
    else:
        st.caption(f"{len(riwayat)} riwayat terbaru")
        atas, _ = st.columns([1.2, 4])
        if atas.button("Hapus Semua Riwayat", key="hapus_semua"):
            st.session_state["konfirmasi_hapus_semua"] = True

        if st.session_state.get("konfirmasi_hapus_semua"):
            st.warning("Hapus seluruh riwayat diagnosa? Tindakan ini tidak bisa dibatalkan.")
            ya, batal, _ = st.columns([1, 1, 3])
            if ya.button("Ya, hapus semua", type="primary", key="ya_hapus_semua"):
                db.hapus_semua_riwayat()
                st.session_state.pop("konfirmasi_hapus_semua", None)
                set_flash("Semua riwayat dihapus.")
                st.rerun()
            if batal.button("Batal", key="batal_hapus_semua"):
                st.session_state.pop("konfirmasi_hapus_semua", None)
                st.rerun()

        for row in riwayat:
            gejala_nama = parse_entri(row["gejala_dipilih"], nama_gejala)
            if row["hasil_kerusakan"] == "TIDAK_TERDETEKSI":
                hasil_nama = "Tidak terdeteksi kerusakan spesifik"
            else:
                hasil_nama = parse_entri(row["hasil_kerusakan"], nama_kerusakan, tampil_persen=True)
            with st.container(border=True):
                st.caption(row["waktu"])
                st.markdown(f"**Gejala:** {gejala_nama}")
                st.markdown(f"**Hasil:** {hasil_nama}")

                detail_col, hapus_col, _ = st.columns([1, 1, 4])
                if detail_col.button("Detail", key=f"detail_{row['id']}"):
                    dialog_detail(row)
                if hapus_col.button("Hapus", key=f"hapus_{row['id']}"):
                    st.session_state["konfirmasi_hapus"] = row["id"]

                if st.session_state.get("konfirmasi_hapus") == row["id"]:
                    st.warning("Hapus riwayat ini?")
                    ya, batal, _ = st.columns([1, 1, 3])
                    if ya.button("Ya, hapus", type="primary", key=f"ya_hapus_{row['id']}"):
                        db.hapus_riwayat(row["id"])
                        st.session_state.pop("konfirmasi_hapus", None)
                        set_flash("Riwayat dihapus.")
                        st.rerun()
                    if batal.button("Batal", key=f"batal_hapus_{row['id']}"):
                        st.session_state.pop("konfirmasi_hapus", None)
                        st.rerun()

# ---------------------------------------------------------------------------
# Halaman: Panduan
# ---------------------------------------------------------------------------
elif menu == "Panduan":
    st.markdown(
        ui.page_header(
            "Panduan",
            "Panduan & Edukasi",
            "Kenali penyebab umum kerusakan, kebiasaan perawatan, dan pertanyaan yang sering muncul.",
        ),
        unsafe_allow_html=True,
    )
    tab1, tab2, tab3 = st.tabs(["Artikel Kerusakan", "Tips Perawatan", "FAQ"])

    with tab1:
        st.caption("Penjelasan lebih lengkap tentang penyebab umum tiap jenis kerusakan.")
        for a in edukasi["artikel"]:
            with st.expander(f"{a['kode']} — {a['judul']}"):
                st.markdown("**Penyebab umum:**")
                st.write(a["penyebab_umum"])
                st.markdown("**Solusi:**")
                st.write(a["solusi"])

    with tab2:
        st.caption("Kebiasaan sederhana agar laptop lebih awet dan jarang bermasalah.")
        for t in edukasi["tips_perawatan"]:
            with st.container(border=True):
                st.markdown(f"**{t['judul']}**")
                st.write(t["isi"])

    with tab3:
        for item in edukasi["faq"]:
            with st.expander(item["q"]):
                st.write(item["a"])

# ---------------------------------------------------------------------------
# Halaman: Tentang
# ---------------------------------------------------------------------------
else:
    st.markdown(
        ui.page_header(
            "Tentang",
            "Tentang Sistem",
            "Dibangun untuk tugas kuliah dengan studi kasus diagnosis kerusakan laptop.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        **Sistem Pakar Diagnosa Kerusakan Laptop** ini dibangun untuk tugas kuliah
        dengan studi kasus mendiagnosis kerusakan laptop berdasarkan gejala yang dipilih pengguna.

        **Metode inferensi:** Forward Chaining (penalaran maju berbasis aturan) dikombinasikan
        dengan **Certainty Factor** (gaya MYCIN) untuk menghitung tingkat keyakinan tiap diagnosa.
        Pengguna mengonfirmasi gejala dengan jawaban **Ya/Tidak**; jawaban Ya dihitung sebagai
        keyakinan pengguna 1.0, sedangkan tingkat keyakinan hasil tetap ditentukan oleh
        *cf_pakar* pada setiap aturan.

        **Arsitektur:**
        - `rules.json`: basis pengetahuan (gejala, kerusakan + langkah solusi, aturan dengan nilai *cf_pakar*, preset "Pilih Cepat").
        - `content_edukasi.json`: konten halaman Panduan.
        - `database.py`: lapisan SQLite untuk data master dan riwayat diagnosa (termasuk nilai CF).
        - `inference_engine.py`: mesin inferensi forward chaining + certainty factor.
        - `tampilan.py`: tema terang/gelap, CSS responsif, dan potongan HTML.
        - `app.py`: antarmuka pengguna berbasis Streamlit.
        """
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Gejala", n_gejala)
    c2.metric("Jumlah Kerusakan", n_kerusakan)
    c3.metric("Jumlah Aturan (Rule)", n_aturan)

st.markdown(ui.footer(), unsafe_allow_html=True)
