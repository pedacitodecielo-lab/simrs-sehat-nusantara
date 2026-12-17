# Kamus Data Sistem Lama dan Pemetaan ke Khanza

> **Simulated implementation / case study.** RS Sehat Nusantara adalah rumah sakit fiktif. Semua data di sini sintetis.

Dokumen ini menjelaskan setiap kolom di dua file Excel sistem lama dan tempatnya di database Khanza. Ini kondisi AS-IS dan pemetaan awal, bukan rancangan akhir. Aturan yang sudah dikerjakan ada di [cleansing-log.md](cleansing-log.md), jumlah masalahnya ada di [laporan-kualitas-data.md](laporan-kualitas-data.md).

Panjang kolom Khanza dibaca langsung dari database `sik`. Panjang terbesar di Excel masih muat di semua kolom tujuan (nama 25 dari 40, alamat 66 dari 200, No HP 14 dari 40, No Kartu 13 dari 25).

## register_pasien_lama.xlsx (532 baris, satu baris per pasien)

| Kolom Excel | Arti | Contoh | Kolom Khanza | Tipe Khanza | Aturan |
|---|---|---|---|---|---|
| No RM | Nomor rekam medis, enam digit | 000001 | `pasien.no_rkm_medis` | varchar(15), wajib, kunci utama | Dipakai apa adanya. 21 dari 23 No RM yang sudah ada di Khanza bentrok dengan No RM lama, jadi jalur migrasi perlu diputuskan sebelum memuat |
| Nama Pasien | Nama lengkap | Intan Puspitasari | `pasien.nm_pasien` | varchar(40) | Spasi dan huruf besar dirapikan |
| NIK | Nomor KTP 16 digit | 3271024608220039 | `pasien.no_ktp` | varchar(20), tidak unik | CL-03. 72 baris kosong, dibiarkan kosong |
| Jenis Kelamin | Laki-laki atau perempuan | P | `pasien.jk` | enum L atau P | CL-01 |
| Tanggal Lahir | Tanggal lahir, format campuran | 05/03/1978 | `pasien.tgl_lahir` | date | CL-05. 25 tanggal ambigu dikosongkan |
| Alamat | Alamat satu kolom | Jl. Dahlia No. 72 RT 01/RW 13, Kec. Bogor Barat, Kota Bogor | `pasien.alamat` | varchar(200) | Tidak diubah. Kelurahan, kecamatan, dan kota di Khanza berupa kode di kolom terpisah dan belum diisi |
| No HP | Nomor telepon, format campuran | +6289517753883 | `pasien.no_tlp` | varchar(40) | CL-04 |
| Penjamin | Penjamin utama pasien | BPJS | `pasien.kd_pj` | char(3), wajib | CL-02. BPJS menjadi BPJ, Umum menjadi A09 |
| No Kartu BPJS | Nomor peserta BPJS | 0007110082321 | `pasien.no_peserta` | varchar(25) | Dipakai apa adanya |
| Tanggal Daftar | Tanggal pertama terdaftar | 2023-05-26 | `pasien.tgl_daftar` | date | Dipakai apa adanya |

Tabel `pasien` punya kolom wajib lain yang tidak ada di Excel (nama ibu, kode wilayah, data penanggung jawab). Isinya harus diputuskan sebelum migrasi.

## kunjungan_rawat_jalan_lama.xlsx (4.261 baris, satu baris per kunjungan)

| Kolom Excel | Arti | Contoh | Kolom Khanza | Tipe Khanza | Aturan |
|---|---|---|---|---|---|
| Tanggal Kunjungan | Tanggal berobat | 2024-12-15 | `reg_periksa.tgl_registrasi` | date | CL-06. Jam kunjungan tidak ada di Excel, jadi `jam_reg` tidak bisa diisi dari sumber ini |
| No RM | Nomor rekam medis pasien | 000001 | `reg_periksa.no_rkm_medis` | varchar(15) | 132 baris kosong, 119 punya usulan dari nama yang cocok dengan satu pasien |
| Nama Pasien | Nama yang diketik petugas | INTAN PUSPITASARI | tidak disimpan | | Di Khanza nama ada di `pasien`, bukan di kunjungan. Dipakai hanya untuk mencocokkan (CL-09, CL-10) |
| Poli | Poli tujuan | Poli Kandungan | `reg_periksa.kd_poli` | char(5) | CL-07 menyamakan nama. Kode belum dipilih karena Khanza punya dua kode untuk beberapa poli (INT dan U0003, ANA dan U0002, OBG dan U0001, UMU dan U0009) |
| Dokter | Dokter pemeriksa | dr. Ratih Puspitasari, Sp.OG | `reg_periksa.kd_dokter` | varchar(20) | Delapan dokter lama belum ada di Khanza, perlu ditambahkan di master data |
| Penjamin | Penjamin kunjungan | BPJS | `reg_periksa.kd_pj` | char(3), wajib | CL-08. Penjamin dicatat per kunjungan, tidak selalu sama dengan penjamin pasien |
| Keterangan | Teks bebas diagnosis atau keluhan | Kehamilan normal | `diagnosa_pasien.kd_penyakit` | varchar(15) | Belum bisa dipetakan. Isinya teks bebas, bukan kode ICD-10 |

Kolom yang diisi Khanza sendiri saat mendaftar, misalnya `no_rawat`, `status_lanjut`, dan `stts`, tidak ada di Excel. Untuk migrasi, `no_rawat` harus dibangkitkan dan `status_lanjut` diisi Ralan.

## Belum bisa diputuskan dari data

Pemilik data, aturan validasi final, dan kode poli yang dipakai menunggu keputusan dari pihak rumah sakit lewat Business Analyst. Dokumen ini diperbarui setelah keputusan itu ada.
