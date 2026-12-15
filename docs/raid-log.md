# RAID Log

> **Simulated implementation / case study.** RS Sehat Nusantara adalah rumah sakit fiktif.

RAID log mencatat risiko (R), asumsi (A), isu (I), dan ketergantungan (D) proyek. Diperbarui setiap Jumat bersama Business Analyst sebelum review dengan mentor.

**Versi:** draf Data Analyst, 15 Des 2026. Kemungkinan, dampak, dan penanggung jawab belum disepakati dengan BA.

## Risiko

Hal yang belum terjadi tetapi bisa mengganggu proyek.

| ID | Risiko | Kemungkinan | Dampak | Penanganan | Penanggung jawab | Status |
|---|---|---|---|---|---|---|
| R1 | Pendapatan salah hitung karena `status_bayar` "Sudah Bayar" juga dipakai untuk tagihan BPJS yang masih piutang | Tinggi | Tinggi | Pisahkan KPI tagihan, uang diterima, dan piutang. Definisi disepakati dengan BA sebelum dashboard dibuat | DA | Terbuka |
| R2 | Kunjungan per poli terpecah karena Poli Penyakit Dalam punya dua kode (`INT` dan `U0003`) | Tinggi | Sedang | Tentukan satu kode per poli saat menyusun master data minggu 7-8, cek duplikat poli lain | DA, BA | Terbuka |
| R3 | Pasien berbeda tergabung saat data lama dibersihkan karena namanya sama | Sedang | Tinggi | Cocokkan dengan NIK, tanggal lahir, dan alamat, bukan nama saja. Semua penggabungan dicatat di cleansing log | DA | Terbuka |
| R4 | Akses sandbox SATUSEHAT tertunda | Sedang | Sedang | Mapping FHIR di atas kertas, validasi di server HAPI FHIR publik (sesuai brief) | DA | Terbuka |
| R5 | Cakupan melebar ke luar rawat jalan | Sedang | Sedang | Permintaan di luar alur rawat jalan ditolak dan dicatat di log ini (sesuai brief) | BA | Terbuka |
| R6 | Waktu mentor terbatas | Sedang | Sedang | Pakai jadwal tetap 3 sesi per minggu, pertanyaan dikumpulkan sebelum sesi (sesuai brief) | BA, DA | Terbuka |
| R7 | Data pribadi asli masuk ke database atau repo saat uji coba | Rendah | Tinggi | Pasien uji hanya memakai data karangan. Screenshot dicek sebelum di-commit | DA | Terbuka |

## Asumsi

Hal yang dianggap benar dan perlu dikonfirmasi.

| ID | Asumsi | Kalau ternyata salah | Cara konfirmasi | Status |
|---|---|---|---|---|
| A1 | Sekitar 70% pasien memakai BPJS dan 30% umum | Proporsi penjamin di data sintetis dan KPI piutang perlu diubah | Tanyakan ke mentor | Belum dikonfirmasi |
| A2 | Sistem lama berupa dua file Excel, yaitu register pasien dan kunjungan rawat jalan | Cakupan inventaris data dan migrasi bertambah | Sesi role-play minggu 3 | Belum dikonfirmasi |
| A3 | Volume 497 pasien dan 4.261 baris kunjungan cukup untuk latihan, walaupun rumah sakit tipe B jauh lebih besar | Uji performa dan waktu migrasi tidak mewakili kondisi nyata | Tanyakan ke mentor | Belum dikonfirmasi |
| A4 | Pola penyakit dari Synthea (Amerika Serikat) boleh dipakai selama tidak disimpulkan sebagai pola Indonesia | Laporan RL dan 10 besar penyakit perlu data lain | Tanyakan ke mentor | Belum dikonfirmasi |

## Isu

Masalah yang sudah terjadi.

| ID | Isu | Dampak | Penyelesaian | Tanggal | Status |
|---|---|---|---|---|---|
| I1 | Aplikasi Khanza menutup sendiri karena file JavaFX dicari di folder yang salah | Aplikasi tidak bisa dipakai | `Aplikasi.bat` ditambah `-Djava.library.path=lib`, lihat [panduan instalasi](panduan-instalasi.md) langkah 11 | 15 Des 2026 | Selesai |
| I2 | Nota dan kwitansi gagal menampilkan QR code karena ekstensi GD di PHP belum aktif | Nota tidak bisa dicetak | `extension=gd` diaktifkan di `php.ini`, lihat panduan instalasi langkah 9 | 15 Des 2026 | Selesai |
| I3 | Tagihan pasien uji BPJS tersimpan sebagai pembayaran Bank BCA | Piutang BPJS tidak tercatat | Nota dibatalkan lewat "Hapus Nota Salah", lalu disimpan ulang sebagai piutang BPJS. Jurnal sudah seimbang | 15 Des 2026 | Selesai |
| I4 | Tenggat Jumat minggu 2 jatuh pada 25 Des 2026, hari libur | Review mingguan perlu dipindah | Usulkan tanggal pengganti ke mentor | 15 Des 2026 | Terbuka |

## Ketergantungan

Hal dari pihak lain yang dibutuhkan supaya pekerjaan bisa lanjut.

| ID | Yang dibutuhkan | Dari | Dibutuhkan paling lambat | Status |
|---|---|---|---|---|
| D1 | Username GitHub mentor dan BA untuk akses repo private | Mentor, BA | Review Jumat pertama, 18 Des 2026 | Menunggu |
| D2 | Definisi KPI dan kebutuhan laporan | BA | Sebelum dashboard, minggu 11 | Belum mulai |
| D3 | Alur AS-IS rawat jalan, untuk mencocokkan peta tabel | BA | Minggu 4 | Belum mulai |
| D4 | Jadwal sesi role-play pertama | Mentor | Minggu 3 | Menunggu |
| D5 | Akses sandbox SATUSEHAT | Kemenkes (pendaftaran) | Minggu 5 | Belum mulai |
