# Sistem Pakar Diagnosa Kerusakan Laptop

Aplikasi web sistem pakar untuk mendiagnosis kerusakan laptop berdasarkan
gejala yang dipilih pengguna, menggunakan metode **Forward Chaining** dan
**Certainty Factor**.

## Tools
- **Python 3**
- **Streamlit** — antarmuka web
- **SQLite** — penyimpanan data master & riwayat diagnosa (`diagnosa.db`, dibuat otomatis)
- **JSON Rule Base** — basis pengetahuan (`rules.json`)

## Struktur Proyek
```
sistem-pakar-laptop/
├── app.py                 # Antarmuka Streamlit: menu atas + 5 halaman (Beranda, Diagnosa, Riwayat, Panduan, Tentang)
├── tampilan.py            # Tema visual: CSS light/dark, komponen hero, kartu, pola geometris, ikon
├── .streamlit/config.toml # Warna tema Streamlit (jangan lupa ikut disalin)
├── inference_engine.py    # Mesin inferensi forward chaining + certainty factor
├── database.py            # Lapisan SQLite (master data + riwayat, termasuk nilai CF & snapshot detail)
├── rules.json              # Basis pengetahuan: gejala, kerusakan + langkah solusi, rule base, preset pilih cepat
├── content_edukasi.json   # Konten halaman Panduan & Edukasi (artikel, tips, FAQ)
├── run_eval.py             # Skrip pengujian otomatis
├── requirements.txt
└── README.md
```

## Fitur
- **Layout diagnosa dua panel** — daftar gejala di kiri, ringkasan pilihan yang *sticky* di kanan.
- **Diagnosa gejala Ya/Tidak** — pengguna mengonfirmasi setiap gejala yang dialami dengan pilihan **Ya** atau **Tidak**.
- **Pencarian gejala** — kotak cari untuk menyaring daftar gejala yang panjang.
- **Chips gejala terpilih** — lihat pilihan aktif dan hapus satu per satu tanpa mencari ulang.
- **Hasil persisten** — hasil diagnosa tetap tampil saat pilihan atau filter diubah.
- **Mode gelap** — tombol di navigasi, tersimpan di URL (`?dark=1`).
- **Deep link halaman** — buka langsung ke halaman tertentu, mis. `?page=Diagnosa`.
- **Pilih Cepat** — preset gejala untuk masalah umum (mis. "Cepat Panas / Kipas Berisik"), tinggal klik lalu disesuaikan lagi kalau perlu.
- **Certainty Factor (tingkat keyakinan)** — hasil diagnosa tetap ditampilkan sebagai persentase berdasarkan `cf_pakar`, meskipun input gejala bersifat biner (lihat bagian "Certainty Factor" di bawah).
- **Langkah solusi bernomor** — setiap kerusakan punya langkah perbaikan 1, 2, 3, ... yang mudah diikuti.
- **Riwayat diagnosa** tersimpan di SQLite, lengkap dengan nilai CF tiap gejala & hasil.
- **Detail riwayat** — tombol Detail membuka dialog berisi gejala + CF, ranking diagnosa, langkah solusi, dan jejak forward chaining.
- **Hapus riwayat** — bisa per item atau seluruh riwayat, keduanya dengan konfirmasi.
- **Tampilan responsif** — navigasi dan ringkasan menyesuaikan layar HP; ringkasan tampil lebih dulu di mobile.
- **Panduan & Edukasi** — artikel penyebab umum tiap kerusakan, tips perawatan laptop, dan FAQ.

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
Jika perintah `streamlit` tidak dikenali di Windows, gunakan `py -m streamlit run app.py`.
Font judul (Baloo 2) dan teks (Nunito) dimuat dari Google Fonts; tanpa internet tampilan tetap
berfungsi dengan font cadangan.
Aplikasi akan terbuka otomatis di browser (default `http://localhost:8501`).
Database `diagnosa.db` akan dibuat otomatis saat pertama kali dijalankan.

## Deploy Demo (Streamlit Community Cloud)
Proyek ini disiapkan untuk demo gratis di Streamlit Community Cloud:
- Dependency dipin ke `streamlit==1.66.0`.
- Saat deploy, pilih **Python 3.12** di *Advanced settings*.
- `diagnosa.db` tidak diunggah ke GitHub; database baru dibuat otomatis di server.
- Penyimpanan SQLite di Community Cloud bersifat sementara: riwayat hilang saat app
  restart/redeploy.
- Riwayat bersifat global (tanpa login), sehingga semua pengunjung dapat melihat dan
  menghapus riwayat yang sama.

## Cara Kerja Forward Chaining
1. **Fakta awal** = gejala (kode `G..`) yang dijawab **Ya** oleh pengguna, disimpan sebagai *working memory*.
2. Sistem memindai seluruh aturan di `rules.json`. Sebuah aturan **terpicu** jika
   semua kondisi `if`-nya sudah menjadi anggota working memory.
3. Kesimpulan aturan (`then`) ditambahkan ke working memory sebagai fakta baru —
   bisa berupa **fakta antara** (`F..`, mis. "indikasi sistem pendingin bermasalah")
   atau **diagnosa akhir** (`K..`, kode kerusakan).
4. Proses diulang (*multi-pass*) selama masih ada fakta baru yang muncul, sehingga
   aturan yang butuh fakta antara ikut terpicu pada putaran berikutnya. Ini yang
   membuatnya benar-benar *forward chaining* (data-driven, dari fakta ke kesimpulan),
   bukan sekadar pencocokan satu langkah.
5. Iterasi berhenti saat satu putaran penuh tidak menghasilkan fakta baru.
6. Semua kode berawalan `K` yang tersisa di working memory = hasil diagnosa akhir,
   lalu solusinya diambil dari `rules.json`/tabel `kerusakan`.

Contoh rantai 2 level pada rule base ini:
`G06 (cepat panas)` + `G07 (kipas berisik)` → `F01 (indikasi pendingin bermasalah)`
→ (+ `G14` restart sendiri) → `K06 (Overheating)`.

## Certainty Factor (Tingkat Keyakinan)
Input gejala bersifat biner, tetapi sistem tetap menghitung **tingkat keyakinan** tiap diagnosa
menggunakan metode Certainty Factor gaya MYCIN (Shortliffe & Buchanan):

- Jawaban **Ya** dihitung sebagai CF pengguna `1.0`; jawaban **Tidak** berarti gejala tidak
  dimasukkan ke *working memory* (bukan bukti negatif).
- Setiap aturan punya nilai `cf_pakar` (0.0–1.0) yang mencerminkan seberapa yakin pakar bahwa
  kesimpulan itu benar bila semua gejala premisnya pasti terjadi.
- Untuk aturan dengan beberapa premis (AND), CF premis = nilai **minimum** dari CF semua premisnya.
- CF hasil aturan = `cf_pakar × CF premis`.
- Jika beberapa aturan berbeda menyimpulkan kerusakan yang sama, CF-nya digabung dengan rumus
  kombinasi bukti: `CF_gabungan = cf1 + cf2 × (1 - cf1)`.

Hasil CF akhir ditampilkan sebagai persentase (progress bar) pada tiap kerusakan yang terdeteksi,
dan diurutkan dari yang paling meyakinkan.

## Basis Pengetahuan
- 25 gejala (dikelompokkan per kategori: Power, Performa, Layar, Input, Audio, Konektivitas, Penyimpanan)
- 16 jenis kerusakan beserta langkah solusi bernomor
- 19 aturan (rule) forward chaining, termasuk 2 fakta antara untuk mendemonstrasikan penalaran berjenjang

Untuk menambah/mengubah pengetahuan, cukup edit `rules.json` (tidak perlu ubah kode Python).
Setiap kali aplikasi dijalankan ulang, data master di SQLite akan otomatis disinkronkan dari file ini.

## Ide Pengembangan Lanjutan
- Fitur ekspor riwayat diagnosa ke PDF/Excel.
- Halaman admin untuk menambah gejala/kerusakan/aturan langsung dari UI.
