"""
database.py
Mengelola koneksi dan struktur database SQLite untuk Sistem Pakar
Diagnosa Kerusakan Laptop.

Tabel:
- gejala            : master data gejala (disinkron dari rules.json)
- kerusakan         : master data kerusakan + solusi (disinkron dari rules.json)
- riwayat_diagnosa   : log setiap sesi diagnosa yang dilakukan pengguna
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "diagnosa.db"
RULES_PATH = Path(__file__).parent / "rules.json"


def get_connection():
    """Membuka koneksi baru ke database SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Membuat tabel jika belum ada."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS gejala (
            kode TEXT PRIMARY KEY,
            nama TEXT NOT NULL,
            kategori TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS kerusakan (
            kode TEXT PRIMARY KEY,
            nama TEXT NOT NULL,
            solusi TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_diagnosa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waktu TEXT NOT NULL,
            gejala_dipilih TEXT NOT NULL,
            hasil_kerusakan TEXT NOT NULL,
            detail_json TEXT
        )
    """)

    kolom = {row["name"] for row in cur.execute("PRAGMA table_info(riwayat_diagnosa)")}
    if "detail_json" not in kolom:
        cur.execute("ALTER TABLE riwayat_diagnosa ADD COLUMN detail_json TEXT")

    conn.commit()
    conn.close()


def sync_master_data():
    """
    Menyalin data gejala & kerusakan dari rules.json (knowledge base)
    ke tabel SQLite, supaya data master bisa ditelusuri/di-query dari DB.
    Aman dipanggil berulang kali (upsert).
    """
    with open(RULES_PATH, encoding="utf-8") as f:
        kb = json.load(f)

    conn = get_connection()
    cur = conn.cursor()

    for g in kb["gejala"]:
        cur.execute(
            """INSERT INTO gejala (kode, nama, kategori) VALUES (?, ?, ?)
               ON CONFLICT(kode) DO UPDATE SET nama=excluded.nama, kategori=excluded.kategori""",
            (g["kode"], g["nama"], g.get("kategori", "")),
        )

    for k in kb["kerusakan"]:
        solusi = k.get("solusi") or " ".join(k.get("langkah", []))
        cur.execute(
            """INSERT INTO kerusakan (kode, nama, solusi) VALUES (?, ?, ?)
               ON CONFLICT(kode) DO UPDATE SET nama=excluded.nama, solusi=excluded.solusi""",
            (k["kode"], k["nama"], solusi),
        )

    conn.commit()
    conn.close()


def simpan_riwayat(gejala_cf, hasil_kerusakan, trace=None, kb=None):
    """
    Menyimpan satu sesi diagnosa ke riwayat.
    gejala_cf       : dict {kode_gejala: cf 0.0-1.0}, mis. {"G01": 0.8, "G05": 1.0}
    hasil_kerusakan : list dict kerusakan hasil diagnosa.diagnosa()["hasil_kerusakan"],
                      masing-masing berisi minimal "kode" dan "cf_persen"
    trace           : list jejak forward chaining (opsional)
    kb              : knowledge base untuk melengkapi nama gejala pada snapshot (opsional)
    """
    conn = get_connection()
    cur = conn.cursor()

    gejala_str = ",".join(f"{kode}:{round(cf * 100)}" for kode, cf in gejala_cf.items())
    if hasil_kerusakan:
        hasil_str = ",".join(f"{k['kode']}:{k['cf_persen']}" for k in hasil_kerusakan)
    else:
        hasil_str = "TIDAK_TERDETEKSI"

    detail = None
    if kb is not None:
        gejala_map = {g["kode"]: g for g in kb.get("gejala", [])}
        detail = {
            "gejala": [
                {
                    "kode": kode,
                    "nama": gejala_map.get(kode, {}).get("nama", kode),
                    "cf": cf,
                }
                for kode, cf in gejala_cf.items()
            ],
            "hasil": [
                {
                    "kode": k["kode"],
                    "nama": k["nama"],
                    "cf_persen": k["cf_persen"],
                    "langkah": k.get("langkah") or [k.get("solusi", "")],
                }
                for k in hasil_kerusakan
            ],
            "trace": trace or [],
        }

    cur.execute(
        """INSERT INTO riwayat_diagnosa
           (waktu, gejala_dipilih, hasil_kerusakan, detail_json)
           VALUES (?, ?, ?, ?)""",
        (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            gejala_str,
            hasil_str,
            json.dumps(detail, ensure_ascii=False) if detail else None,
        ),
    )
    conn.commit()
    conn.close()


def ambil_riwayat(limit=50):
    """Mengambil riwayat diagnosa terbaru, urut dari yang terbaru."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM riwayat_diagnosa ORDER BY id DESC LIMIT ?", (limit,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def ambil_riwayat_by_id(riwayat_id):
    """Mengambil satu baris riwayat berdasarkan id."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM riwayat_diagnosa WHERE id = ?", (riwayat_id,)
    ).fetchone()
    conn.close()
    return row


def hapus_riwayat(riwayat_id):
    """Menghapus satu baris riwayat berdasarkan id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM riwayat_diagnosa WHERE id = ?", (riwayat_id,))
    conn.commit()
    jumlah = cur.rowcount
    conn.close()
    return jumlah


def hapus_semua_riwayat():
    """Mengosongkan tabel riwayat_diagnosa."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM riwayat_diagnosa")
    conn.commit()
    conn.close()


def ambil_gejala():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM gejala ORDER BY kategori, kode")
    rows = cur.fetchall()
    conn.close()
    return rows


def ambil_kerusakan():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM kerusakan ORDER BY kode")
    rows = cur.fetchall()
    conn.close()
    return rows
