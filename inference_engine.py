"""
inference_engine.py
Mesin inferensi Forward Chaining + Certainty Factor (CF) untuk
Sistem Pakar Diagnosa Kerusakan Laptop.

Cara kerja:
1. Working memory diisi dengan fakta awal = gejala yang dipilih pengguna
   (kode G..), masing-masing membawa nilai CF (0.0 - 1.0) yang
   menunjukkan seberapa yakin pengguna gejala itu benar-benar dialami.
2. Setiap aturan "JIKA p1 AND p2 ... MAKA c" punya nilai cf_pakar, yaitu
   seberapa yakin pakar bahwa kesimpulan itu benar BILA semua premis
   terpenuhi secara pasti.
3. Saat sebuah aturan terpicu (semua premisnya ada di working memory),
   CF kesimpulan dihitung dengan rumus standar (Shortliffe & Buchanan):
       CF(premis gabungan)  = MIN(CF semua premis)      [operator AND]
       CF(hasil aturan)     = cf_pakar * CF(premis gabungan)
4. Jika beberapa aturan berbeda sama-sama menyimpulkan fakta yang sama
   (mis. dua gejala berbeda sama-sama mengarah ke kerusakan speaker),
   CF dari tiap aturan digabung dengan rumus kombinasi bukti:
       CF_combine(cf1, cf2) = cf1 + cf2 * (1 - cf1)     [cf1, cf2 >= 0]
5. Proses diulang (multi-pass) selama masih ada aturan baru yang
   terpicu, sehingga aturan yang butuh fakta antara (F..) ikut
   terpicu pada giliran berikutnya -> forward chaining berjenjang.
   Setiap aturan hanya dieksekusi sekali (sekali terpicu, tidak diulang),
   karena CF premisnya sudah final begitu premis tersedia.
6. Fakta akhir berkode "K.." adalah hasil diagnosa; CF-nya ditampilkan
   sebagai persentase tingkat keyakinan sistem terhadap diagnosa itu.
"""

import json
from pathlib import Path

RULES_PATH = Path(__file__).parent / "rules.json"

# Skala keyakinan pengguna saat memilih gejala (gaya MYCIN, hanya sisi positif
# karena sistem ini tidak menangani bukti negatif "pasti tidak mengalami").
CF_SCALE = {
    "Sedikit yakin": 0.4,
    "Cukup yakin": 0.6,
    "Yakin": 0.8,
    "Sangat yakin": 1.0,
}


def load_knowledge_base():
    with open(RULES_PATH, encoding="utf-8") as f:
        return json.load(f)


def combine_cf(cf1, cf2):
    """Rumus kombinasi bukti Shortliffe & Buchanan untuk dua CF >= 0."""
    return cf1 + cf2 * (1 - cf1)


def forward_chaining(fakta_awal_cf, rules):
    """
    fakta_awal_cf : dict {kode_gejala: nilai_cf (0.0-1.0)}
    rules         : list aturan dari knowledge base (masing-masing punya cf_pakar)

    Return:
        working_memory : dict {kode_fakta: cf} untuk semua fakta awal + turunan
        trace          : list jejak aturan yang terpicu, berurutan, dengan CF-nya
    """
    working_memory = dict(fakta_awal_cf)
    trace = []
    rule_sudah_terpicu = set()
    ada_perubahan = True

    while ada_perubahan:
        ada_perubahan = False
        for rule in rules:
            if rule["id"] in rule_sudah_terpicu:
                continue

            kondisi = rule["if"]
            if not all(k in working_memory for k in kondisi):
                continue

            cf_premis = min(working_memory[k] for k in kondisi)
            cf_pakar = rule.get("cf_pakar", 1.0)
            cf_baru = cf_pakar * cf_premis

            kesimpulan = rule["then"]
            if kesimpulan in working_memory:
                cf_gabungan = combine_cf(working_memory[kesimpulan], cf_baru)
            else:
                cf_gabungan = cf_baru

            working_memory[kesimpulan] = cf_gabungan
            rule_sudah_terpicu.add(rule["id"])
            trace.append(
                {
                    "id": rule["id"],
                    "if": sorted(kondisi),
                    "then": kesimpulan,
                    "keterangan": rule.get("keterangan", ""),
                    "cf_pakar": cf_pakar,
                    "cf_premis": round(cf_premis, 3),
                    "cf_hasil": round(cf_baru, 3),
                    "cf_akumulasi": round(cf_gabungan, 3),
                }
            )
            ada_perubahan = True

    return working_memory, trace


def diagnosa(gejala_dipilih, kb=None, gejala_cf=None):
    """
    Fungsi utama dipanggil dari UI.

    gejala_dipilih : list kode gejala yang dipilih pengguna
    gejala_cf      : dict opsional {kode_gejala: cf}. Jika tidak diisi,
                      semua gejala dianggap CF = 1.0 (pasti dialami) --
                      ini membuat fungsi tetap backward-compatible untuk
                      pengujian otomatis (lihat eval/run_eval.py).

    Return dict:
        {
          "working_memory": dict semua fakta -> cf,
          "trace": jejak aturan yang terpicu (termasuk nilai CF tiap langkah),
          "hasil_kerusakan": list dict kerusakan final, terurut dari CF
                              tertinggi, masing-masing berisi kode, nama,
                              solusi, cf (0-1), dan cf_persen (0-100, dibulatkan)
        }
    """
    if kb is None:
        kb = load_knowledge_base()
    if gejala_cf is None:
        gejala_cf = {g: 1.0 for g in gejala_dipilih}

    working_memory, trace = forward_chaining(gejala_cf, kb["rules"])

    kerusakan_map = {k["kode"]: k for k in kb["kerusakan"]}
    hasil_kerusakan = []
    for kode, cf in working_memory.items():
        if kode.startswith("K") and kode in kerusakan_map:
            info = kerusakan_map[kode]
            langkah = info.get("langkah") or [info.get("solusi", "")]
            hasil_kerusakan.append(
                {
                    "kode": kode,
                    "nama": info["nama"],
                    "solusi": info.get("solusi") or " ".join(langkah),
                    "langkah": langkah,
                    "cf": round(cf, 3),
                    "cf_persen": round(cf * 100),
                }
            )
    hasil_kerusakan.sort(key=lambda k: k["cf"], reverse=True)

    return {
        "working_memory": working_memory,
        "trace": trace,
        "hasil_kerusakan": hasil_kerusakan,
    }
