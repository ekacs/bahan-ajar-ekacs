### Readme Write-Up

**Struktur**

* `streamlit_app.py` adalah entry point dengan dua halaman: **Main kuis** untuk peserta dan  **Monitor instruktur** .
* `app_pages/game.py` menanam game HTML lewat komponen di `game_component.py`.
* `store.py` menyimpan progres peserta di memori server, dan semua sesi membacanya.
* `app_pages/monitor.py` menampilkan peringkat, progres, grafik, rincian jawaban, dan unduh CSV.
* `requirements.txt` berisi `streamlit>=1.57` dan `pandas`.
* Saya menghapus `quiz_server.py` dan `monitor_app.py` karena tidak dipakai lagi.
* Game tetap bisa dibuka langsung sebagai file HTML. Hanya pelaporan ke monitor yang tidak jalan di mode itu.

**Cara deploy**

1. Unggah folder `bahan-ajar-ekacs` ke repo GitHub. File `.html`, `streamlit_app.py`, `store.py`, `game_component.py`, `requirements.txt`, dan folder `app_pages/` harus ikut.
2. Di share.streamlit.io, pilih repo itu dan set main file ke `streamlit_app.py`.
3. Bagikan URL utama ke peserta. Instruktur membuka menu  **Monitor instruktur** .

**Batasan**

* **Data hilang saat app restart atau tidur.** Ini terjadi setelah sekitar 12 jam tanpa pengunjung atau saat redeploy. Unduh CSV sebelum sesi berakhir. Jika data perlu bertahan, pilih arsitektur A dengan Supabase.
* **Halaman monitor terbuka untuk siapa pun.** Kalau mau dikunci, isi `MONITOR_PASSWORD` di Secrets pengaturan app. Kolom kata sandi akan muncul otomatis.
* **Pesan "Hapus semua data"** ada di sidebar monitor. Pakai tombol itu untuk mereset sebelum kelas baru.
* **Satu app melayani banyak peserta,** tetapi paket gratis punya batas sumber daya. Untuk kelas puluhan peserta masih wajar.

### panduan bank soal

**Format template**

- Instruktur mengisi satu file **Excel (.xlsx)**, atau CSV kalau Anda tidak mau memakai `openpyxl`. Satu baris berisi satu soal.
- Kolomnya: `dunia`, `nama_dunia`, `sumber`, `pertanyaan`, `opsi_a`, `opsi_b`, `opsi_c`, `opsi_d`, `jawaban_benar` (A–D), dan `pembahasan`.
- Template berisi contoh soal dan petunjuk pengisian. Instruktur mengunduhnya lewat tombol di halaman Monitor.

**Alur di aplikasi**

1. Instruktur membuka halaman **Monitor**, lalu mengunduh template dan mengisinya.
2. Instruktur mengunggah file lewat `st.file_uploader`.
3. Aplikasi memeriksa file dan menampilkan pratinjau. Yang diperiksa: kolom lengkap, jawaban hanya A–D, tidak ada sel kosong, dan minimal 1 soal. Kalau ada kesalahan, aplikasi menyebut nomor barisnya.
4. Instruktur menekan "Aktifkan bank soal". Peserta berikutnya memainkan soal baru.
5. Tombol "Kembali ke soal bawaan" tetap tersedia.

**Perubahan di game**

- Sekarang soal tertulis langsung di HTML (20 soal, 5 dunia). Teks seperti "20 Level", "5 Dunia" dan peta level juga tertulis tetap.
- Saya akan memindahkan soal menjadi data yang disuntikkan dari Python. Jumlah soal, daftar dunia, peta level, dan teks ringkasan akan menyesuaikan otomatis.
- Soal bawaan tetap jadi cadangan.

**Hal yang perlu diputuskan**

- **Bank soal ikut hilang saat app restart,** sama seperti data peserta, kalau hanya disimpan di memori. Ada dua jalan keluar:
  - Soal aktif dibaca dari file di repo GitHub (`questions.xlsx`). Instruktur cukup mengunggah file itu ke repo, lalu app redeploy.
  - Soal tersimpan di Supabase, lebih rumit.
- **Peserta yang sedang bermain** tetap memakai soal lama sampai mereka memuat ulang. Ini perlu diterima atau diatur.
- **Nilai dan dashboard** per kode soal tetap cocok, karena kode soal dibuat dari `dunia-urutan`.

Permintaan dino run di percakapan sebelumnya adalah pekerjaan terpisah dan tidak terpengaruh.

Kalau Anda setuju, beri tahu dua pilihan ini:

1. **Format:** xlsx atau csv.
2. **Penyimpanan:** hanya memori, atau file di repo.

Setelah itu saya kerjakan.

Requested chat rename
Completed with input: {
  "title": "Template unggah soal instruktur",
  "automatic": true
}

Ask User
Completed with input: {
  "message": "Pilih opsi untuk fitur unggah soal instruktur.",
  "requestedSchema": {
    "properties": {
      "format": {
        "type": "string",
        "title": "Format template",
        "enum": [
          "xlsx (Excel)",
          "csv"
        ],
        "default": "xlsx (Excel)"
      },
      "simpan": {
        "type": "string",
        "title": "Penyimpanan bank soal",
        "enum": [
          "Memori server (hilang saat restart)",
          "File di repo GitHub (permanen)"
        ],
        "default": "Memori server (hilang saat restart)"
      }
    }
  }
}

Saya mulai dengan memeriksa struktur soal dan teks tetap di game.

Search for `const QUESTIONS|const WORLDS|\b20\b|\b5 Dunia|5 Bahan|1-1 s\.d|id: 1,|QUESTIO...`

Read , lines 1306 to 1335
Completed with input: {
  "path": "g:\\My Drive\\#KERJA LAIN\\Teaching BPSDM 2026\\Poltekbang Palembang\\cybersecurity-poltekbang-plm\\bahan-ajar-ekacs\\Kuis_Game_Keamanan_Siber_Penerbangan.html",
  "view_range": [
    1306,
    1335
  ]
}

Read , lines 1555 to 1600
Completed with input: {
  "path": "g:\\My Drive\\#KERJA LAIN\\Teaching BPSDM 2026\\Poltekbang Palembang\\cybersecurity-poltekbang-plm\\bahan-ajar-ekacs\\Kuis_Game_Keamanan_Siber_Penerbangan.html",
  "view_range": [
    1555,
    1600
  ]
}

Search for `\.world\b|\.source|WORLDS|\.code\b`

Search for `worlds-strip|grid-template-columns: repeat\(5`

Ran terminal command: python -c "import openpyxl;print(openpyxl.__version__)"

Ran terminal command: $f = "Kuis_Game_Keamanan_Siber_Penerbangan.html"
$c = [IO.File]::ReadAllText((Resolve-Path $f), [Text.Encoding]::UTF8)
$r = @(
 @('<span class="kicker">5 Bahan Ajar • 5 Dunia • 20 Level Interaktif</span>',''),
 @('

## Peta Petualangan: Pilih Dunia  Level (1-1 s.d. 5-4)

',''),
 @('',''),
 @('','
