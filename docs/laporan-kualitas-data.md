# Laporan Kualitas Data Sistem Lama (Template 3)

> **Simulated implementation / case study.** RS Sehat Nusantara (rumah sakit fiktif). Semua data sintetis, dan masalahnya sengaja dibuat untuk latihan.

**Sumber:** `register_pasien_lama.xlsx` (531 baris) dan `kunjungan_rawat_jalan_lama.xlsx` (4.257 baris)
**Tanggal profil:** 18 Desember 2026
**Skrip:** [`scripts/02_profil_kualitas_data.py`](../scripts/02_profil_kualitas_data.py)

## Ringkasan

Register berisi 531 baris, tetapi hanya 496 orang, karena 35 pasien terdaftar dua kali dengan No RM berbeda. NIK kosong di 14,9% baris, dan 23 dari 35 pasangan pasien ganda tidak bisa ditemukan kalau hanya mencocokkan NIK. Data belum siap dipindahkan ke Khanza sebelum pasien ganda digabung, 35 tanggal lahir yang ambigu dipastikan, dan 128 kunjungan tanpa No RM dicarikan pasiennya.

## Register pasien

| Kolom | Kosong | Nilai unik | Format tidak konsisten | Contoh masalah | Usulan perbaikan |
|---|---:|---:|---|---|---|
| No RM | 0% | 531 | Tidak ada | 35 pasien punya dua No RM | Pilih satu No RM per pasien, simpan No RM lama sebagai catatan |
| Nama Pasien | 0% | 509 | Ejaan berbeda di pasien ganda | `Nur Harahap` dan `Noer Harahap` | Pakai ejaan dari pendaftaran pertama, pastikan ke RS |
| NIK | 14,9% (79) | 441 | 21 tersimpan sebagai angka | Excel menampilkan `3,27E+15` | Ubah ke teks 16 digit. Yang kosong ditandai, jangan diisi asal |
| Jenis Kelamin | 0% | 8 | 9,8% (52) bukan L atau P | `p`, `PR`, `Perempuan`, `LK` | Samakan menjadi L dan P |
| Tanggal Lahir | 0% | 522 | 83,1% (441) tersimpan sebagai teks, dalam 4 format | `19/09/1965`, `24 Oktober 1993`, `29-09-62` | Samakan menjadi `YYYY-MM-DD`, lihat bagian tanggal ambigu |
| Alamat | 0% | 495 | Tidak ada | | |
| No HP | 10,4% (55) | 463 | 198 dari 476 bukan format `08...` | `+6289517753883`, `0881-7201-6525` | Buang spasi dan tanda hubung, ubah `62` menjadi `0` |
| Penjamin | 0% | 8 | 22,2% (118) bukan BPJS atau Umum | `JKN`, `bpjs`, `Pribadi` | Petakan ke `BPJ` (BPJS) dan `A09` (UMUM) di Khanza |
| No Kartu BPJS | 29,4% (156) | 352 | Tidak ada | 25 dari 400 pasien BPJS tidak punya nomor kartu | Minta nomor kartu ke pasien. 131 lainnya pasien umum, jadi wajar kosong |
| Tanggal Daftar | 0% | 452 | Tidak ada | | |

### Pasien ganda

Nama mirip saja tidak cukup untuk menggabungkan pasien. Ada 42 baris dengan nama yang persis sama, dan 39 di antaranya bukan bagian dari pasangan pasien ganda. Karena itu, dua baris baru dianggap orang yang sama kalau:
- NIK-nya sama, atau
- namanya mirip dan minimal dua data lain cocok (tanggal lahir, alamat, No HP, atau nomor kartu BPJS).

| Cara ditemukan | Pasangan |
|---|---:|
| NIK sama | 12 |
| NIK kosong di salah satu atau kedua baris, cocok lewat data lain | 23 |
| **Total** | **35** |

Daftarnya ada di [`kandidat_pasien_ganda.csv`](../data/legacy/kandidat_pasien_ganda.csv). Penggabungan tetap perlu disetujui RS, lalu dicatat di cleansing log.

### Tanggal lahir yang ambigu

`06/07/1985` bisa berarti 6 Juli atau 7 Juni. `29-09-62` juga tidak menyebutkan abadnya. Ada 111 baris (20,9%) yang punya lebih dari satu arti.

NIK membantu di sini, karena digit 7 sampai 12 berisi tanggal lahir (untuk perempuan, tanggalnya ditambah 40).

| | Baris |
|---|---:|
| Bisa dipastikan lewat NIK | 76 |
| Belum bisa dipastikan karena NIK kosong | 35 |

Paling sedikit 11 baris terbukti memakai urutan bulan/hari, sedangkan kebanyakan memakai hari/bulan. Jadi kolom ini tidak boleh dikonversi sekaligus dengan satu format.

Dari 452 baris yang punya NIK, tidak ada tanggal lahir atau jenis kelamin yang bertentangan dengan NIK-nya.

## Kunjungan rawat jalan

| Kolom | Kosong | Nilai unik | Format tidak konsisten | Contoh masalah | Usulan perbaikan |
|---|---:|---:|---|---|---|
| Tanggal Kunjungan | 0% | 1.446 | 19,6% (835) tersimpan sebagai teks, dalam 4 format | `15/12/2024`, `16-12-24` | Samakan menjadi `YYYY-MM-DD`. Tidak ada tanda urutan bulan/hari di file ini |
| No RM | 3,0% (128) | 528 | Tidak ada | Pasien tidak bisa langsung dikenali | 108 namanya cocok ke tepat satu pasien. 15 cocok ke beberapa pasien dan 5 tidak cocok, jadi perlu dicek manual |
| Nama Pasien | 0% | 1.007 | 15,2% (626) berbeda dari register | `JOKO WIBOWO`, `Ratna Rnia Handayani` | Ambil nama dari register lewat No RM |
| Poli | 0% | 19 | 15,6% (664) tidak baku, 19 penulisan untuk 5 poli | `Interna`, `Poli PD`, `OBGYN` | Petakan ke satu kode poli Khanza |
| Dokter | 0% | 8 | Tidak ada | | |
| Penjamin | 0% | 8 | 14,1% (600) bukan BPJS atau Umum | `JKN`, `Pribadi` | Sama seperti register |
| Keterangan | 0% | 77 | Tidak ada | Berisi uraian, bukan kode ICD-10 | Perlu dikodekan sebelum bisa masuk `diagnosa_pasien` |

Dari 626 nama yang berbeda, 414 selesai hanya dengan merapikan spasi dan huruf besar. Sisanya, 212, adalah salah ketik atau ejaan lama.

### Baris dobel

Ada 57 baris (1,3%) yang persis sama dengan baris lain. File ini tidak mencatat jam kunjungan, jadi baris yang sama bisa berarti tersimpan dua kali atau pasien memang datang dua kali pada hari itu. Contohnya pasien gagal ginjal, yang paling sering muncul di baris dobel. Baris ini **ditandai, bukan langsung dihapus**.

### Pemeriksaan yang lolos

- Semua No RM di kunjungan ada di register.
- Tidak ada kunjungan sebelum tanggal daftar pasien.
- Tidak ada pasien laki-laki di poli kebidanan.
- Setiap dokter hanya tercatat di satu poli.
- Penjamin di kunjungan sama dengan di register, setelah penulisannya disamakan.

## Yang harus dibereskan sebelum migrasi

| Urutan | Masalah | Baris | Kenapa penting |
|---|---|---:|---|
| 1 | Pasien ganda | 35 pasangan | Riwayat pasien terbelah. 240 kunjungan memakai No RM milik pasien ganda |
| 2 | Kunjungan tanpa No RM | 128 | `reg_periksa` di Khanza wajib terhubung ke pasien |
| 3 | Tanggal lahir ambigu | 35 | Umur salah, dan data tidak cocok saat dikirim ke SATUSEHAT |
| 4 | NIK kosong | 79 | NIK dipakai untuk mencocokkan pasien di SATUSEHAT |
| 5 | Nama poli dan penjamin tidak baku | 664 dan 600 | Laporan per poli dan per penjamin terpecah |
| 6 | Baris kunjungan dobel | 57 | Jumlah kunjungan bisa kelebihan hitung |
